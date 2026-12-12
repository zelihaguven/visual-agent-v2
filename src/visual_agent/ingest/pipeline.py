"""Bir dosyayı arama parçalarına ve kapsam raporuna dönüştürür."""

import logging
import re
from collections import Counter
from collections.abc import Callable, Sequence
from dataclasses import dataclass, replace
from pathlib import Path

from visual_agent.domain.document import Box, Chunk, DocumentMeta, FrozenModel
from visual_agent.ingest.chunking import build_chunks
from visual_agent.ingest.elements import (
    CLOUD_OUTAGE,
    CloudOutage,
    Element,
    ElementKind,
    report_progress,
)
from visual_agent.ingest.formats import (
    RULES_VERSIONS,
    UNRECORDED_RULES,
    InputFormat,
    detect_format,
)
from visual_agent.ingest.markdown import parse_plain_text
from visual_agent.ingest.page_reader import value_tokens
from visual_agent.ingest.spreadsheet import parse_workbook
from visual_agent.ingest.text_layer import PageKind

logger = logging.getLogger(__name__)

_MIN_CAPTURED_TEXT_RATIO = 0.5
_SQL_STATEMENT = (
    r"^\s*(?:SELECT\b.+\bFROM\b|INSERT\s+INTO\b|UPDATE\b.+\bSET\b|DELETE\s+FROM\b|ALTER\s+TABLE\b"
    r"|CREATE\s+(?:TABLE|INDEX|VIEW)\b|DROP\s+(?:TABLE|INDEX|VIEW)\b|TRUNCATE\s+TABLE\b)"
)
_SQL_KEYWORDS_RE = re.compile(_SQL_STATEMENT, re.DOTALL)
_SQL_ANY_CASE_RE = re.compile(_SQL_STATEMENT, re.DOTALL | re.IGNORECASE)
MIN_IMAGE_SIDE_POINTS = 50.0
"""Kısa kenarı bundan küçük gömülü görsel (simge, çizgi) okunmaz; raporda uyarı çıkar."""


@dataclass(frozen=True)
class PageInfo:
    page: int
    kind: PageKind
    chars: int
    image_boxes: tuple[Box, ...]


@dataclass(frozen=True)
class IngestTools:
    office_to_pdf: Callable[[Path, Path], Path]
    legacy_spreadsheet_to_xlsx: Callable[[Path, Path], Path]
    image_to_pdf: Callable[[Path, Path], Path]
    inspect_pdf: Callable[[Path], list[PageInfo]]
    read_scanned_pages: Callable[[Path, list[int], Path, Path | None], list[Element]]
    """Metin katmanı olmayan, zayıf ya da taranmış metin katmanlı sayfalar.
    Son değer: belge bir görsel dosyasıysa dosyanın kendisi (doğrudan okunur). Okuyucu yoksa
    `ReaderUnavailable`."""
    parse_pdf: Callable[[Path], list[Element]]
    recover_page_text: Callable[[Path, int], list[Element]]
    read_embedded_images: Callable[[Path, list[Box], Path], list[Element]]
    """Metinli sayfadaki gömülü görseller sayfa okuyucusuyla. Okuyucu yoksa
    `ReaderUnavailable`."""


class IngestReport(FrozenModel):
    doc_id: str
    page_count: int
    page_kinds: dict[str, int]
    ocr_pages: tuple[int, ...]
    uncertain_values: int
    chunks_by_kind: dict[str, int]
    warnings: tuple[str, ...]
    input_format: InputFormat | None = None
    rules_version: int = UNRECORDED_RULES


@dataclass(frozen=True)
class IngestResult:
    chunks: tuple[Chunk, ...]
    report: IngestReport
    display_pdf: Path | None


def _top(element: Element) -> float | None:
    boxes = element.location.boxes
    return boxes[0].top if boxes else None


def with_images_in_place(elements: Sequence[Element], images: Sequence[Element]) -> list[Element]:
    """Gömülü görselin öğesi, sayfasında kendisinden aşağıda başlayan ilk öğenin önüne girer.
    Sona eklenince sayfanın son başlığının bölümüne düşüyordu: iki ürünlü sayfada görseldeki
    tablo öteki ürünün bölüm adını alabilirdi. Öbür öğelerin sırası (okuma sırası) değişmez."""
    placed = list(elements)
    for image in images:
        page, top = image.location.page or 0, _top(image)
        index = next(
            (
                position
                for position, element in enumerate(placed)
                if (element.location.page or 0) > page
                or (
                    (element.location.page or 0) == page
                    and top is not None
                    and (element_top := _top(element)) is not None
                    and element_top > top
                )
            ),
            len(placed),
        )
        placed.insert(index, image)
    return placed


def embedded_images(pages: Sequence[PageInfo]) -> tuple[list[Box], list[str]]:
    """Metinli sayfadaki okunacak gömülü görseller ve çok küçük olduğu için okunmayanların
    uyarıları. Öteki sayfalar bütünüyle okuyucudan geçer, görselleri de okunur."""
    images, warnings = [], []
    for box in (box for page in pages if page.kind is PageKind.TEXT for box in page.image_boxes):
        side = min(box.right - box.left, box.bottom - box.top)
        if side >= MIN_IMAGE_SIDE_POINTS:
            images.append(box)
        else:
            warnings.append(
                f"Sayfa {box.page}: görsel okunmadı (kısa kenarı {side:.0f} pt,"
                f" en az {MIN_IMAGE_SIDE_POINTS:.0f} pt gerekir)."
            )
    return images, warnings


def _looks_like_sql(text: str) -> bool:
    if _SQL_KEYWORDS_RE.match(text):
        return True
    return text.rstrip().endswith(";") and _SQL_ANY_CASE_RE.match(text) is not None


def promote_code_elements(elements: Sequence[Element]) -> list[Element]:
    """Ayrıştırıcının düz metin saydığı komutları kod bloğuna çevirir."""
    return [
        replace(element, kind=ElementKind.CODE)
        if element.kind is ElementKind.TEXT and _looks_like_sql(element.text)
        else element
        for element in elements
    ]


def pages_missing_text(elements: Sequence[Element], pages: Sequence[PageInfo]) -> list[int]:
    """Ayrıştırıcının metin katmanının yarısından azını yakaladığı sayfalar."""
    captured: Counter[int] = Counter()
    for element in elements:
        if element.location.page is not None:
            captured[element.location.page] += len(element.text)
    return [
        page.page
        for page in pages
        if page.chars > 0 and captured[page.page] < page.chars * _MIN_CAPTURED_TEXT_RATIO
    ]


def _elements_from_pdf(
    pdf_path: Path, tools: IngestTools, work: Path, image: Path | None = None
) -> tuple[list[Element], list[PageInfo], list[int]]:
    pages = tools.inspect_pdf(pdf_path)
    # Metin katmanı olmayan, zayıf ya da taranmış metin katmanlı sayfalar yalnız sayfa
    # okuyucusundan geçer. Okuyucu yoksa belge hiç indekslenmez
    # (ReaderUnavailable yükselir).
    scanned = [page.page for page in pages if page.kind is not PageKind.TEXT]
    read = tools.read_scanned_pages(pdf_path, scanned, work, image) if scanned else []
    report_progress("text")
    parsed = [
        element
        for element in promote_code_elements(tools.parse_pdf(pdf_path))
        if element.location.page not in scanned
    ]
    text_pages = [page for page in pages if page.kind is PageKind.TEXT]
    recovered = [
        element
        for page in pages_missing_text(parsed, text_pages)
        for element in tools.recover_page_text(pdf_path, page)
    ]
    targets, _ = embedded_images(pages)
    images = tools.read_embedded_images(pdf_path, targets, work) if targets else []
    by_page = sorted([*parsed, *recovered], key=lambda element: element.location.page or 0)
    combined = [*with_images_in_place(by_page, images), *read]
    return sorted(combined, key=lambda element: element.location.page or 0), pages, scanned


@dataclass(frozen=True)
class _Parsed:
    elements: list[Element]
    warnings: Sequence[str] = ()
    pages: Sequence[PageInfo] = ()
    read_pages: Sequence[int] = ()
    display_pdf: Path | None = None


def _build_report(
    meta: DocumentMeta,
    input_format: InputFormat,
    chunks: Sequence[Chunk],
    parsed: _Parsed,
) -> IngestReport:
    empty = () if chunks else ("Belgeden okunabilir içerik çıkarılamadı.",)
    warnings = (*empty, *parsed.warnings)
    pages = parsed.pages
    return IngestReport(
        doc_id=meta.doc_id,
        page_count=len(pages),
        page_kinds=dict(Counter(page.kind.value for page in pages)),
        ocr_pages=tuple(sorted(parsed.read_pages)),
        # Sayfa başına tekil değer: başlıktaki belirsiz değer altındaki her parçaya taşınır
        # (doğrulama için), değer taşıyan başlık metin olarak da kalır, satır bağlamı gruptaki
        # her satıra yazılır; belgenin "net okunamadı" sayısında aynı değer bir kez geçer.
        # Eşi bulunmayan tablo satırının sayısız sözcükleri de işaretlidir; sayılmaz (değer değil).
        uncertain_values=len(
            {
                (element.location.page, element.location.sheet, token)
                for element in parsed.elements
                for token in element.ocr_uncertain
                if value_tokens(token)
            }
        ),
        chunks_by_kind=dict(Counter(chunk.kind.value for chunk in chunks)),
        warnings=warnings,
        input_format=input_format,
        rules_version=RULES_VERSIONS[input_format],
    )


def _pdf_source(path: Path, input_format: InputFormat, tools: IngestTools, work: Path) -> Path:
    if input_format is InputFormat.OFFICE:
        return tools.office_to_pdf(path, work)
    if input_format is InputFormat.IMAGE:
        return tools.image_to_pdf(path, work)
    return path


def _parse(path: Path, input_format: InputFormat, tools: IngestTools, work: Path) -> _Parsed:
    # PDF yolunda metin adımı okuyucunun sayfalarından sonra bildirilir (_elements_from_pdf);
    # dönüştürme (Office, eski Excel) hazırlık adımında kalır.
    if input_format in (InputFormat.SQL, InputFormat.TEXT, InputFormat.MARKDOWN):
        report_progress("text")
        return _Parsed(parse_plain_text(path, input_format))
    if input_format is InputFormat.SPREADSHEET:
        report_progress("text")
        return _Parsed(*parse_workbook(path))
    if input_format is InputFormat.LEGACY_SPREADSHEET:
        converted = tools.legacy_spreadsheet_to_xlsx(path, work)
        report_progress("text")
        return _Parsed(*parse_workbook(converted))
    pdf_path = _pdf_source(path, input_format, tools, work)
    image = path if input_format is InputFormat.IMAGE else None
    elements, pages, read_pages = _elements_from_pdf(pdf_path, tools, work, image)
    _, warnings = embedded_images(pages)
    return _Parsed(elements, warnings, pages, read_pages, pdf_path)


def ingest_document(path: Path, meta: DocumentMeta, tools: IngestTools, work: Path) -> IngestResult:
    """Bulut okumasının devre kesicisi belge başınadır: kesinti raporda tek satır uyarıdır."""
    input_format = detect_format(path)
    report_progress("prepare")
    outage = CloudOutage()
    token = CLOUD_OUTAGE.set(outage)
    try:
        parsed = _parse(path, input_format, tools, work)
    finally:
        CLOUD_OUTAGE.reset(token)
    cloud = [
        w
        for w in (outage.warning(), outage.rejection_warning(), outage.unread_warning())
        if w is not None
    ]
    for warning in cloud:
        logger.warning("%s: %s", meta.doc_id, warning)
    if cloud:
        parsed = replace(parsed, warnings=(*parsed.warnings, *cloud))
    report_progress("chunks")
    chunks = tuple(build_chunks(parsed.elements, meta))
    report = _build_report(meta, input_format, chunks, parsed)
    return IngestResult(chunks, report, parsed.display_pdf)

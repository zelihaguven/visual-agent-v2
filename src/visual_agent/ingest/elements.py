"""Ayrıştırıcıların ürettiği ortak öğe biçimi ve işleme ilerlemesinin bildirimi."""

import re
from collections.abc import Callable, Sequence
from contextvars import ContextVar
from dataclasses import dataclass, field
from enum import StrEnum
from typing import Literal

from visual_agent.domain.document import SourceLocation

SECTION_SEPARATOR = " · "
"""Bölüm yolundaki başlıkların ayırıcısı (Excel sayfası · başlık satırı, başlık · alt başlık)."""
NUMERIC_TEXT_RE = re.compile(r"^[\d.,\s%±/-]+$")
"""Yalnız sayıdan oluşan hücre: tablo başlığı sayılmaz."""
_DIGIT_RE = re.compile(r"\d")
_LIST_NUMBER_RE = re.compile(r"^\s*(?:\d+|[a-zA-Z])[.)]\s+")


def carries_value(heading: str) -> bool:
    """Liste numarası dışında sayı taşıyan başlık: "1. Hood crossover should be 7/8"" evet,
    "3. Kurulum" hayır. Böyle başlık metin olarak da kalır (docling ve okuyucu yolu): yoksa
    yalnız bölüm adı olur, aranamaz ve alıntılanamaz."""
    return bool(_DIGIT_RE.search(_LIST_NUMBER_RE.sub("", heading, count=1)))


EMPTY_CELL = "(boş)"
"""Boş hücre işareti. Tire ya da çizgi gerçek belgelerde kendisi bir değer olabilir ("—", "-");
açık bir sözcük hücrenin boş olduğunu söyler."""


def with_empty_cells_marked(row: Sequence[str]) -> list[str]:
    """Başlıksız yazılan satırda aradaki boş hücre yerini korur: atılırsa etiket bir sonraki
    hücreyle yan yana kalır ve onun değeri sanılır ("Supplier Request Round | Material
    Description | …"). Satır sonundaki boş hücreler yazılmaz. Bütün tablo yolları kullanır."""
    filled = len(row)
    while filled and not row[filled - 1].strip():
        filled -= 1
    return [cell if cell.strip() else EMPTY_CELL for cell in row[:filled]]


def header_fits(header: Sequence[object], rows: Sequence[Sequence[object]]) -> bool:
    """Başlık satırı her veri satırıyla aynı sayıda hücre taşımalı. Bir hücre düşmüşse başlıklar
    bir sütun kayar ve değer yanlış sütunun adını alır; o zaman tablo başlıksız yazılır. İkinci
    okuma bunu yakalamaz, sayılar doğrudur. Bütün tablo yolları kullanır."""
    return all(len(row) == len(header) for row in rows)


class ElementKind(StrEnum):
    HEADING = "heading"
    TEXT = "text"
    TABLE_ROW = "table_row"
    CODE = "code"
    FIGURE = "figure"


@dataclass(frozen=True)
class Element:
    kind: ElementKind
    text: str
    location: SourceLocation
    from_ocr: bool = False
    ocr_uncertain: tuple[str, ...] = ()
    level: int | None = None
    """Başlığın düzeyi (1 en üst); biçim düzeyi bildirmiyorsa None."""
    context: str = ""
    """Bölüme eklenen öğeye özgü bağlam (tablo satırının bölüm etiketi ve tablo notu)."""


def labeled_row(labels: Sequence[str], values: Sequence[str]) -> str:
    """Tablo satırı "Başlık: değer | Başlık: değer"; boş hücre atlanır, başlıksız hücre yalındır.
    Hiç başlığı olmayan satırda aradaki boş hücre "(boş)" yazılır (etiket kayması)."""
    if not any(labels):
        return " | ".join(with_empty_cells_marked(values))
    return " | ".join(
        f"{label}: {value}" if label else value
        for label, value in zip(labels, values, strict=True)
        if value
    )


# İşleme ilerlemesi: üçüncü taraf paketi gerektirmez; API de içe aktarır (ingest eki kurulu
# olmasa da).
IngestStep = Literal["prepare", "pages", "text", "images", "chunks", "index"]
"""İşleme adımı: hazırlık (dönüştürme), taranmış sayfa, metin, görsel, parçalama, indeksleme."""
IngestState = tuple[IngestStep, int, int]
"""(adım, okunan, toplam); toplamı bilinmeyen adımda 0, 0. Arayüzdeki ilerleme çubuğu için."""
IngestProgress = Callable[[IngestStep, int, int], None]
INGEST_PROGRESS: ContextVar[IngestProgress | None] = ContextVar("ingest_progress", default=None)
"""İşlemeyi başlatan kurar (işçi); kurulmadıysa bildirilmez. İşlemenin sonucunu etkilemez."""


def report_progress(step: IngestStep, done: int = 0, total: int = 0) -> None:
    sink = INGEST_PROGRESS.get()
    if sink is not None:
        sink(step, done, total)


@dataclass
class CloudOutage:
    """Bir belgenin işlenmesi boyunca bulut okumasının durumu (devre kesici): bir
    modelin ilk hatasından sonra belgenin kalanında o modele istek gitmez."""

    reasons: dict[str, str] = field(default_factory=dict)
    """Model → ilk hatanın nedeni."""
    fallback_blocks: int = 0
    """Bulut yerine Tesseract'la denetlenen blok sayısı."""
    skipped_figures: int = 0
    """Okuması alınamadığı için atlanan şekil bloğu sayısı."""
    unchecked_figures: int = 0
    """Denetim okuması alınamadığı için değerleri gizlenen şekil bloğu sayısı."""
    unread_figures: int = 0
    """Okuması JSON olarak alınamadığı için (yeniden istendikten sonra da) içeriği girmeyen şekil
    bloğu sayısı. Geçerli boş JSON sayılmaz: şekil okumalarının çoğu yazısız görseldir."""
    rejected_blocks: int = 0
    """Bulutun bloğa özgü 4xx ile reddettiği blok sayısı (devreyi açmaz)."""
    rejected_status: int | None = None
    """İlk reddin HTTP kodu."""

    def reject(self, status: int) -> None:
        self.rejected_blocks += 1
        if self.rejected_status is None:
            self.rejected_status = status

    def rejection_warning(self) -> str | None:
        """Reddedilen blokların ayrı rapor satırı. `CLOUD_OUTAGE_MARK` içermez: yeniden işleme bu
        blokları düzeltmez, devresi açılan belgelerin sorgusuna düşmemeli."""
        if not self.rejected_blocks:
            return None
        return (
            f"{self.rejected_blocks} blok bulutça reddedildi (HTTP {self.rejected_status});"
            " Tesseract'la denetlendi ya da şekil bloğu okunmadı."
        )

    def unread_warning(self) -> str | None:
        """Okuması bozuk gelen şekil bloklarının ayrı rapor satırı (B28). `CLOUD_OUTAGE_MARK`
        içermez: bulut kesintisi değildir; blok sessizce düşüyordu."""
        if not self.unread_figures:
            return None
        return (
            f"{self.unread_figures} şekil bloğunun okuması bozuk geldi; içeriği parçalara girmedi."
        )

    def warning(self) -> str | None:
        """Belge raporunun tek satırı; kesinti olmadıysa None. Yalnız etkilenen blok türleri
        yazılır ("2 şekil bloğunun değerleri gizlendi; bulut alınamadı (…)")."""
        if not self.reasons:
            return None
        effects = [
            f"{count} {text}"
            for count, text in (
                (self.fallback_blocks, "blok Tesseract'la denetlendi"),
                (self.skipped_figures, "şekil bloğu atlandı"),
                (self.unchecked_figures, "şekil bloğunun değerleri gizlendi"),
            )
            if count
        ]
        causes = "; ".join(f"{model}: {reason}" for model, reason in self.reasons.items())
        prefix = ", ".join(effects) + "; " if effects else ""
        return f"{prefix}{CLOUD_OUTAGE_MARK} ({causes})."


CLOUD_OUTAGE_MARK = "bulut alınamadı"
"""Devresi açılan belgenin rapor uyarısındaki sabit metin; belgeler bununla aranır:
`SELECT d.doc_id, d.filename, w.value FROM documents d, json_each(d.report, '$.warnings') w
WHERE w.value LIKE '%bulut alınamadı%'`."""


CLOUD_OUTAGE: ContextVar[CloudOutage | None] = ContextVar("cloud_outage", default=None)
"""Belgeyi işleyen (`ingest_document`) her belge için yenisini kurar; kurulmadıysa her bulut
okuyucusu kendi durumunu tutar."""

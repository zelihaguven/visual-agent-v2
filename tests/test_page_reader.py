"""Sayfa okuyucusu: ölçülmüş kodun kopyası set A kaydıyla aynı sonucu verir; okuyucu yoksa
belge bekler."""

import base64
import functools
import io
import json
import subprocess
import threading
import time
from collections.abc import Iterator, Sequence
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

import httpx
import pypdfium2
import pytest
from PIL import Image, ImageDraw
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen.canvas import Canvas

from evals import ocr_score, ocr_truth
from visual_agent.domain.document import Box
from visual_agent.ingest import page_reader
from visual_agent.ingest.elements import (
    CLOUD_OUTAGE,
    CLOUD_OUTAGE_MARK,
    INGEST_PROGRESS,
    CloudOutage,
    ElementKind,
)
from visual_agent.ingest.external import ReaderUnavailable
from visual_agent.ingest.page_reader import (
    PaddleVlReader,
    ReaderConfig,
    is_ocr_layer,
    page_elements,
    parse_reader_setting,
    read_embedded_images,
    read_scanned_pages,
)

RECORD = Path(__file__).parent.parent / "evals/results/2026-11-16-set-a-benzetim/paddle"
RESULTS = sorted(RECORD.glob("*/s*_res.json"))
"""Set A benzetiminde PaddleOCR-VL'nin 42 sayfalık ham okuması ve ölçümde Tesseract'la
hesaplanan gizleme işaretleri (`*_uncertain.json`). Sayfa görüntüleri ve Tesseract'ın ham
metni kayıtta yoktur; set A'ya yeniden okuyucu çalıştırılmaz."""


def _recorded(result: Path) -> tuple[dict[str, Any], dict[int, list[str]]]:
    data = json.loads(result.read_text(encoding="utf-8"))
    uncertain = result.with_name(result.name.replace("_res", "_uncertain"))
    marks = json.loads(uncertain.read_text(encoding="utf-8"))
    return data, {int(block): tokens for block, tokens in marks.items()}


def _block_texts(data: dict[str, Any]) -> Iterator[tuple[int, str, str]]:
    for block in data["parsing_res_list"]:
        yield int(block["block_id"]), block["block_label"], str(block.get("block_content") or "")


def test_the_record_is_complete() -> None:
    assert len(RESULTS) == 42


@pytest.mark.parametrize("result", RESULTS, ids=lambda path: f"{path.parent.name}/{path.stem}")
def test_copied_rules_match_the_measured_code_on_every_recorded_block(result: Path) -> None:
    data, _ = _recorded(result)

    for _, label, content in _block_texts(data):
        assert page_reader.canonical(content) == ocr_truth.canonical(content)
        assert page_reader.value_tokens(content) == ocr_score.value_tokens(content)
        if label == "table":
            # Yer tutucu boş hücreler (rowspan, colspan) sayıma girmez; dolu hücreler aynı.
            filled = [[cell for cell in row if cell] for row in page_reader.html_rows(content)]
            assert filled == [
                [cell for cell in row if cell] for row in ocr_score.html_rows(content)
            ]


def _replayed_second_reading(data: dict[str, Any]) -> list[str]:
    """Her blok için sahte ikinci okuma: birinci okumanın her üçüncü parçası eksik, bir parça
    fazla. İki kopya aynı girdiyle çağrılır; gerçek Tesseract metni kayıtta yok."""
    readings = []
    for _, label, content in _block_texts(data):
        text = content
        if label == "table":
            text = " ".join(cell for row in ocr_score.html_rows(content) for cell in row)
        tokens = ocr_score.value_tokens(text)
        if tokens:
            kept = [token for index, token in enumerate(tokens) if index % 3 != 1]
            readings.append(" ".join([*kept, "999/7"]))
    return readings


@pytest.mark.parametrize("result", RESULTS, ids=lambda path: f"{path.parent.name}/{path.stem}")
def test_copied_counting_gives_the_same_marks_as_the_measured_code(result: Path) -> None:
    data, _ = _recorded(result)
    image = Image.new("L", (data["width"] // 8, data["height"] // 8), 255)
    measured_reads = iter(_replayed_second_reading(data))
    copied_reads = iter(_replayed_second_reading(data))

    measured = ocr_score.second_reading_marks(result, image, lambda _: next(measured_reads))
    copied = page_reader.second_reading_marks(data, image, lambda _: next(copied_reads))

    assert copied == measured
    assert copied, "sahte okuma en az bir bloğu işaretlemeli"


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("1\\frac{{1}}{{8}}", "1 1/8"),  # çift parantezli argüman (6026417 s.13)
        ("$ 12\\frac{{5}}{{8}} $", "12 5/8"),
        ("$ -{1\\frac{1}{4}} $", "-1 1/4"),  # kesri saran grup parantezi (6026411 s.16)
        ("-{3\\frac{1}{8}}", "-3 1/8"),
        ("$ 23\\frac{1}{2} $", "23 1/2"),  # tek parantez eskisi gibi
        ("$ -^{1}/_{4} $", "-^{1}/_{4}"),  # kesir olmayan parantez dokunulmaz
        ("{x} ve {1}", "{x} ve {1}"),
        ("1\\frac{1}{8}}2", "1 1/8}2"),  # kesre ait olmayan parantez yutulmaz ("1/82" olmaz)
        ("1\\frac{{1}}{8}", "1 1/8"),  # argümanlar ayrı ayrı dengeli
    ],
)
def test_latex_fractions_with_double_or_group_braces_become_fractions(
    text: str, expected: str
) -> None:
    assert page_reader.canonical(text) == expected


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("DATE: Apr 9 ^{th} ,2025", "DATE: Apr 9th ,2025"),  # Bold s.26 (3S sorusu 12)
        ("Go lives: Apr 9^{th}, 2025", "Go lives: Apr 9th, 2025"),
        ("APR 23 ^{RD} ,2025", "APR 23RD ,2025"),
        ("1^{st} 2^{nd}", "1st 2nd"),
        ("broken stitches, etc ^{*} .", "broken stitches, etc* ."),
        # yanlış okunmuş inç işareti ve sayı üst simgesi dokunulmaz (yanlış birim olmasın)
        ("2.61^{\\circ}W", "2.61^{\\circ}W"),
        ("1.75^{{a}} W", "1.75^{{a}} W"),
        ("190gm/ m^{2}", "190gm/ m^{2}"),
    ],
)
def test_only_ordinal_and_star_superscripts_become_plain_text(text: str, expected: str) -> None:
    assert page_reader.canonical(text) == expected


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("10mm \\rightarrow 11mm", "10mm → 11mm"),  # arayüz testi 2026-12-03, 8. soru
        ("A \\leftarrow B", "A ← B"),
        ("H 0.95 \\times W 1.01 in", "H 0.95 × W 1.01 in"),
        ("\\geq 70%", "≥ 70%"),
        ("\\rightarrowtail", "\\rightarrowtail"),  # bilinmeyen komut olduğu gibi kalır
    ],
)
def test_latex_symbols_become_plain_text(text: str, expected: str) -> None:
    assert page_reader.canonical(text) == expected


def test_currency_dollar_keeps_the_count_difference() -> None:
    # Koruma (0048, geri alınan deneme): "$"lı ve "$"sız geçiş aynı değer sayılır; işaretin
    # "$" taşıyıp taşımaması serbest (cümle tarafı aşağıdaki testte).
    def marked(first: str, second: str) -> list[str]:
        return [mark.lstrip("$") for mark in page_reader.count_mismatches(first, second)]

    assert marked("Fee $16.00 per unit.", "Fee $10.00 per unit.") == ["16.00"]
    assert marked("Min: $5.00", "Min: 5.00 Max: $5.00") == ["5.00"]


@pytest.mark.parametrize(
    ("source", "second", "sentence", "quote"),
    [
        # 0048 açık 1: işaret "$16.00" olunca "$"sız cümle gizlenmiyordu.
        ("Monthly fee $16.00 per unit.", "Monthly fee $10.00 per unit.", "Ücret 16.00.", "16.00"),
        # 0048 açık 2: gösterilen ">$5000.00", işaret ">5000.00" olunca gizlenmiyordu (QM s.15).
        # Alıntı gösterilen değerin kendisi ("*").
        ("Expense Offset: >$5000.00", "Expense Offset: >>$5000.00", "Eşik {}.", "*"),
    ],
)
def test_currency_value_marked_by_the_second_reading_is_hidden(
    source: str, second: str, sentence: str, quote: str
) -> None:
    from visual_agent.domain.answer import ModelItem, PromptSource, Quote
    from visual_agent.verification.answer import verify_item

    shown = page_reader.canonical(source)
    marks = tuple(page_reader.count_mismatches(shown, page_reader.canonical(second)))
    if quote == "*":
        quote = shown.rsplit(": ", 1)[1]
    item = ModelItem(text=sentence.format(quote), quotes=(Quote(source_no=1, text=quote),))

    check = verify_item(item, {1: PromptSource(number=1, text=shown, ocr_uncertain=marks)}, "tr")

    assert marks
    assert not check.ok
    assert any(problem.startswith("OCR değeri belirsiz") for problem in check.problems)


@pytest.mark.parametrize(
    ("primary", "second", "expected"),
    [
        ("Go lives: Apr 9th, 2025", "Go lives: Apr 9th,2025", []),  # 11. soru
        ("Lot 3,201-10,000", "Lot 3, 201-10,000", ["3,201-10,000"]),  # rakam arası virgül kalır
        ("KNT-226131/LIVe Jersey", "KNT-226131/LIVE Jersey", []),  # 1. soru
        ("KNT-226131/LIVe Jersey", "KNT-226181/LIVe Jersey", ["KNT-226131/LIVe"]),
        ("Beden XS-AXL", "Beden xs-axl", ["XS-AXL"]),  # rakamsız kod harfe duyarlı (0035)
    ],
)
def test_comparison_splits_letter_comma_digit_and_ignores_case_in_numbered_tokens(
    primary: str, second: str, expected: list[str]
) -> None:
    # Dondurulmuş ölçüm kodundan bilerek ayrılır (2026-12-03); set A kaydında sonuç aynı kalır.
    assert page_reader.count_mismatches(primary, second) == expected


@pytest.mark.parametrize(
    ("primary", "second", "expected"),
    [
        ("İç paça 77.0", "İç paça 77,0", ["77.0"]),  # virgül ve nokta farklı okumadır (0008)
        ("Ölçü 812", "Ölçü B12", ["812"]),  # harf-rakam eşdeğerliği yok
        ("Beden XS-AXL", "Beden XS-4XL", ["XS-AXL"]),  # rakamsız kod da karşılaştırılır
        ("Tolerans 10", "Tolerans 1,0 ölçü 104,5", ["10"]),  # başka sayının parçası onaylamaz
        ("Uzunluk 59", "Uzunluk | 59|", []),  # tablo çizgisi değeri belirsiz yapmaz
        ("12", "12 12", ["12"]),  # geçiş sayısı da tutmalı
        ("Değer 112 cm", "Değer /12 cm", ["112"]),  # eğik çizgi "1" sayılmaz
        ("Kol 318 ölçü", "Kol 3/8 ölçü", ["318"]),  # kesir çizgisi "1" okuması değildir
        ("Tolerans ±1/2", "Tolerans +1/2", ["±1/2"]),
        ("40lbs yük", "40 lbs yük", ["40lbs"]),  # farklı bölünen parça da uyuşmaz
        ("43-3/8 ölçü", "43.3/8 ölçü", ["43-3/8"]),
    ],
)
def test_second_reading_confirms_a_value_only_with_the_same_token(
    primary: str, second: str, expected: list[str]
) -> None:
    assert page_reader.count_mismatches(primary, second) == expected
    assert ocr_score.count_mismatches(primary, second) == expected  # dondurulmuş kopyayla aynı


@pytest.mark.parametrize("result", RESULTS, ids=lambda path: f"{path.parent.name}/{path.stem}")
def test_recorded_marks_are_reproduced_and_reach_the_elements(result: Path) -> None:
    """Ölçümdeki işaretler: (1) uygulama kopyasının parçalarıyla tutarlı, (2) ölçümün gizlediği
    hücrelerdeki değerlerin hepsi uygulamanın öğelerinde belirsiz."""
    data, marks = _recorded(result)
    texts = {block: (label, content) for block, label, content in _block_texts(data)}

    for block, tokens in marks.items():
        label, content = texts[block]
        if label == "table":
            content = " ".join(cell for row in page_reader.html_rows(content) for cell in row)
        # İkinci okuma boşsa her parça uyuşmaz: ölçümdeki işaretler bu kümenin içinde olmalı.
        assert set(tokens) <= set(page_reader.count_mismatches(content, ""))
        assert tokens == sorted(tokens)

    measured_page = ocr_score.paddle_vl_page(result, 1, marks)
    hidden_by_measurement = {
        token
        for row in measured_page.rows
        for cell in row.cells
        if cell.uncertain
        for token in ocr_score.value_tokens(cell.text)
        if any(token in tokens for tokens in marks.values())
    }
    elements = page_elements(data, 1, (data["width"] * 0.24, data["height"] * 0.24), marks)
    hidden_by_application = {token for element in elements for token in element.ocr_uncertain}

    assert hidden_by_application == hidden_by_measurement


def _page(blocks: list[dict[str, Any]]) -> dict[str, Any]:
    return {"width": 1000, "height": 2000, "parsing_res_list": blocks}


def _block(block_id: int, label: str, content: str) -> dict[str, Any]:
    return {
        "block_id": block_id,
        "block_label": label,
        "block_content": content,
        "block_bbox": [100, 200, 500, 400],
    }


def test_table_rows_carry_headers_boxes_and_only_their_own_uncertain_values() -> None:
    table = (
        "<table><tr><td>Kod</td><td>S</td><td>M</td></tr>"
        "<tr><td>BL010</td><td>27½</td><td>28</td></tr>"
        "<tr><td>BL020</td><td>14⅞</td><td>15</td></tr></table>"
    )

    rows = page_elements(_page([_block(3, "table", table)]), 2, (500.0, 1000.0), {3: ["7/8"]})

    assert [row.kind for row in rows] == [ElementKind.TABLE_ROW, ElementKind.TABLE_ROW]
    assert rows[0].text == "Kod: BL010 | S: 27 1/2 | M: 28"
    assert rows[1].text == "Kod: BL020 | S: 14 7/8 | M: 15"
    assert (rows[0].ocr_uncertain, rows[1].ocr_uncertain) == ((), ("7/8",))
    assert all(row.from_ocr for row in rows)
    box = rows[0].location.boxes[0]
    assert (box.page, box.left, box.top, box.right, box.bottom) == (2, 50.0, 100.0, 250.0, 200.0)


def test_single_row_table_keeps_its_values() -> None:
    table = "<table><tr><td>Tork</td><td>210 Nm</td></tr></table>"

    rows = page_elements(_page([_block(0, "table", table)]), 1, (500.0, 1000.0), {})

    assert [row.text for row in rows] == ["Tork | 210 Nm"]


def test_text_and_title_blocks_become_text_and_heading_and_empty_blocks_are_dropped() -> None:
    blocks = [
        _block(0, "paragraph_title", "Bakım"),
        _block(1, "text", "Filtre 750 saatte\ndeğişir."),
        _block(2, "image", ""),
    ]

    elements = page_elements(_page(blocks), 1, (500.0, 1000.0), {1: ["750"]})

    assert [(e.kind, e.text) for e in elements] == [
        (ElementKind.HEADING, "Bakım"),
        (ElementKind.TEXT, "Filtre 750 saatte değişir."),
    ]
    assert elements[1].ocr_uncertain == ("750",)


def _rows(html: str) -> list[str]:
    return [
        e.text for e in page_elements(_page([_block(0, "table", html)]), 1, (500.0, 1000.0), {})
    ]


def test_table_whose_header_lost_a_cell_is_written_as_read() -> None:
    """Fotoğraf kaydı (2026-11-17): başlığın ilk hücresi düştü, "Bel" satırı "S: Bel | M: 38,0"
    diye yazıldı (doğrusu S 38,0, M 40,0). Değer yanlış sütunun adını almamalı."""
    html = (
        "<table><tr><td>S</td><td>M</td><td>L</td><td>Tolerans (cm)</td></tr>"
        "<tr><td>Bel</td><td>38,0</td><td>40,0</td><td>42,0</td><td>1,0</td></tr>"
        "<tr><td>Kalça</td><td>47,0</td><td>49,0</td><td>51,0</td><td>1,0</td></tr></table>"
    )

    assert _rows(html) == [
        "S | M | L | Tolerans (cm)",
        "Bel | 38,0 | 40,0 | 42,0 | 1,0",
        "Kalça | 47,0 | 49,0 | 51,0 | 1,0",
    ]


def test_table_with_a_short_data_row_is_written_as_read() -> None:
    html = (
        "<table><tr><td>Ölçü</td><td>S</td><td>M</td></tr>"
        "<tr><td>Bel</td><td>38,0</td><td>40,0</td></tr>"
        "<tr><td>Kalça</td><td>49,0</td></tr></table>"
    )

    assert _rows(html) == ["Ölçü | S | M", "Bel | 38,0 | 40,0", "Kalça | 49,0"]


def test_table_with_equal_rows_keeps_its_header() -> None:
    html = (
        "<table><tr><td>Ölçü</td><td>S</td><td>M</td></tr>"
        "<tr><td>Bel</td><td>38,0</td><td>40,0</td></tr>"
        "<tr><td>Kalça</td><td>47,0</td><td>49,0</td></tr></table>"
    )

    assert _rows(html) == ["Ölçü: Bel | S: 38,0 | M: 40,0", "Ölçü: Kalça | S: 47,0 | M: 49,0"]


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        (None, None),
        ("  ", None),
        ("local", ReaderConfig("local")),
        (
            "mlx-vlm-server@http://localhost:8111/",
            ReaderConfig("mlx-vlm-server", "http://localhost:8111/"),
        ),
    ],
)
def test_reader_setting_is_one_value(value: str | None, expected: ReaderConfig | None) -> None:
    assert parse_reader_setting(value) == expected


@pytest.mark.parametrize("value", ["mlx-vlm-server", "local@http://x/", "@http://x/", "a@ftp://x"])
def test_malformed_reader_setting_is_refused(value: str) -> None:
    with pytest.raises(ValueError, match="VA_PAGE_READER"):
        parse_reader_setting(value)


@pytest.mark.parametrize(
    "url",
    [
        "http://127.0.0.1:8111/",
        "http://192.168.1.20:8111/",
        "http://10.0.0.5:8111/",
        "http://mac-studio.local:8111/",
        "http://[::1]:8111/",
    ],
)
def test_reader_server_on_this_machine_or_local_network_is_accepted(url: str) -> None:
    assert parse_reader_setting(f"mlx-vlm-server@{url}") == ReaderConfig("mlx-vlm-server", url)


@pytest.mark.parametrize(
    "url", ["https://ocr.example.com/", "http://8.8.8.8:8111/", "http://reader:8111/"]
)
def test_remote_reader_server_is_refused(url: str) -> None:
    """Sayfa görüntüsü bütün sayfadır; ZDR denetimi olmayan uzak sunucuya gitmez (kural 4)."""
    with pytest.raises(ValueError, match="yerel ağ"):
        parse_reader_setting(f"mlx-vlm-server@{url}")


def _scan_pages(path: Path, count: int) -> Path:
    pages = [Image.new("RGB", (600, 800), "white") for _ in range(count)]
    for page in pages:
        ImageDraw.Draw(page).rectangle((100, 100, 300, 160), fill="black")
    pages[0].save(path, "PDF", resolution=72.0, save_all=True, append_images=pages[1:])
    return path


def _scan(path: Path, blank: bool = False, dpi: float = 72.0) -> Path:
    image = Image.new("RGB", (600, 800), "white")
    if not blank:
        ImageDraw.Draw(image).rectangle((100, 100, 300, 160), fill="black")
    image.save(path, "PDF", resolution=dpi)
    return path


@pytest.mark.parametrize("dpi", [71.9, 72.0, 120.0, 300.0])
def test_scan_is_read_at_its_own_resolution_not_resampled(tmp_path: Path, dpi: float) -> None:
    sizes: list[tuple[int, int]] = []

    def read_page(image: Path) -> dict[str, Any]:
        sizes.append(Image.open(image).size)
        return {"width": 600, "height": 800, "parsing_res_list": []}

    read_scanned_pages(_scan(tmp_path / "t.pdf", dpi=dpi), [1], tmp_path, read_page, lambda _: "")

    [(width, height)] = sizes  # 71,9 dpi: sayfa ölçüsünün yuvarlaması bir piksel oynatır
    assert width == 600 and abs(height - 800) <= 1


@pytest.mark.parametrize(
    ("pixels", "dpi", "read_size"),
    [
        ((60, 80), 20.0, (900, 1200)),  # 72 dpi'dan düşük görüntü tarama değil: 300 dpi
        ((1200, 1600), 1200.0, (600, 800)),  # çok yüksek çözünürlük 600 dpi'ye iner
    ],
)
def test_scan_resolution_outside_limits_is_not_used(
    tmp_path: Path, pixels: tuple[int, int], dpi: float, read_size: tuple[int, int]
) -> None:
    sizes: list[tuple[int, int]] = []

    def read_page(image: Path) -> dict[str, Any]:
        sizes.append(Image.open(image).size)
        return {"width": read_size[0], "height": read_size[1], "parsing_res_list": []}

    scan = Image.new("RGB", pixels, "white")
    ImageDraw.Draw(scan).rectangle((5, 5, pixels[0] // 2, pixels[1] // 4), fill="black")
    scan.save(tmp_path / "t.pdf", "PDF", resolution=dpi)

    read_scanned_pages(tmp_path / "t.pdf", [1], tmp_path, read_page, lambda _: "")

    [(width, height)] = sizes  # PDF'teki sayfa ölçüsünün yuvarlaması bir piksel oynatabilir
    assert abs(width - read_size[0]) <= 1 and abs(height - read_size[1]) <= 1


def test_scanned_page_is_read_and_checked_by_the_second_reading(tmp_path: Path) -> None:
    seen: list[Path] = []

    def read_page(image: Path) -> dict[str, Any]:
        seen.append(image)
        width, height = Image.open(image).size
        block = _block(0, "text", "Basınç 185 bar, kod ZP-4471")
        return {"width": width, "height": height, "parsing_res_list": [block]}

    elements = read_scanned_pages(
        _scan(tmp_path / "t.pdf"), [1], tmp_path, read_page, lambda _: "Basınç 135 bar ZP-4471"
    )

    assert len(seen) == 1
    assert [e.text for e in elements] == ["Basınç 185 bar, kod ZP-4471"]
    assert elements[0].ocr_uncertain == ("185",)
    assert elements[0].location.page == 1


def test_document_waits_when_no_reader_is_configured(tmp_path: Path) -> None:
    with pytest.raises(ReaderUnavailable, match="VA_PAGE_READER"):
        read_scanned_pages(_scan(tmp_path / "t.pdf"), [1], tmp_path, None, lambda _: "")


def test_blank_page_needs_no_reader(tmp_path: Path) -> None:
    blank = _scan(tmp_path / "bos.pdf", blank=True)

    assert read_scanned_pages(blank, [1], tmp_path, None, lambda _: "") == []


def _region(left: float, top: float, right: float, bottom: float) -> Box:
    return Box(
        page=1, left=left, top=top, right=right, bottom=bottom, page_width=600, page_height=800
    )


def test_embedded_image_is_cropped_read_and_placed_back_on_its_page(tmp_path: Path) -> None:
    """Karar 0028: gömülü görsel kendi pikselleriyle kırpılıp okunur; kutular sayfaya taşınır."""
    sizes: list[tuple[int, int]] = []

    def read_page(image: Path) -> dict[str, Any]:
        sizes.append(Image.open(image).size)
        block = {**_block(0, "text", "Basınç 185 bar"), "block_bbox": [50, 20, 250, 80]}
        return {"width": 300, "height": 100, "parsing_res_list": [block]}

    [element] = read_embedded_images(
        _scan(tmp_path / "t.pdf"),
        [_region(50, 80, 350, 180)],
        tmp_path,
        read_page,
        lambda _: "Basınç 135 bar",
    )

    assert sizes == [(300, 100)]
    assert (element.text, element.from_ocr, element.ocr_uncertain) == (
        "Basınç 185 bar",
        True,
        ("185",),
    )
    box = element.location.boxes[0]
    assert (box.left, box.top, box.right, box.bottom, box.page_width) == (100, 100, 300, 160, 600)


def _two_images(path: Path, rotate: int = 0) -> Path:
    """Sayfada iki görsel: biri 2 kat, öbürü 0,5 kat çözünürlükte; biri sayfadan taşar."""
    canvas = Canvas(str(path), pagesize=(600, 800))
    canvas.setPageRotation(rotate)
    for size, at, drawn in [
        ((600, 200), (0, 600), (300, 100)),
        ((100, 50), (-100, 300), (200, 100)),
    ]:
        image = Image.new("RGB", size, "white")  # işaret görselin sağında: sayfada görünür
        ImageDraw.Draw(image).rectangle((size[0] * 0.6, 10, size[0] - 5, 30), fill="black")
        canvas.drawImage(ImageReader(image), *at, *drawn)
    canvas.drawString(100, 100, "Metinli sayfa " * 6)
    canvas.save()
    return path


def test_each_embedded_image_is_read_at_its_own_resolution_within_limits(tmp_path: Path) -> None:
    from visual_agent.ingest.tools import inspect_pdf

    sizes: list[tuple[int, int]] = []

    def read_page(image: Path) -> dict[str, Any]:
        sizes.append(Image.open(image).size)
        return {"width": 1, "height": 1, "parsing_res_list": []}

    pdf = _two_images(tmp_path / "iki.pdf")
    [page] = inspect_pdf(pdf)
    boxes = sorted(page.image_boxes, key=lambda box: box.top)
    # Sayfadan taşan görselin kutusu sayfayla kesişir; 0,5 kat çözünürlük 72 dpi'ye çıkar.
    assert [(box.left, box.top, box.right, box.bottom) for box in boxes] == [
        (0, 100, 300, 200),
        (0, 400, 100, 500),
    ]
    read_embedded_images(pdf, boxes, tmp_path, read_page, str)
    assert sizes == [(600, 200), (100, 100)]


def test_image_inside_a_form_xobject_gets_its_box_on_the_page(tmp_path: Path) -> None:
    """Form XObject içindeki görselin sınırı formun koordinatındadır: kutu formun ve onu
    içeren formun matrisiyle sayfaya taşınır (Quality Manual s.27'de altbilgi okunuyordu)."""
    from visual_agent.ingest.tools import inspect_pdf

    path = tmp_path / "form.pdf"
    canvas = Canvas(str(path), pagesize=(600, 800))
    canvas.beginForm("ic")
    canvas.drawImage(ImageReader(Image.new("RGB", (40, 20), "red")), 10, 20, 100, 50)
    canvas.endForm()
    canvas.beginForm("dis")
    canvas.translate(5, 5)
    canvas.doForm("ic")
    canvas.endForm()
    canvas.translate(300, 400)
    canvas.scale(2, 2)
    canvas.doForm("ic")  # sayfada 320–520 x 440–540 (PDF koordinatı)
    canvas.scale(0.5, 0.5)
    canvas.translate(-250, -300)
    canvas.doForm("dis")  # iç içe: sayfada 65–165 x 125–175
    canvas.save()

    [page] = inspect_pdf(path)

    assert sorted((b.left, b.top, b.right, b.bottom) for b in page.image_boxes) == [
        (65, 625, 165, 675),
        (320, 260, 520, 360),
    ]


def test_image_on_a_rotated_text_page_sends_the_whole_page_to_the_reader(tmp_path: Path) -> None:
    from visual_agent.ingest.text_layer import PageKind
    from visual_agent.ingest.tools import inspect_pdf

    [page] = inspect_pdf(_two_images(tmp_path / "doner.pdf", rotate=90))

    assert page.kind is PageKind.SCANNED


_SEEN = [f"sozcuk{chr(97 + index)}" for index in range(20)]


@pytest.mark.parametrize(
    ("seen", "layer", "missing"),
    [
        (_SEEN, "❑ ❑ 8->9 10->11", True),  # Bold s.12: yazı çizim, katmanda yalnız kutular
        (_SEEN, " ".join(_SEEN), False),  # katman tam
        (_SEEN, " ".join(_SEEN[:10]), True),  # 10 eksik, yarısı: sınırda gider
        (_SEEN, " ".join(_SEEN[:11]), False),  # 9 eksik: 10'dan az
        (_SEEN[:9], "", False),  # görünen 9 sözcük (logo, kapak)
        ([*_SEEN, *_SEEN, *_SEEN], " ".join(_SEEN * 2), False),  # 20/60 eksik (altbilgi damgası)
    ],
    ids=["cizim", "tam", "sinir", "az-eksik", "az-sozcuk", "damga"],
)
def test_page_whose_visible_text_is_mostly_missing_from_the_layer(
    seen: list[str], layer: str, missing: bool
) -> None:
    from visual_agent.ingest.tools import text_layer_missing

    assert text_layer_missing(seen, layer) is missing


_WORDS = [f"sozcuk{chr(97 + index)}" for index in range(12)]


def _tsv(confidence: float, at: tuple[float, float]) -> str:
    """Tesseract TSV: 12 sözcük, verilen sayfa noktasında (pt, üstten), 150 dpi pikselle."""
    x, y = (round(v * 150 / 72) for v in at)
    head = ["level", "page", "block", "par", "line", "word"]
    head += ["left", "top", "width", "height", "conf", "text"]
    rows = [
        ["5", "1", "1", "1", "1", str(n), str(x - 5), str(y - 5), "10", "10", str(confidence), w]
        for n, w in enumerate(_WORDS)
    ]
    return "\n".join("\t".join(row) for row in [head, *rows])


@pytest.mark.parametrize(
    ("reply", "kind"),
    [
        (_tsv(95, (400, 300)), "weak"),  # görünen yazı katmanda yok, okunan görsellerin dışında
        (_tsv(50, (400, 300)), "text"),  # Tesseract emin değil: sayılmaz
        (_tsv(95, (150, 150)), "text"),  # okuyucuya zaten giden görselin içinde
        ("\t".join(["5"] * 10 + ["yuksek", "x"]) + "\n" * 2, "text"),  # bozuk TSV
        (subprocess.TimeoutExpired("tesseract", 120), "text"),  # sayım belgeyi düşürmez
    ],
    ids=["katmanda-yok", "dusuk-guven", "gorsel-icinde", "bozuk-tsv", "zaman-asimi"],
)
def test_page_whose_visible_text_is_missing_goes_to_the_reader(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, reply: str | Exception, kind: str
) -> None:
    from visual_agent.ingest import tools

    def fake_tesseract(*_: Any) -> str:
        if isinstance(reply, Exception):
            raise reply
        return reply

    monkeypatch.setattr(tools, "tesseract_text", fake_tesseract)
    pdf = _two_images(tmp_path / "s.pdf")

    [counted] = tools.inspect_pdf(pdf, tesseract="t")
    [plain] = tools.inspect_pdf(pdf)

    assert counted.kind.value == kind
    assert plain.kind.value == "text"  # Tesseract verilmezse sayım yok


def test_visible_text_already_in_the_layer_keeps_the_page_text(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from visual_agent.ingest import tools

    monkeypatch.setattr(tools, "tesseract_text", lambda *_: _tsv(95, (400, 300)))
    monkeypatch.setattr(tools, "_page_text", lambda _: " ".join(_WORDS) + " metinli sayfa " * 6)

    [page] = tools.inspect_pdf(_two_images(tmp_path / "s.pdf"), tesseract="t")

    assert page.kind.value == "text"


def test_application_counts_and_paces_only_the_reader_model(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from visual_agent.ingest import tools
    from visual_agent.ingest.external import ExternalTools

    found = tools.default_tools(ExternalTools(None, "t", frozenset({"tur", "eng"})))
    assert isinstance(found.inspect_pdf, functools.partial)
    assert found.inspect_pdf.keywords["tesseract"] == "t"

    paced: dict[str, bool] = {}
    original = page_reader.cloud_reader

    def recording(config: Any, model: str, prompt: str, *args: Any, **kwargs: Any) -> Any:
        paced[f"{model}:{prompt[:12]}"] = kwargs.get("paced", False)
        return original(config, model, prompt, *args, **kwargs)

    monkeypatch.setattr(tools, "cloud_reader", recording)
    tools._cloud_readers(_OpenRouter(reply="x").config(tmp_path))

    qwen = {key: value for key, value in paced.items() if key.startswith(QWEN)}
    gemma = {key: value for key, value in paced.items() if key.startswith(GEMMA)}
    assert len(qwen) == 2 and all(qwen.values())  # denetim ve şekil okuma
    assert len(gemma) == 2 and not any(gemma.values())  # şekil denetimi, kesirde üçüncü okuma


def test_counting_needs_the_same_languages_as_the_second_reading() -> None:
    from visual_agent.ingest.external import ExternalTools
    from visual_agent.ingest.tools import _counting_tesseract

    ready = ExternalTools(None, "t", frozenset({"tur", "eng", "osd"}))
    english_only = ExternalTools(None, "t", frozenset({"eng"}))

    assert _counting_tesseract(ready) == "t"
    assert _counting_tesseract(english_only) is None
    assert _counting_tesseract(ExternalTools(None, None)) is None


def test_heading_inside_an_embedded_image_opens_no_section() -> None:
    region = _region(100, 100, 300, 300)
    [element] = page_elements(
        _page([_block(0, "paragraph_title", "PNT-1162 etiketi")]),
        1,
        (600.0, 800.0),
        {},
        region=region,
    )

    assert element.kind is ElementKind.TEXT


def test_embedded_image_waits_for_the_reader_unless_it_is_blank(tmp_path: Path) -> None:
    scan = _scan(tmp_path / "t.pdf")
    with pytest.raises(ReaderUnavailable):
        read_embedded_images(scan, [_region(50, 80, 350, 180)], tmp_path, None, lambda _: "")
    assert read_embedded_images(scan, [_region(400, 400, 500, 500)], tmp_path, None, str) == []


def test_unreachable_server_means_waiting_not_failure(tmp_path: Path) -> None:
    reader = PaddleVlReader(ReaderConfig("mlx-vlm-server", "http://127.0.0.1:9/"))

    with pytest.raises(ReaderUnavailable, match="ulaşılamadı"):
        reader.read(tmp_path / "s1.png")


def test_blocks_go_to_the_server_one_at_a_time(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Aynı anda giden istekleri sunucu birlikte işler; çıktı isteklerin denk gelişine göre
    değişir (2026-11-18: aynı fotoğrafta başlık hücresi bir okumada düştü, değerler kaydı)."""
    seen: dict[str, Any] = {}

    class FakePipeline:
        def __init__(self, **kwargs: Any) -> None:
            seen.update(kwargs)

        def predict(self, _: str) -> list[Any]:
            return [type("Result", (), {"json": {"res": {"parsing_res_list": []}}})()]

    monkeypatch.setitem(
        __import__("sys").modules, "paddleocr", type("M", (), {"PaddleOCRVL": FakePipeline})
    )
    monkeypatch.setattr("httpx.get", lambda *_, **__: None)

    PaddleVlReader(ReaderConfig("mlx-vlm-server", "http://127.0.0.1:8111/")).read(
        tmp_path / "s.png"
    )

    assert seen["vl_rec_max_concurrency"] == 1


def test_reader_output_is_cached_by_image_and_backend(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    calls: list[str] = []

    class FakePipeline:
        def __init__(self, **_: Any) -> None:
            pass

        def predict(self, path: str) -> list[Any]:
            calls.append(path)
            blocks = [{"block_id": len(calls), "block_content": "okundu"}]
            return [type("Result", (), {"json": {"res": {"parsing_res_list": blocks}}})()]

    monkeypatch.setitem(
        __import__("sys").modules, "paddleocr", type("M", (), {"PaddleOCRVL": FakePipeline})
    )
    monkeypatch.setattr("httpx.get", lambda *_, **__: None)
    cache = tmp_path / "paddle"
    page, other = tmp_path / "s1.png", tmp_path / "s2.png"
    Image.new("L", (40, 20), 255).save(page)
    Image.new("L", (40, 20), 0).save(other)
    local = PaddleVlReader(ReaderConfig("local"), cache)

    first = local.read(page)
    again = PaddleVlReader(ReaderConfig("local"), cache).read(page)  # yeni süreç gibi
    local.read(other)  # başka görüntü
    PaddleVlReader(ReaderConfig("mlx-vlm-server", "http://127.0.0.1:8111/"), cache).read(page)

    assert again == first
    assert len(calls) == 3  # yalnız aynı arka uç ve aynı görüntü önbellekten
    assert len(list(cache.glob("*.json"))) == 3


def test_image_file_is_read_with_its_own_pixels_and_orientation(tmp_path: Path) -> None:
    photo = Image.new("RGB", (900, 500), "white")
    ImageDraw.Draw(photo).rectangle((50, 50, 400, 120), fill="black")
    source = tmp_path / "foto.png"
    photo.save(source)
    converted = tmp_path / "foto.pdf"
    photo.resize((300, 167)).save(converted, "PDF", resolution=150.0)  # küçültülmüş kopya
    sizes: list[tuple[int, int]] = []

    def read_page(image: Path) -> dict[str, Any]:
        sizes.append(Image.open(image).size)
        block = _block(0, "text", "Tork 210 Nm")
        return {"width": 900, "height": 500, "parsing_res_list": [block]}

    elements = read_scanned_pages(converted, [1], tmp_path, read_page, lambda _: "210", source)

    assert sizes == [(900, 500)]
    box = elements[0].location.boxes[0]
    assert box.page_width == pytest.approx(144.0) and box.left == pytest.approx(16.0)


def _layered_pdf(path: Path, order: str, invisible: bool, cover: bool = True) -> Any:
    """order: "image-text" (metin üstte) ya da "text-image" (metin görüntünün altında)."""
    canvas = Canvas(str(path), pagesize=(400, 600))
    scan = ImageReader(Image.new("RGB", (40, 60), "white"))

    def draw_image() -> None:
        size = (400, 600) if cover else (80, 80)
        canvas.drawImage(scan, 0, 0, *size)

    def draw_text() -> None:
        for line in range(3):
            text = canvas.beginText(40, 500 - 40 * line)
            if invisible:
                text.setTextRenderMode(3)
            text.textLine("Bel 38,0 cm tolerans 1,0")
            canvas.drawText(text)

    for step in order.split("-"):
        draw_image() if step == "image" else draw_text()
    canvas.save()
    return pypdfium2.PdfDocument(path)[0]


@pytest.mark.parametrize(
    ("order", "invisible", "cover", "expected"),
    [
        ("image-text", True, True, True),  # ocrmypdf: görüntünün üstünde görünmez metin
        ("text-image", False, True, True),  # metin görüntünün altında kalmış
        ("image-text", False, True, False),  # dijital sayfa: arka plan görüntüsü, görünür metin
        ("image-text", True, False, False),  # küçük görsel: sayfa taranmış değil
        ("text", False, True, False),  # yalnız metin
        ("image", False, True, False),  # yalnız görüntü: zaten metin katmanı yok
    ],
)
def test_text_hidden_under_a_page_covering_image_is_an_ocr_layer(
    tmp_path: Path, order: str, invisible: bool, cover: bool, expected: bool
) -> None:
    page = _layered_pdf(tmp_path / "s.pdf", order, invisible, cover)

    assert is_ocr_layer(page, 400.0 * 600.0) is expected


COVER_FORM = (
    "<table><tr><td>Sample Status</td><td>Fit Approved, Hold Sampling</td>"
    "<td>Main Material #</td><td>KNT-222888</td><td>Modified By</td><td>Eunbi Kim</td></tr>"
    '<tr><td colspan="2">Supplier Request Round</td><td>Material Description</td>'
    "<td>PacMan - Fleece - Solid</td><td></td><td></td></tr>"
    "<tr><td>Regional Fit</td><td>US</td><td>Created By</td><td>Christianah Owolabi</td>"
    "<td></td><td></td></tr></table>"
)
"""6013448 kapak sayfasının okuyucudan gelen ham tablosu: etiket ile değeri aynı satırda."""


def _table_texts(html: str) -> list[str]:
    elements = page_elements(_page([_block(0, "table", html)]), 1, (500.0, 1000.0), {})
    return [element.text for element in elements]


def test_form_table_rows_stay_as_read_and_keep_label_next_to_its_value() -> None:
    texts = _table_texts(COVER_FORM)

    assert texts[0].startswith("Sample Status | Fit Approved, Hold Sampling | Main Material #")
    # Etiketin değeri boş: yeri korunur, bir sonraki etiket onun değeri sanılmaz (sınır seti C2).
    assert (
        texts[1]
        == "Supplier Request Round | (boş) | Material Description | PacMan - Fleece - Solid"
    )
    assert texts[2] == "Regional Fit | US | Created By | Christianah Owolabi"
    assert not any("Sample Status: Regional Fit" in text for text in texts)


def _form_texts(html: str, *second: Sequence[str]) -> list[str]:
    marks = page_reader.RowMarks()
    marks.second = tuple(tuple(row) for row in second)
    rows = page_elements(
        _page([_block(0, "table", html)]), 1, (5.0, 9.0), {}, tables={(0, 0): marks}
    )
    return [row.text for row in rows]


def _cells_html(*rows: Sequence[str]) -> str:
    cells = ("".join(c if c.startswith("<td") else f"<td>{c}</td>" for c in row) for row in rows)
    return "<table>" + "".join(f"<tr>{row}</tr>" for row in cells) + "</table>"


@pytest.mark.parametrize(
    ("rows", "second", "wrong"),
    [
        # Kayıt tablosunun devamı (başlık önceki sayfada): ikinci okuma da hücre hücre yazar;
        # bitişik iki hücre çift kanıtı değildir ("Enzyme: 15" sürenin değeri).
        (
            [["Pre-wash", "40", "Enzyme", "15"], ["Main wash", "60", "Detergent", "30"]],
            [["Pre-wash", "40", "Enzyme", "15"], ["Main wash", "60", "Detergent", "30"]],
            "Detergent: 30",
        ),
        # Satırın tamamını tek hücreye yazan ikinci okuma da kanıt değildir.
        (
            [["Shell", "Knit", "Navy", "2"], ["Lining", "Woven", "Black", "4"]],
            [["Shell Knit Navy 2"], ["Lining Woven Black 4"]],
            "Navy: 2",
        ),
        # Doldurulmuş form satırının altındaki boş kayıt formunun başlığı.
        (
            [
                ["Department", "Sewing", "Supervisor", "Ayse Kaya"],
                ["Date", "Time", "Operator Name", "Remarks"],
                ["", "", "", ""],
            ],
            [
                ["Department", "Sewing", "Supervisor", "Ayse Kaya"],
                ["Date", "Time", "Operator Name", "Remarks"],
            ],
            "Date: Time",
        ),
        # Alt satıra inen birleşik hücre: ikinci satırın hücreleri bir yer kayar.
        (
            [
                [
                    '<td rowspan="2">Colorway</td>',
                    "Navy",
                    '<td rowspan="2">Weight</td>',
                    "180 gsm",
                    "Season",
                    "FW27",
                ],
                ["White", "200 gsm", "Gender", "Mens"],
            ],
            [
                ["Colorway", "Navy"],
                ["White 200 gsm"],
                ["Weight", "180 gsm"],
                ["Season", "FW27"],
                ["Gender", "Mens"],
            ],
            "White: 200 gsm",
        ),
        # Yan yana birleşik hücre: ikinci okuma çifti kurmuyorsa çift yok.
        (
            [
                ['<td colspan="2">Gender</td>', "Mens", "Division", "Apparel", "Region"],
                ["Season", "Fall", "Fabric", "Knit", "Fit", "Slim"],
            ],
            [
                ["Gender", "Mens", "Division", "Apparel", "Region"],
                ["Season", "Fall", "Fabric", "Knit", "Fit", "Slim"],
            ],
            "Mens: Division",
        ),
        # Yalnız noktalamadan oluşan değer etiketin kendisiyle doğrulanmaz.
        (
            [["Size Range", "-", "Season", "FW27"], ["Gender", "Mens", "Division", "Apparel"]],
            [
                ["Size Range", "XS-XXL"],
                ["Season", "FW27"],
                ["Gender", "Mens"],
                ["Division", "Apparel"],
            ],
            "Size Range: -",
        ),
    ],
)
def test_form_pair_needs_the_second_reading_to_pair_it_too(
    rows: list[list[str]], second: list[list[str]], wrong: str
) -> None:
    # Koruma (0050, geri alınan deneme): ilk sürümde yanlış etikete bağlanan satırlar.
    texts = _form_texts(_cells_html(*rows), *second)

    assert not any(wrong in text for text in texts)


@pytest.mark.parametrize(
    ("rows", "sentence", "quote"),
    [
        # Birimli etiket ("Fabric Width (mm)"): ilk sürümün açığı.
        (
            [
                ["Fabric Width (mm)", "56", "Panel Length (cm)", "40"],
                ["Fabric", "Knit", "Season", "FW27"],
            ],
            "Panel length is 40 mm.",
            "40",
        ),
        # Değerdeki parantezli birim: satırın ilk hücresi "Torque: 25 (Nm)" olunca doğrulayıcı
        # birimi satırın bütün değerlerine sayıyordu (`_row_measures`, 0052 öncesi).
        (
            [["Torque", "25 (Nm)", "Speed", "1500"], ["Material", "Steel", "Finish", "Zinc"]],
            "Speed is 1500 Nm.",
            "1500",
        ),
        # Tam genişlikli parantez: doğrulayıcı NFKC ile "(mm)" okur.
        (
            [["Width（mm）", "56", "Length", "40"], ["Fabric", "Knit", "Season", "FW27"]],
            "The length is 40 mm.",
            "40",
        ),
    ],
)
def test_unit_of_one_form_cell_does_not_pass_for_the_other_values(
    rows: list[list[str]], sentence: str, quote: str
) -> None:
    # Koruma (0050, düzeltme turundan sonra ikinci incelemenin iki açığı): ikinci okuma çiftleri
    # ayrı satırlara yazsa da satırın ilk hücresindeki birim öbür değerin birimi sayılmaz.
    from visual_agent.domain.answer import ModelItem, PromptSource
    from visual_agent.domain.answer import Quote as AnswerQuote
    from visual_agent.verification.answer import verify_item

    second = [pair for row in rows for pair in (row[:2], row[2:])]
    texts = [text for text in _form_texts(_cells_html(*rows), *second) if quote in text]
    item = ModelItem(text=sentence, quotes=(AnswerQuote(source_no=1, text=quote),))

    assert texts
    for text in texts:
        source = PromptSource(number=1, text=text, is_table_row=True, from_ocr=True, language="en")
        assert not verify_item(item, {1: source}, "en").ok


def test_form_table_whose_first_value_is_a_number_is_not_a_header_table() -> None:
    form = (
        "<table><tr><td>Style #</td><td>6013448</td><td>Product Family</td><td>Fleece</td></tr>"
        "<tr><td>Style Name</td><td>UA Rival Flc Hoodie</td><td>Fit Type</td><td>Regular</td></tr>"
        "<tr><td>Sub Category</td><td>Sportstyle</td><td>Size Range</td>"
        "<td>XS-4XL, SMT-4XLT</td></tr>"
        "<tr><td>Product Team</td><td>Mens</td><td>Actual Sizes</td><td>XS-4XLT</td></tr></table>"
    )

    texts = _table_texts(form)

    assert texts[0] == "Style # | 6013448 | Product Family | Fleece"
    assert texts[2] == "Sub Category | Sportstyle | Size Range | XS-4XL, SMT-4XLT"


def test_measurement_table_with_numbered_size_names_keeps_its_header() -> None:
    table = (
        "<table><tr><td>Dim</td><td>Description</td><td>Tol (-)</td><td>XS</td><td>3XL</td></tr>"
        "<tr><td>BL005</td><td>Front Length</td><td>-3/8</td><td>24</td><td>29</td></tr>"
        "<tr><td>SL005</td><td>Sleeve Length</td><td>-1/4</td><td>25 1/2</td><td>30</td></tr>"
        "</table>"
    )

    texts = _table_texts(table)

    assert texts[0] == "Dim: BL005 | Description: Front Length | Tol (-): -3/8 | XS: 24 | 3XL: 29"
    assert len(texts) == 2


def test_text_only_table_has_no_header_evidence_and_stays_as_read() -> None:
    table = (
        "<table><tr><td>Kolon</td><td>Tip</td></tr><tr><td>ADI</td><td>VARCHAR</td></tr></table>"
    )

    assert _table_texts(table) == ["Kolon | Tip", "ADI | VARCHAR"]


def test_empty_cells_keep_their_place_only_inside_rows_read_as_is() -> None:
    form = (
        "<table><tr><td>Gender</td><td>Mens</td><td>Graphic Fit Block Reference</td><td></td></tr>"
        "<tr><td>Division</td><td></td><td>Season</td><td>FW27</td></tr>"
        "<tr><td></td><td></td><td>Fit Type</td><td>Regular</td></tr></table>"
    )
    measure = (
        "<table><tr><td>Dim</td><td>S</td><td>M</td></tr>"
        "<tr><td>BL005</td><td></td><td>25</td></tr><tr><td>SL005</td><td>26</td><td>27</td></tr>"
        "</table>"
    )

    assert _table_texts(form) == [
        "Gender | Mens | Graphic Fit Block Reference",
        "Division | (boş) | Season | FW27",
        "(boş) | (boş) | Fit Type | Regular",
    ]
    # Başlıklı tabloda boş hücre zaten yazılmaz; biçim değişmez.
    assert _table_texts(measure) == ["Dim: BL005 | M: 25", "Dim: SL005 | S: 26 | M: 27"]


def _heading_page(title: str) -> dict[str, Any]:
    return {
        "width": 600,
        "height": 800,
        "parsing_res_list": [
            {
                "block_id": 0,
                "block_label": "paragraph_title",
                "block_content": title,
                "block_bbox": [0, 0, 300, 20],
            }
        ],
    }


def test_reader_heading_that_carries_a_value_stays_searchable_as_text() -> None:
    """B7: docling yolundaki kural okuyucu yolunda da: değer taşıyan başlık yalnız bölüm adı
    olursa aranamaz ve alıntılanamazdı."""
    elements = page_reader.page_elements(
        _heading_page('1. Hood crossover should be 7/8"'), 1, (600.0, 800.0), {}
    )

    assert [element.kind for element in elements] == [ElementKind.HEADING, ElementKind.TEXT]
    assert elements[1].text == elements[0].text
    assert elements[1].from_ocr


def test_reader_heading_with_only_a_list_number_stays_a_heading() -> None:
    elements = page_reader.page_elements(_heading_page("3. Kurulum"), 1, (600.0, 800.0), {})

    assert [element.kind for element in elements] == [ElementKind.HEADING]


def _html(rows: list[list[str]]) -> str:
    cells = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in row) + "</tr>" for row in rows)
    return f"<table>{cells}</table>"


def _empty_read(image: Path) -> dict[str, Any]:
    width, height = Image.open(image).size
    return {"width": width, "height": height, "parsing_res_list": []}


def test_reading_reports_progress_after_every_image_and_page(tmp_path: Path) -> None:
    from visual_agent.ingest.tools import inspect_pdf

    reported: list[tuple[str, int, int]] = []
    token = INGEST_PROGRESS.set(lambda kind, done, total: reported.append((kind, done, total)))
    try:
        pdf = _two_images(tmp_path / "iki.pdf")
        [page] = inspect_pdf(pdf)
        read_embedded_images(pdf, list(page.image_boxes), tmp_path, _empty_read, str)
        read_scanned_pages(_scan(tmp_path / "t.pdf"), [1], tmp_path, _empty_read, str)
    finally:
        INGEST_PROGRESS.reset(token)

    assert reported == [
        ("images", 0, 2),
        ("images", 1, 2),
        ("images", 2, 2),
        ("pages", 0, 1),
        ("pages", 1, 1),
    ]


def test_reading_without_a_progress_sink_reads_the_same(tmp_path: Path) -> None:
    """İlerleme dinleyicisi okumayı etkilemez; kurulmadığında da aynı öğeler çıkar."""

    def read_page(image: Path) -> dict[str, Any]:
        width, height = Image.open(image).size
        return {
            "width": width,
            "height": height,
            "parsing_res_list": [_block(0, "text", "Kod ZP-4471")],
        }

    scan = _scan(tmp_path / "t.pdf")
    quiet = read_scanned_pages(scan, [1], tmp_path, read_page, lambda _: "Kod ZP-4471")
    token = INGEST_PROGRESS.set(lambda *_: None)
    try:
        heard = read_scanned_pages(scan, [1], tmp_path, read_page, lambda _: "Kod ZP-4471")
    finally:
        INGEST_PROGRESS.reset(token)
    assert heard == quiet


# --- Bulut okuması (karar 0035) ---

QWEN = "qwen/qwen3-vl-30b-a3b-instruct"
GEMMA = "google/gemma-4-26b-a4b-it"


class _OpenRouter:
    """Sahte OpenRouter: ZDR dizini ve sohbet tamamlama; istekleri sayar."""

    def __init__(self, reply: str | list[str] = "", fail: bool = False) -> None:
        """reply: her isteğe aynı cevap ya da sırayla verilecek cevaplar."""
        self.replies = reply if isinstance(reply, list) else None
        self.reply, self.fail = reply, fail
        self.bodies: list[dict[str, Any]] = []
        self.requests = 0

    def handle(self, request: httpx.Request) -> httpx.Response:
        self.requests += 1
        if self.fail:
            raise httpx.ConnectError("ulaşılamadı", request=request)
        if request.url.path.endswith("/endpoints/zdr"):
            entries = [
                {"model_id": model, "tag": "zdr-saglayici", "safety_retention": False}
                for model in (QWEN, GEMMA)
            ]
            return httpx.Response(200, json={"data": entries})
        self.bodies.append(json.loads(request.content))
        content = self.replies.pop(0) if self.replies is not None else self.reply
        return httpx.Response(200, json={"choices": [{"message": {"content": content}}]})

    def config(self, cache: Path) -> page_reader.CloudConfig:
        return page_reader.CloudConfig(
            base_url="https://openrouter.test/api/v1",
            api_key="test",
            cache=cache,
            reader_model=QWEN,
            figure_check_model=GEMMA,
            transport=httpx.MockTransport(self.handle),
        )


@pytest.fixture(autouse=True)
def _no_request_gap(monkeypatch: pytest.MonkeyPatch) -> list[float]:
    """Bulut istekleri arası aralık testlerde beklenmez; istenen bekleme kaydedilir."""
    gaps: list[float] = []
    monkeypatch.setattr(page_reader, "_pause", gaps.append)
    return gaps


def _qwen_check(server: _OpenRouter, cache: Path) -> page_reader.SecondReader:
    """Uygulamadaki gibi: okuyucu modeli aralıklı ve uzun denemeli (`tools._cloud_readers`)."""
    config = server.config(cache)
    return page_reader.cloud_reader(
        config,
        config.reader_model,
        page_reader.CHECK_PROMPT,
        page_reader.CHECK_MAX_TOKENS,
        paced=True,
    )


def _gemma_check(server: _OpenRouter, cache: Path) -> page_reader.SecondReader:
    config = server.config(cache)
    return page_reader.cloud_reader(
        config, config.figure_check_model, page_reader.CHECK_PROMPT, 100
    )


def _paddle(content: str, label: str = "text") -> Any:
    def read_page(image: Path) -> dict[str, Any]:
        width, height = Image.open(image).size
        block = {**_block(0, label, content), "block_bbox": [100, 100, 500, 300]}
        return {"width": width, "height": height, "parsing_res_list": [block]}

    return read_page


def _unavailable(_: Image.Image) -> str:
    raise page_reader.CloudUnavailable("ulaşılamadı")


def _cloud(
    check: page_reader.SecondReader,
    figure_read: page_reader.SecondReader = _unavailable,
    figure_check: page_reader.SecondReader = _unavailable,
) -> page_reader.CloudReaders:
    return page_reader.CloudReaders(check, figure_read, figure_check)


def _read(
    tmp_path: Path,
    read_page: Any,
    second: page_reader.SecondReader,
    cloud: page_reader.CloudReaders | None,
) -> list[Any]:
    """600x800 piksellik tek sayfalık tarama, (100, 100)–(300, 160) arası dolu."""
    scan = _scan(tmp_path / "t.pdf")
    return read_scanned_pages(scan, [1], tmp_path, read_page, second, cloud=cloud)


def test_qwen_check_hides_a_value_paddle_read_differently(tmp_path: Path) -> None:
    """İkinci okuma Qwen3-VL: buluta yalnız bloğun kırpıntısı gider, yalnız ZDR sağlayıcıyla."""
    server = _OpenRouter(reply="Basınç 135 bar, kod ZP-4471")
    tesseract_calls: list[Image.Image] = []

    def tesseract(image: Image.Image) -> str:
        tesseract_calls.append(image)
        return "Basınç 185 bar, kod ZP-4471"

    cloud = _cloud(_qwen_check(server, tmp_path / "onbellek"))
    [element] = _read(tmp_path, _paddle("Basınç 185 bar, kod ZP-4471"), tesseract, cloud)

    assert element.ocr_uncertain == ("185",)
    assert tesseract_calls == []
    [body] = server.bodies
    assert body["model"] == QWEN
    assert body["provider"]["zdr"] is True
    assert body["provider"]["only"] == ["zdr-saglayici"]
    image_part = body["messages"][0]["content"][1]["image_url"]["url"]
    sent = Image.open(io.BytesIO(base64.b64decode(image_part.split(",", 1)[1])))
    assert sent.size == (408, 208)  # blok + 4 piksel kenar, bütün sayfa (600x800) değil


def test_unreachable_qwen_falls_back_to_tesseract_and_reading_completes(tmp_path: Path) -> None:
    server = _OpenRouter(fail=True)
    cloud = _cloud(_qwen_check(server, tmp_path / "onbellek"))

    [element] = _read(tmp_path, _paddle("Basınç 185 bar"), lambda _: "Basınç 135 bar", cloud)

    assert element.text == "Basınç 185 bar"
    assert element.ocr_uncertain == ("185",)  # Tesseract'ın okumasıyla denetlendi


def _two_blocks(image: Path) -> dict[str, Any]:
    width, height = Image.open(image).size
    blocks = [
        {**_block(0, "text", "Basınç 185 bar"), "block_bbox": [100, 100, 500, 200]},
        {**_block(1, "text", "Tork 12 Nm"), "block_bbox": [100, 200, 500, 300]},
    ]
    return {"width": width, "height": height, "parsing_res_list": blocks}


def test_after_the_first_cloud_failure_the_document_asks_the_cloud_no_more(
    tmp_path: Path,
) -> None:
    """Devre kesici: ilk hatadan (ZDR dizini bile alınamadı) sonra ikinci blokta istek gitmez;
    iki blok da Tesseract'la denetlenir, belge raporu için tek satır kalır."""
    server = _OpenRouter(fail=True)
    tesseract = lambda _: "Basınç 135 bar Tork 12 Nm"  # noqa: E731
    cloud = _cloud(_qwen_check(server, tmp_path / "onbellek"))
    outage = CloudOutage()
    token = CLOUD_OUTAGE.set(outage)
    try:
        elements = _read(tmp_path, _two_blocks, tesseract, cloud)
    finally:
        CLOUD_OUTAGE.reset(token)

    assert server.requests == 1
    assert [e.ocr_uncertain for e in elements] == [("185",), ()]
    assert outage.fallback_blocks == 2
    warning = outage.warning()
    assert warning is not None and warning.startswith("2 blok Tesseract'la denetlendi; bulut")


def _whole(content: str, label: str = "text") -> Any:
    """Okuyucunun bütün görüntüyü tek blok saydığı sonuç."""

    def read_page(image: Path) -> dict[str, Any]:
        width, height = Image.open(image).size
        block = {**_block(0, label, content), "block_bbox": [0, 0, width, height]}
        return {"width": width, "height": height, "parsing_res_list": [block]}

    return read_page


def test_a_block_covering_the_page_is_read_by_the_cloud_like_any_block(tmp_path: Path) -> None:
    """Şirket onayı (2026-11-27): sayfayı kaplayan blok da buluta gider. Metin bloğunu Qwen
    denetler (Tesseract değil); şekil bloğunu Qwen okur, Gemma denetler."""
    sizes: list[tuple[int, int]] = []

    def qwen(crop: Image.Image) -> str:
        sizes.append(crop.size)
        return "Basınç 185 bar"

    cloud = _cloud(
        qwen, figure_read=lambda _: _json("Tork 12 Nm"), figure_check=lambda _: _json("Tork 12 Nm")
    )
    tesseract = lambda _: "Basınç 135 bar"  # noqa: E731

    [element] = _read(tmp_path, _whole("Basınç 185 bar"), tesseract, cloud)
    [figure] = _read(tmp_path, _whole("", label="image"), tesseract, cloud)

    assert element.ocr_uncertain == ()
    assert sizes == [(600, 800)]
    assert (figure.text, figure.ocr_uncertain) == ("Tork 12 Nm", ())


def test_same_crop_is_paid_once_even_by_a_new_reader(tmp_path: Path) -> None:
    server = _OpenRouter(reply="Basınç 185 bar")
    crop = Image.new("RGB", (40, 20), "white")
    ImageDraw.Draw(crop).rectangle((5, 5, 30, 15), fill="black")

    first = _qwen_check(server, tmp_path)(crop)
    again = _qwen_check(server, tmp_path)(crop.copy())  # yeniden işleme: yeni okuyucu

    assert first == again == "Basınç 185 bar"
    assert len(server.bodies) == 1


class _Failing(_OpenRouter):
    """İlk sohbet isteğine verilen HTTP durumunu döner, sonrakilere cevap verir."""

    def __init__(self, status: int) -> None:
        super().__init__(reply="Basınç 135 bar Tork 12 Nm")
        self.status: int | None = status

    def handle(self, request: httpx.Request) -> httpx.Response:
        if request.url.path.endswith("/chat/completions") and self.status is not None:
            status, self.status = self.status, None
            self.requests += 1
            return httpx.Response(status, json={"error": "hata"})
        return super().handle(request)


@pytest.mark.parametrize(
    ("status", "opens"), [(413, False), (400, False), (500, True), (401, True)]
)
def test_only_errors_beyond_the_block_open_the_circuit(
    tmp_path: Path, status: int, opens: bool
) -> None:
    """Bloğa özgü 4xx (çok büyük ya da bozuk görüntü) yalnız o bloğu Tesseract'a düşürür; 5xx ve
    kimlik hatası belgenin devresini açar."""
    server = _Failing(status)
    tesseract = lambda _: ""  # noqa: E731
    cloud = _cloud(_qwen_check(server, tmp_path / "onbellek"))
    outage = CloudOutage()
    token = CLOUD_OUTAGE.set(outage)
    try:
        elements = _read(tmp_path, _two_blocks, tesseract, cloud)
    finally:
        CLOUD_OUTAGE.reset(token)

    assert (QWEN in outage.reasons) is opens
    assert (outage.rejected_blocks, outage.rejected_status) == ((0, None) if opens else (1, status))
    rejection = outage.rejection_warning()
    if opens:
        assert rejection is None
    else:
        assert rejection is not None and f"HTTP {status}" in rejection
        assert CLOUD_OUTAGE_MARK not in rejection
    assert len(server.bodies) == (0 if opens else 1)  # ikinci blok buluta gitti mi
    assert elements[0].ocr_uncertain == ("185",)  # ilk blok Tesseract'la (boş okuma) denetlendi
    assert elements[1].ocr_uncertain == (("12",) if opens else ())


class _Limited(_OpenRouter):
    """İlk `limited` sohbet isteğine 429 döner (Retry-After başlığı isteğe bağlı)."""

    def __init__(self, limited: int, retry_after: str | None) -> None:
        super().__init__(reply="Basınç 185 bar")
        self.limited, self.retry_after = limited, retry_after

    def handle(self, request: httpx.Request) -> httpx.Response:
        if request.url.path.endswith("/chat/completions") and self.limited:
            self.limited -= 1
            self.requests += 1
            headers = {"Retry-After": self.retry_after} if self.retry_after else {}
            return httpx.Response(429, headers=headers, json={"error": "rate limited"})
        return super().handle(request)


def _limited_read(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, limited: int, retry_after: str | None
) -> tuple[_Limited, list[float], CloudOutage, str | None]:
    waits: list[float] = []

    async def sleep(seconds: float) -> None:
        waits.append(seconds)

    monkeypatch.setattr(page_reader, "_sleep", sleep)
    server = _Limited(limited, retry_after)
    crop = Image.new("RGB", (40, 20), "white")
    outage = CloudOutage()
    token = CLOUD_OUTAGE.set(outage)
    try:
        text: str | None = _qwen_check(server, tmp_path)(crop)
    except page_reader.CloudUnavailable:
        text = None
    finally:
        CLOUD_OUTAGE.reset(token)
    return server, waits, outage, text


def test_rate_limit_waits_as_told_and_does_not_open_the_circuit(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    server, waits, outage, text = _limited_read(tmp_path, monkeypatch, 2, "7")

    assert text == "Basınç 185 bar"
    assert waits == [7.0, 7.0]
    assert outage.reasons == {}
    assert len(server.bodies) == 1


def test_rate_limit_without_header_backs_off_within_a_limit(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _, waits, outage, text = _limited_read(tmp_path, monkeypatch, 3, None)
    _, capped, _, _ = _limited_read(tmp_path / "b", monkeypatch, 1, "3600")

    assert (text, waits, outage.reasons) == ("Basınç 185 bar", [2.0, 4.0, 8.0], {})
    assert capped == [60.0]


def test_rate_limit_opens_the_circuit_only_when_retries_run_out(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    server, waits, outage, text = _limited_read(tmp_path, monkeypatch, 10, "1")

    assert text is None
    assert waits == [1.0] * 6
    assert server.requests == 1 + 7  # ZDR dizini + yedi okuma denemesi
    assert QWEN in outage.reasons


def test_reading_goes_on_through_a_run_of_rate_limits(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """2026-12-01 Lacoste: art arda 429'lar 3 denemeyi tüketti, devre açıldı."""
    _, waits, outage, text = _limited_read(tmp_path, monkeypatch, 6, None)

    assert (text, outage.reasons) == ("Basınç 185 bar", {})
    assert waits == [2.0, 4.0, 8.0, 16.0, 32.0, 60.0]


def test_gemma_does_not_wait_for_the_qwen_lock_or_retry_longer(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, _no_request_gap: list[float]
) -> None:
    waits: list[float] = []

    async def sleep(seconds: float) -> None:
        waits.append(seconds)

    monkeypatch.setattr(page_reader, "_sleep", sleep)
    crop = Image.new("RGB", (40, 20), "white")
    done: list[str] = []
    with page_reader._REQUEST_LOCK:  # Qwen isteği sürüyor
        worker = threading.Thread(
            target=lambda: done.append(_gemma_check(_OpenRouter(reply="ok"), tmp_path)(crop))
        )
        worker.start()
        worker.join(timeout=5)
    assert done == ["ok"]
    assert _no_request_gap == []  # Gemma aralık beklemez

    with pytest.raises(page_reader.CloudUnavailable):
        _gemma_check(_Limited(10, "1"), tmp_path / "b")(crop)
    assert waits == [1.0, 1.0, 1.0]  # Gemma'da eski 3 deneme


def test_second_reader_request_waits_out_the_gap(
    monkeypatch: pytest.MonkeyPatch, _no_request_gap: list[float]
) -> None:
    monkeypatch.setattr(page_reader, "_last_request", [0.0])
    monkeypatch.setattr(time, "monotonic", lambda: 100.0)  # _paced time.monotonic okur

    page_reader._paced(lambda: None)
    page_reader._paced(lambda: None)

    assert _no_request_gap == [0.0, 2.0]


def test_cloud_requests_go_one_at_a_time_and_spaced(
    tmp_path: Path, _no_request_gap: list[float]
) -> None:
    in_flight, most = [0], [0]

    class Counting(_OpenRouter):
        def handle(self, request: httpx.Request) -> httpx.Response:
            in_flight[0] += 1
            most[0] = max(most[0], in_flight[0])
            time.sleep(0.01)
            in_flight[0] -= 1
            return super().handle(request)

    read = _qwen_check(Counting(reply="Basınç 185 bar"), tmp_path)
    crops = [Image.new("RGB", (40, 20), (shade, shade, shade)) for shade in range(8)]
    with ThreadPoolExecutor(max_workers=4) as pool:
        texts = list(pool.map(read, crops))

    assert texts == ["Basınç 185 bar"] * 8
    assert most[0] == 1
    assert len(_no_request_gap) == 8
    assert max(_no_request_gap) <= page_reader._MIN_REQUEST_GAP


def test_cache_key_separates_models_and_prompts(tmp_path: Path) -> None:
    """Önbellek anahtarı model + istem + görüntü: aynı kırpıntıyı başka model ya da başka istem
    önbellekten okumaz."""
    server = _OpenRouter(reply="Basınç 185 bar")
    config = server.config(tmp_path)
    crop = Image.new("RGB", (40, 20), "white")
    ImageDraw.Draw(crop).rectangle((5, 5, 30, 15), fill="black")

    def reader(model: str, prompt: str) -> page_reader.SecondReader:
        return page_reader.cloud_reader(config, model, prompt, 100)

    reader(QWEN, page_reader.CHECK_PROMPT)(crop)
    reader(GEMMA, page_reader.CHECK_PROMPT)(crop)
    assert [body["model"] for body in server.bodies] == [QWEN, GEMMA]
    assert len(list(tmp_path.glob("*.json"))) == 2

    reader(QWEN, page_reader.FIGURE_PROMPT)(crop)
    reader(QWEN, page_reader.CHECK_PROMPT)(crop)  # önbellekte
    assert len(server.bodies) == 3
    assert len(list(tmp_path.glob("*.json"))) == 3


def test_empty_answer_is_not_cached_and_a_broken_cache_file_is_asked_again(
    tmp_path: Path,
) -> None:
    server = _OpenRouter(reply=["", "Basınç 185 bar", "Basınç 185 bar"])
    crop = Image.new("RGB", (40, 20), "white")
    ImageDraw.Draw(crop).rectangle((5, 5, 30, 15), fill="black")

    assert _qwen_check(server, tmp_path)(crop) == ""
    assert not list(tmp_path.glob("*.json"))
    assert _qwen_check(server, tmp_path)(crop) == "Basınç 185 bar"
    [cached] = tmp_path.glob("*.json")
    cached.write_text('{"content": "Bas', encoding="utf-8")  # yarım yazılmış dosya

    assert _qwen_check(server, tmp_path)(crop) == "Basınç 185 bar"
    assert len(server.bodies) == 3
    assert _qwen_check(server, tmp_path)(crop) == "Basınç 185 bar"  # yeniden yazıldı
    assert len(server.bodies) == 3


def _json(*lines: str) -> str:
    return json.dumps({"lines": list(lines), "tables": []})


def _read_figure(
    tmp_path: Path, qwen: page_reader.SecondReader, gemma: page_reader.SecondReader
) -> list[Any]:
    cloud = _cloud(_unavailable, figure_read=qwen, figure_check=gemma)
    return _read(tmp_path, _paddle("", label="image"), str, cloud)


def test_figure_block_values_are_shown_only_when_qwen_and_gemma_agree(tmp_path: Path) -> None:
    agree = _read_figure(tmp_path, lambda _: _json("Tork 12 Nm"), lambda _: _json("Tork 12 Nm"))
    differ = _read_figure(tmp_path, lambda _: _json("Tork 12 Nm"), lambda _: _json("Tork 13 Nm"))
    unchecked = _read_figure(tmp_path, lambda _: _json("Tork 12 Nm"), _unavailable)

    assert [(e.text, e.ocr_uncertain, e.from_ocr) for e in agree] == [("Tork 12 Nm", (), True)]
    assert [e.ocr_uncertain for e in differ] == [("12",)]
    assert [e.ocr_uncertain for e in unchecked] == [("12",)]
    box = agree[0].location.boxes[0]
    assert (box.left, box.top, box.right, box.bottom) == (100, 100, 500, 300)


def test_figure_block_is_skipped_when_qwen_fails_or_no_cloud(tmp_path: Path) -> None:
    assert _read_figure(tmp_path, _unavailable, lambda _: _json("Tork 12 Nm")) == []
    no_cloud = read_scanned_pages(
        _scan(tmp_path / "t.pdf"), [1], tmp_path, _paddle("", label="image"), str
    )
    assert no_cloud == []


def _figure_with_tools(server: _OpenRouter, tmp_path: Path) -> list[Any]:
    from visual_agent.ingest.tools import _cloud_readers

    cloud = _cloud_readers(server.config(tmp_path / "onbellek"))
    return _read(tmp_path, _paddle("", label="image"), str, cloud)


def test_broken_figure_json_is_asked_once_more_and_not_cached(tmp_path: Path) -> None:
    truncated = '{"lines": ["Tork 12 Nm", "Bas'
    server = _OpenRouter(reply=[truncated, _json("Tork 12 Nm"), _json("Tork 12 Nm")])

    elements = _figure_with_tools(server, tmp_path)

    assert [(e.text, e.ocr_uncertain) for e in elements] == [("Tork 12 Nm", ())]
    assert [body["model"] for body in server.bodies] == [QWEN, QWEN, GEMMA]
    assert _figure_with_tools(server, tmp_path) == elements  # iyi cevaplar önbellekte
    assert len(server.bodies) == 3


def test_figure_is_skipped_when_both_readings_are_broken(tmp_path: Path) -> None:
    server = _OpenRouter(reply=["okunamadı", '{"lines": ['])

    assert _figure_with_tools(server, tmp_path) == []
    assert [body["model"] for body in server.bodies] == [QWEN, QWEN]
    assert not list((tmp_path / "onbellek").glob("*.json"))


def test_figure_table_is_read_as_a_table() -> None:
    content = json.dumps({"lines": ["Ölçü"], "tables": [{"rows": [["A", "B"], ["1 <2", ""]]}]})

    assert page_reader.figure_parts(content) == [
        ("text", "Ölçü"),
        ("table", "<table><tr><td>A</td><td>B</td></tr><tr><td>1 &lt;2</td><td></td></tr></table>"),
    ]
    assert page_reader.figure_parts("okunamadı") is None


def _no_blocks(image: Path) -> dict[str, Any]:
    width, height = Image.open(image).size
    return {"width": width, "height": height, "parsing_res_list": []}


def _counting_cloud(calls: list[str]) -> page_reader.CloudReaders:
    def figure(crop: Image.Image) -> str:
        calls.append(f"{crop.width}x{crop.height}")
        return _json("Tork 12 Nm")

    return _cloud(lambda _: "", figure_read=figure, figure_check=lambda _: _json("Tork 12 Nm"))


def test_page_without_layout_blocks_is_read_as_one_figure(tmp_path: Path) -> None:
    """Metin katmanı olmayan sayfada düzen modeli blok bulamazsa sayfa tek şekil bloğudur."""
    calls: list[str] = []

    [element] = _read(tmp_path, _no_blocks, str, _counting_cloud(calls))

    assert calls == ["600x800"]
    assert (element.text, element.ocr_uncertain, element.from_ocr) == ("Tork 12 Nm", (), True)
    box = element.location.boxes[0]
    assert (box.left, box.top, box.right, box.bottom) == (0, 0, 600, 800)


def test_whole_page_figure_only_when_the_layout_found_nothing(tmp_path: Path) -> None:
    calls: list[str] = []

    elements = _read(tmp_path, _paddle("Basınç 185 bar"), str, _counting_cloud(calls))
    no_cloud = _read(tmp_path, _no_blocks, str, None)

    assert [e.text for e in elements] == ["Basınç 185 bar"]
    assert calls == []
    assert no_cloud == []


def test_embedded_image_on_a_text_page_is_not_read_as_a_whole_page(tmp_path: Path) -> None:
    calls: list[str] = []
    scan = _scan(tmp_path / "t.pdf")

    elements = read_embedded_images(
        scan, [_region(50, 80, 350, 180)], tmp_path, _no_blocks, str, _counting_cloud(calls)
    )

    assert (elements, calls) == ([], [])


class _ZdrLimited(_OpenRouter):
    """ZDR dizini isteğine bir kez 429 döner."""

    def __init__(self) -> None:
        super().__init__(reply="Basınç 185 bar")
        self.limited = True

    def handle(self, request: httpx.Request) -> httpx.Response:
        if request.url.path.endswith("/endpoints/zdr") and self.limited:
            self.limited = False
            self.requests += 1
            return httpx.Response(429, headers={"Retry-After": "5"}, json={"error": "limit"})
        return super().handle(request)


def test_zdr_index_rate_limit_is_waited_out_like_a_reading(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    waits: list[float] = []

    async def sleep(seconds: float) -> None:
        waits.append(seconds)

    monkeypatch.setattr(page_reader, "_sleep", sleep)
    server = _ZdrLimited()
    outage = CloudOutage()
    token = CLOUD_OUTAGE.set(outage)
    try:
        text = _qwen_check(server, tmp_path)(Image.new("RGB", (40, 20), "white"))
    finally:
        CLOUD_OUTAGE.reset(token)

    assert (text, waits, outage.reasons) == ("Basınç 185 bar", [5.0], {})
    assert server.requests == 3  # ZDR 429, ZDR, okuma


def test_outage_counts_skipped_and_unchecked_figure_blocks(tmp_path: Path) -> None:
    def count(qwen: page_reader.SecondReader, gemma: page_reader.SecondReader) -> CloudOutage:
        outage = CloudOutage(reasons={"model": "hata"})
        token = CLOUD_OUTAGE.set(outage)
        try:
            _read_figure(tmp_path, qwen, gemma)
        finally:
            CLOUD_OUTAGE.reset(token)
        return outage

    skipped = count(_unavailable, lambda _: _json("Tork 12 Nm"))
    unchecked = count(lambda _: _json("Tork 12 Nm"), _unavailable)

    assert (skipped.skipped_figures, skipped.unchecked_figures) == (1, 0)
    assert (unchecked.skipped_figures, unchecked.unchecked_figures) == (0, 1)
    assert (
        unchecked.warning() == "1 şekil bloğunun değerleri gizlendi; bulut alınamadı (model: hata)."
    )


@pytest.mark.parametrize("header", ["nan", "inf", "-inf"])
def test_retry_after_that_is_not_a_finite_number_is_ignored(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, header: str
) -> None:
    _, waits, outage, text = _limited_read(tmp_path, monkeypatch, 1, header)

    assert (text, waits, outage.reasons) == ("Basınç 185 bar", [2.0], {})


def test_rejection_warning_keeps_the_first_status() -> None:
    outage = CloudOutage()
    outage.reject(413)
    outage.reject(400)

    assert outage.rejection_warning() == (
        "2 blok bulutça reddedildi (HTTP 413); Tesseract'la denetlendi ya da şekil bloğu okunmadı."
    )
    assert outage.warning() is None  # devre açılmadı


_TRUE_TABLE = "POM | S | M\nLG040 Waist | 12 | 13\nLG050 Hip | 14 | 15\nLG060 Inseam | 16 | 17"


def _paddle_table(rows: list[list[str]]) -> Any:
    def read_page(image: Path) -> dict[str, Any]:
        width, height = Image.open(image).size
        block = {**_block(0, "table", _html(rows)), "block_bbox": [100, 100, 500, 300]}
        return {"width": width, "height": height, "parsing_res_list": [block]}

    return read_page


def _uncertain_by_row(elements: list[Any]) -> dict[str, tuple[str, ...]]:
    return {e.text.split(" | ")[0]: e.ocr_uncertain for e in elements}


def test_a_value_column_shifted_by_one_row_is_hidden(tmp_path: Path) -> None:
    """Okuyucu değer sütununu bir satır kaydırdı; sayılar blokta aynı sayıda geçtiği için
    blok düzeyindeki sayım kaymayı görmez. Satır düzeyinde uyuşma: değer yalnız iki okumada
    aynı satır etiketiyle eşleşiyorsa gösterilir."""
    shifted = [
        ["POM", "S", "M"],
        ["LG040 Waist", "14", "15"],
        ["LG050 Hip", "16", "17"],
        ["LG060 Inseam", "12", "13"],
    ]
    cloud = _cloud(lambda _: _TRUE_TABLE)

    rows = _uncertain_by_row(_read(tmp_path, _paddle_table(shifted), str, cloud))

    # Sayısal hücreler hücre karşılaştırmasına girmez; kayan değerler sayımla gizlenir.
    assert rows["POM: LG040 Waist"] == ("14", "15")
    assert rows["POM: LG050 Hip"] == ("16", "17")
    assert rows["POM: LG060 Inseam"] == ("12", "13")


_TRUE_ROWS = [
    ["POM", "S", "M"],
    ["LG040 Waist", "12", "13"],
    ["LG050 Hip", "14", "15"],
    ["LG060 Inseam", "16", "17"],
]


def test_rows_that_agree_are_shown_even_in_another_order(tmp_path: Path) -> None:
    reordered = "LG060 Inseam | 16 | 17\nPOM | S | M\nLG050 hip: | 14 | 15\nLG040 Waist | 12 | 13"

    same = _read(tmp_path, _paddle_table(_TRUE_ROWS), str, _cloud(lambda _: _TRUE_TABLE))
    moved = _read(tmp_path, _paddle_table(_TRUE_ROWS), str, _cloud(lambda _: reordered))

    assert [e.ocr_uncertain for e in same] == [(), (), ()]
    assert [e.ocr_uncertain for e in moved] == [(), (), ()]


def test_a_row_missing_from_the_second_reading_is_hidden_alone(tmp_path: Path) -> None:
    partial = "POM | S | M\nLG040 Waist | 12 | 13\nLG050 Hip | 14 | 15"

    rows = _uncertain_by_row(
        _read(tmp_path, _paddle_table(_TRUE_ROWS), str, _cloud(lambda _: partial))
    )

    assert rows == {
        "POM: LG040 Waist": (),
        "POM: LG050 Hip": (),
        "POM: LG060 Inseam": ("16", "17", "Inseam", "LG060"),
    }


def test_tesseract_fallback_keeps_the_block_count(tmp_path: Path) -> None:
    """Tesseract'ın seyrek okuması satır vermez: bulut alınamayan blok bugünkü gibi blok
    düzeyinde sayılır (satır kayması bu yolda yakalanmaz; bilinen sınır)."""
    shifted = [_TRUE_ROWS[0], ["LG040 Waist", "14", "15"], ["LG050 Hip", "16", "17"]]
    tesseract = lambda _: "POM S M | LG040 Waist 14 15 | LG050 Hip 16 17"  # noqa: E731

    elements = _read(tmp_path, _paddle_table(shifted), tesseract, _cloud(_unavailable))

    assert [e.ocr_uncertain for e in elements] == [(), ()]


def _figure_table(*rows: list[str]) -> str:
    return json.dumps({"lines": [], "tables": [{"rows": [list(r) for r in rows]}]})


def test_figure_table_rows_must_agree_row_by_row(tmp_path: Path) -> None:
    """Şekil tablosu (Bold s.21): Qwen ikinci sütunu bir satır kaydırdı, Gemma doğru okudu."""
    header = ["RISK", "MITIGATION"]
    qwen = _figure_table(
        header,
        ["Reinforcement 18 mm", "Thread: tension"],
        ["Over seam 3 stripes", "Reinforcement: 18 mm interlining"],
        ["Color Block", "Over seam 3 stripes: SPI"],
    )
    gemma = _figure_table(
        header,
        ["Over seam 3 stripes", "Over seam 3 stripes: SPI"],
        ["Color Block", "Color Block: testing"],
        ["Reinforcement 18 mm", "Reinforcement: 18 mm interlining"],
    )

    shifted = _read_figure(tmp_path, lambda _: qwen, lambda _: gemma)
    agreed = _read_figure(tmp_path, lambda _: gemma, lambda _: gemma)

    assert {e.text.split(" | ")[0]: e.ocr_uncertain for e in shifted} == {
        "RISK: Reinforcement 18 mm": ("18", "Reinforcement", "Thread", "mm", "tension"),
        "RISK: Over seam 3 stripes": (
            *("18", "3", "Over", "Reinforcement", "interlining", "mm", "seam", "stripes"),
        ),
        "RISK: Color Block": ("3", "Block", "Color", "Over", "SPI", "seam", "stripes"),
    }
    assert [e.ocr_uncertain for e in agreed] == [(), (), ()]


def test_a_row_whose_label_has_no_match_is_hidden_even_if_the_numbers_appear(
    tmp_path: Path,
) -> None:
    """Sayılar ikinci okumada başka etiketli satırda geçiyor: blokta sayım tutar, satır eşi yok."""
    other = "POM | S | M\nLG040 Waist | 12 | 13\nLG050 Hip | 14 | 15\nFront Rise | 16 | 17"
    elements = _read(tmp_path, _paddle_table(_TRUE_ROWS), str, _cloud(lambda _: other + " LG060"))

    assert _uncertain_by_row(elements)["POM: LG060 Inseam"] == ("16", "17", "Inseam", "LG060")


def test_row_marks_stay_on_their_row_and_header_marks_cover_the_table(tmp_path: Path) -> None:
    """Satırın işareti yalnız o satırdadır: aynı sayı doğru okunan başka satırda gösterilir.
    Başlık satırının işareti her satıra girer (başlık her satırın metninde geçer)."""
    paddle = [
        ["POM", "28", "30"],
        ["LG1 Waist", "12", "14"],
        ["LG2 Hip", "13", "13"],
        ["LG3 Inseam", "13", "16"],
    ]
    other = "\n".join(
        [
            "Point of measure | 28 | 30",
            "LG1 Waist | 12 | 13",
            "LG2 Hip | 13 | 14",
            "LG3 Inseam | 13 | 16",
        ]
    )

    rows = _uncertain_by_row(_read(tmp_path, _paddle_table(paddle), str, _cloud(lambda _: other)))

    assert rows == {
        "POM: LG1 Waist": ("28", "30", "POM", "14"),
        "POM: LG2 Hip": ("28", "30", "POM", "13"),
        "POM: LG3 Inseam": ("28", "30", "POM"),
    }


def test_form_row_with_several_label_value_pairs_matches_split_rows(tmp_path: Path) -> None:
    """Form satırı birkaç "etiket | değer" çifti taşır; öbür okuma çiftleri ayrı satıra yazar."""
    form = [["Sample Status", "Fit Approved", "Main Material #", "KNT-222888"]]

    def read(other: str) -> tuple[str, ...]:
        [element] = _read(tmp_path, _paddle_table(form), str, _cloud(lambda _: other))
        return tuple(element.ocr_uncertain)

    split = "Sample Status | Fit Approved\nMain Material # | KNT-222888"
    # Rakamlı hücre etiket sayılmaz: değerle başlayan başka satır kanıt olmaz.
    wrong = "Sample Status | Fit Approved\nMain Material # | KNT-222889\nKNT-222888 | not"

    assert read(split) == ()
    assert read(wrong) == ("KNT-222888",)


def test_label_and_value_written_in_one_cell_still_match(tmp_path: Path) -> None:
    """Öbür okuma etiketle değeri aynı hücreye ya da ayraçsız satıra yazabilir: etiket ön ek
    olarak eşleşir. Çok kısa etiket ön ek olarak eşleşmez."""
    form = [["Size Range", "XS-4XL, SMT-4XLT"], ["Fit", "Regular 2"]]
    other = "Size Range XS-4XL, SMT-4XLT\nFitness 2"

    elements = _read(tmp_path, _paddle_table(form), str, _cloud(lambda _: other))

    assert [tuple(e.ocr_uncertain) for e in elements] == [(), ("2", "Fit", "Regular")]


def test_every_word_of_a_row_without_a_match_is_uncertain(tmp_path: Path) -> None:
    """Eşi bulunamayan satırın bütün hücreleri belirsizdir; sayı taşımayan satır da. Doğru
    eşleşen satırlar ve sütun adlarının satırı etkilenmez."""
    header = ["RISK", "MITIGATION"]
    qwen = _figure_table(
        header,
        ["Color Block 3S", "Conduct proper testing"],
        ["Insert Block Panel", "Choose the best fit width"],
        ["Seam Types", "Ensure the selection of stitch types"],
    )
    gemma = _figure_table(
        header,
        ["Color Block 3S", "Conduct proper testing"],
        ["Insert Block Panel", "Choose the best fit width"],
    )

    rows = _uncertain_by_row(_read_figure(tmp_path, lambda _: qwen, lambda _: gemma))

    assert rows == {
        "RISK": (),
        "Color Block 3S": (),
        "Insert Block Panel": (),
        "Seam Types": ("Ensure", "Seam", "Types", "of", "selection", "stitch", "the", "types"),
    }


def test_rows_without_numbers_do_not_take_the_match_of_a_row_with_values() -> None:
    """Sayısız satırlar eşlemeye sonra girer: aynı etiketli değer satırının eşini almaz."""
    marks = page_reader.row_mismatches(
        [["Note", "see chart"], ["Note", "12 cm"]], [["Note", "12 cm"]]
    )

    assert marks == {0: ["Note", "chart", "see"]}


def test_a_shifted_text_column_under_a_matching_label_is_hidden(tmp_path: Path) -> None:
    """Bold s.21: etiketi doğru, azaltma sütunu kaymış satırın eşi yok (iki yolda da)."""
    header = ["RISK", "MITIGATION"]
    qwen = _figure_table(header, ["Color Block 3S", "Over seam: presser foot settings"])
    gemma = _figure_table(header, ["Color Block 3S", "Conduct proper testing"])
    paddle = [header, ["Color Block 3S", "Over seam: presser foot settings"]]
    check = "RISK | MITIGATION\nColor Block 3S | Conduct proper testing"
    marked = ("3S", "Block", "Color", "Over", "foot", "presser", "seam", "settings")

    figure = _uncertain_by_row(_read_figure(tmp_path, lambda _: qwen, lambda _: gemma))
    region = _uncertain_by_row(_read(tmp_path, _paddle_table(paddle), str, _cloud(lambda _: check)))

    assert figure == {"RISK: Color Block 3S": marked}
    assert region == {"RISK: Color Block 3S": marked}


_RISKS = [
    ["RISK", "MITIGATION"],
    ["Color Block 3S", "Conduct proper testing."],
    ["Insert Block Panel", "Choose the best fit width"],
]


@pytest.mark.parametrize(
    "other",
    [
        "RISK | MITIGATION\nColor Block 3S | Conduct proper testing.\n"
        "Insert Block Panel | Choose the best fit width",
        # Yalnız harf büyüklüğü, noktalama ve boşluk farkı. Büyük harfli sözcük kod sayıldığı
        # için ("RISK") blok sayımı onun harf farkını yine görür (0035, bilinen sınır).
        "RISK | MITIGATION\ncolor block 3S: | conduct proper-testing\n"
        "Insert Block Panel | Choose the best fit  width.",
    ],
)
def test_rows_whose_cells_agree_are_not_marked_on_either_path(tmp_path: Path, other: str) -> None:
    gemma = _figure_table(*page_reader.text_rows(other))

    figure = _read_figure(tmp_path, lambda _: _figure_table(*_RISKS), lambda _: gemma)
    region = _read(tmp_path, _paddle_table(_RISKS), str, _cloud(lambda _: other))

    assert [e.ocr_uncertain for e in figure] == [(), ()]
    assert [e.ocr_uncertain for e in region] == [(), ()]


def test_a_cell_written_as_its_own_line_still_matches_its_row(tmp_path: Path) -> None:
    """Denetim okuması satır listesi yazarsa (Mac'te s.21) rakamsız hücre kendi satırında
    bulunur: doğru tablo işaretlenmez. Sınır: rakamsız hücrenin kayması bu biçimde yakalanmaz."""
    lines = json.dumps(
        {
            "lines": [
                "RISK",
                "MITIGATION",
                "Color Block 3S: color migration",
                "Color Block: Conduct proper testing",
            ],
            "tables": [],
        }
    )
    table = _figure_table(
        ["RISK", "MITIGATION"],
        ["Color Block 3S: color migration", "Color Block: Conduct proper testing"],
    )

    [row] = _read_figure(tmp_path, lambda _: table, lambda _: lines)

    assert row.ocr_uncertain == ()


def test_a_shifted_upper_case_text_table_is_hidden(tmp_path: Path) -> None:
    """Rakamsız büyük harfli sözcükler kod sayılsa da metin hücresidir: kayan büyük harfli
    azaltma sütunu da yakalanır."""
    header = ["RISK", "MITIGATION"]
    qwen = _figure_table(
        header,
        ["COLOR BLOCK 3S", "OVER SEAM PRESSER FOOT"],
        ["INSERT BLOCK PANEL", "CONDUCT PROPER TESTING"],
    )
    gemma = _figure_table(
        header,
        ["COLOR BLOCK 3S", "CONDUCT PROPER TESTING"],
        ["INSERT BLOCK PANEL", "CHOOSE THE BEST FIT WIDTH"],
    )

    rows = _uncertain_by_row(_read_figure(tmp_path, lambda _: qwen, lambda _: gemma))

    assert all(rows[key] for key in ("RISK: COLOR BLOCK 3S", "RISK: INSERT BLOCK PANEL"))
    assert "OVER" in rows["RISK: COLOR BLOCK 3S"]
    assert "CONDUCT" in rows["RISK: INSERT BLOCK PANEL"]


def test_one_misread_tolerance_does_not_hide_the_other_measures(tmp_path: Path) -> None:
    """Tek bir yanlış okunan Tol(-) ("-⅜" → "-3 1/8") yalnız kendi değerlerini gizler; satırın
    öbür ölçüleri gösterilir."""
    paddle = [
        ["POM", "Tol (-)", "Tol (+)", "S", "M"],
        ["LG040 Waist", "-3 1/8", "3/8", "12", "13"],
        ["LG050 Hip", "-1/4", "1/4", "14", "15"],
    ]
    other = "\n".join(
        [
            "POM | Tol (-) | Tol (+) | S | M",
            "LG040 Waist | -3/8 | 3/8 | 12 | 13",
            "LG050 Hip | -1/4 | 1/4 | 14 | 15",
        ]
    )

    rows = _uncertain_by_row(_read(tmp_path, _paddle_table(paddle), str, _cloud(lambda _: other)))

    assert rows["POM: LG040 Waist"] == ("-3", "1/8")
    assert rows["POM: LG050 Hip"] == ()


def test_misread_cell_does_not_hide_the_same_fraction_in_another_cell(tmp_path: Path) -> None:
    """Hücre düzeyinde işaret (arayüz testi 2026-12-03, 3. soru): satırda "13 3/4" yanlış
    okunduysa yalnız o hücre gizlenir; aynı satırdaki "14 3/4" gösterilir. Bloğun sayımı
    (satırları denetlenen tabloda) satırlara taşınmaz."""
    paddle = [
        ["POM", "Tol (-)", "XS", "MD"],
        ["AB025 Shoulder", "-3 1/8", "13 3/4", "14 3/4"],
        ["AB030 Front", "-1/4", "12", "13"],
    ]
    other = "\n".join(
        [
            "POM | Tol (-) | XS | MD",
            "AB025 Shoulder | -3/8 | 13 3/4 | 14 3/4",
            "AB030 Front | -1/4 | 12 | 13",
        ]
    )

    rows = _uncertain_by_row(_read(tmp_path, _paddle_table(paddle), str, _cloud(lambda _: other)))

    # "-3 1/8" parçaları başka hücrede geçmez, tek tek; "13 3/4" uyuşuyor; "14 3/4" gizlenmez.
    assert rows == {"POM: AB025 Shoulder": ("-3", "1/8"), "POM: AB030 Front": ()}


def test_row_bound_to_a_row_of_another_width_is_still_counted_by_tokens(tmp_path: Path) -> None:
    """Hücre sayısı tutmayan eş (öbür okuma bir hücreyi düşürdü) hizası doğrulanamaz: satır
    bugünkü gibi parça parça sayılır."""
    paddle = [["POM", "XS", "MD"], ["AB025 Shoulder", "13 3/4", "14 3/4"]]
    other = "POM | XS | MD\nAB025 Shoulder | 13 3/4"

    rows = _uncertain_by_row(_read(tmp_path, _paddle_table(paddle), str, _cloud(lambda _: other)))

    assert rows == {"POM: AB025 Shoulder": ("14", "3/4")}


@pytest.mark.parametrize(
    ("cell", "numeric"),
    [
        ("-3 1/8", True),
        ("1.5454", True),
        ("KNIT 2 (K2)", True),
        ("2.0697 in x 1.4 in", True),
        ("RISK", False),
        ("COLOR BLOCK", False),
        ("3S MATERIAL SELECTION", False),
        ("Over seam 3 stripes: T1 should ensure", False),
    ],
)
def test_numeric_cells_are_numbers_or_numbers_with_units(cell: str, numeric: bool) -> None:
    assert page_reader._numeric_cell(cell) is numeric


def test_merged_cells_keep_their_place_in_the_rows_below_and_beside() -> None:
    # 6013448 s.10: iki satırlı başlık; rowspan olmadan alt satır kısa kalıyor, sütunlar kayıyordu.
    table = (
        '<table><tr><td rowspan="2">Dim</td><td colspan="2">LG 1</td></tr>'
        "<tr><td>Target</td><td>Factory</td></tr><tr><td>BL005</td><td>29</td><td></td></tr></table>"
    )

    assert page_reader.html_rows(table) == [
        ["Dim", "LG 1", ""],
        ["", "Target", "Factory"],
        ["BL005", "29", ""],
    ]


def test_a_band_over_row_groups_does_not_become_the_header() -> None:
    # RL s.25 biçimi: ilk sütunu boş üst satır, gövdenin ilk sütununda rowspan'li grup etiketi.
    # Yer tutucularla satır uzunlukları tutar ama hiza doğrulanamaz; tablo başlıksız kalır.
    table = (
        '<table><tr><td colspan="2"></td><td>Coaching</td><td>Delegation</td></tr>'
        '<tr><td rowspan="2" colspan="2">GROUP</td><td>Coverage</td><td>0%</td></tr>'
        "<tr><td>Released</td><td>85%</td></tr></table>"
    )

    rows = page_elements(_page([_block(0, "table", table)]), 1, (500.0, 1000.0), {})

    assert not any("Coaching:" in row.text or "Delegation:" in row.text for row in rows)
    assert any(row.text.startswith("Released") for row in rows)


_TWO_ROW_HEADER = (
    '<table><tr><td rowspan="2">Dim</td><td colspan="2">LG 1 - JADECA</td></tr>'
    "<tr><td>Target</td><td>Factory</td></tr>"
    "<tr><td>BL005</td><td>29</td><td></td></tr><tr><td>BL015</td><td>31</td><td></td></tr></table>"
)


def test_a_header_spanning_two_rows_is_combined_when_the_second_reading_confirms_it() -> None:
    # B2 (b) ve (d): 6013448 s.10 biçimi; birleşik hücre iki satır kaplıyor.
    page = _page([_block(0, "table", _TWO_ROW_HEADER)])

    confirmed = page_elements(page, 1, (500.0, 1000.0), {}, tables={(0, 0): {}})
    unchecked = page_elements(page, 1, (500.0, 1000.0), {})
    marked = page_elements(page, 1, (500.0, 1000.0), {}, tables={(0, 0): {1: ["1"]}})

    assert "Dim: BL005 | LG 1 - JADECA > Target: 29" in [row.text for row in confirmed]
    for rows in (unchecked, marked):
        assert not any("Target:" in row.text for row in rows)


def test_the_text_lines_of_a_figure_stay_in_one_element() -> None:
    # B2 (e): Bold s.6; çubuğun sayıları adıyla aynı parçada kalmalı. Şekil tablosu ayrı kalır.
    figure = [
        ("text", "48mm"),
        ("text", "KIDS INFANTS"),
        ("table", "<table><tr><td>Risk</td><td>Note</td></tr></table>"),
    ]
    page = _page([_block(4, "image", "")])

    elements = page_elements(page, 1, (500.0, 1000.0), {}, figures={4: figure})

    assert [element.text for element in elements][0] == "48mm\nKIDS INFANTS"
    assert len(elements) == 2


def _pom(rows: str) -> str:
    return f"<table><tr><td>Sort</td><td>Dim</td><td>LG</td></tr>{rows}</table>"


def test_a_group_row_is_the_context_of_the_rows_below_unless_it_follows_two_variants() -> None:
    # B2 (g): 6013448 s.28 SL095, "↳ Tall", SL095 → alttaki SL095 Tall; s.11 SL095, SL095,
    # "↳ Tall" → hangi varyantın Tall olduğu belli değil, bağlam olmaz.
    tall = '<tr><td colspan="3">↳ Tall</td></tr>'
    first = "<tr><td>10</td><td>SL095</td><td>11 1/4</td></tr>"
    second = "<tr><td>11</td><td>SL095</td><td>10 3/4</td></tr>"
    after = "<tr><td>12</td><td>SL100</td><td>7 1/2</td></tr>"

    between = page_elements(
        _page([_block(0, "table", _pom(first + tall + second))]), 1, (5.0, 9.0), {}
    )
    behind = page_elements(
        _page([_block(0, "table", _pom(first + second + tall + after))]), 1, (5.0, 9.0), {}
    )

    assert [(row.text, row.context) for row in between] == [
        ("Sort: 10 | Dim: SL095 | LG: 11 1/4", ""),
        ("Sort: 11 | Dim: SL095 | LG: 10 3/4", "↳ Tall"),
    ]
    assert all(row.context == "" for row in behind)
    assert "Sort: ↳ Tall" in [row.text for row in behind]  # bugünkü gibi ayrı satır


def test_a_page_whose_blocks_cover_almost_nothing_is_also_read_as_a_whole_figure(
    tmp_path: Path,
) -> None:
    # B2 (k): Bold s.14; düzen modeli sayfanın ≈%2.sini kaplayan bloklar buldu, sayfa okunmadı.
    def small(image: Path) -> dict[str, Any]:
        width, height = Image.open(image).size
        block = {**_block(0, "text", "35"), "block_bbox": [10, 10, 60, 40]}
        return {"width": width, "height": height, "parsing_res_list": [block]}

    calls: list[str] = []
    _read(tmp_path, small, str, _counting_cloud(calls))

    assert calls  # tam sayfa şekil okuması da istendi


def test_a_taller_header_is_written_with_all_its_levels() -> None:
    # İnceleme (KRİTİK, B2): üç katlı başlık kesilince tolerans ölçü sütununun adını alıyordu.
    # Izgarayla (2026-12-03) bütün katlar yazılır: tolerans kendi adını taşır.
    three = (
        '<table><tr><td></td><td colspan="2">Band</td></tr>'
        '<tr><td rowspan="3">POM</td><td colspan="2">Size M</td></tr>'
        '<tr><td colspan="2">Reg</td></tr><tr><td>Target</td><td>Tol</td></tr>'
        "<tr><td>Waist</td><td>30</td><td>0.5</td></tr></table>"
    )

    rows = page_elements(_page([_block(0, "table", three)]), 1, (5.0, 9.0), {}, tables={(0, 0): {}})

    assert [row.text for row in rows] == [
        "POM: Waist | Band > Size M > Reg > Target: 30 | Band > Size M > Reg > Tol: 0.5"
    ]


def test_a_header_with_repeated_names_is_not_used() -> None:
    repeated = (
        '<table><tr><td rowspan="2">POM</td><td colspan="2">LG A</td></tr>'
        "<tr><td></td><td></td></tr><tr><td>Waist</td><td>30</td><td>0.5</td></tr></table>"
    )

    rows = page_elements(
        _page([_block(0, "table", repeated)]), 1, (5.0, 9.0), {}, tables={(0, 0): {}}
    )

    assert not any(": 0.5" in row.text for row in rows), rows


_AQL = (
    "<table><tr><td>Applies to:</td><td colspan='4'>All Brands</td></tr>"
    "<tr><td>Lot Size</td><td colspan='2'>Measurement AQL 2.5</td>"
    "<td colspan='2'>Workmanship AQL 2.5</td></tr>"
    "<tr><td></td><td>Acc</td><td>Rej</td><td>Acc</td><td>Rej</td></tr>"
    "<tr><td>3,201-10,000</td><td>3</td><td>4</td><td>8</td><td>9</td></tr></table>"
)


def test_values_under_a_three_level_header_carry_every_level() -> None:
    # RL s.76, 77 (B2): değer satırda "All Brands: 80 | 3 | 4" diye adsız kalıyordu.
    rows = page_elements(_page([_block(0, "table", _AQL)]), 1, (5.0, 9.0), {}, tables={(0, 0): {}})

    assert [row.text for row in rows] == [
        "Applies to: > Lot Size: 3,201-10,000 | All Brands > Measurement AQL 2.5 > Acc: 3 | "
        "All Brands > Measurement AQL 2.5 > Rej: 4 | All Brands > Workmanship AQL 2.5 > Acc: 8 | "
        "All Brands > Workmanship AQL 2.5 > Rej: 9"
    ]


@pytest.mark.parametrize(
    "tables",
    [None, {(0, 0): {1: ["2.5"]}}],
    ids=["satir-denetimi-yok", "baslik-isaretli"],
)
def test_a_numbered_grid_header_needs_the_second_reading(
    tables: page_reader.TableMarks | None,
) -> None:
    """Rakamlı başlık katı ("AQL 2.5") ikinci okumada işaretsiz onaylanmalı (d)."""
    rows = page_elements(_page([_block(0, "table", _AQL)]), 1, (5.0, 9.0), {}, tables=tables)

    assert not any("> Acc: 8" in row.text for row in rows)


def test_side_by_side_tables_are_split_at_their_own_label_column() -> None:
    # RL s.77: Luxury ve IQC tablolarının ayrı "Lot Size" sütunları tek tabloda okundu; bir satır
    # iki ayrı lot aralığının değerlerini taşıyordu (B2-RL77-01 "çelişen").
    table = (
        "<table><tr><td>Applies</td><td colspan='2'>Luxury</td><td colspan='3'>IQC</td></tr>"
        "<tr><td>Lot Size</td><td>Acc</td><td>Rej</td><td>Lot Size</td><td>Acc</td><td>Rej</td>"
        "</tr><tr><td>91-150</td><td>0</td><td>1</td><td>281-500</td><td>2</td><td>3</td></tr>"
        "</table>"
    )

    rows = page_elements(_page([_block(0, "table", table)]), 1, (5.0, 9.0), {}, tables={(0, 0): {}})

    assert [row.text for row in rows] == [
        "Applies > Lot Size: 91-150 | Luxury > Acc: 0 | Luxury > Rej: 1",
        "IQC > Lot Size: 281-500 | IQC > Acc: 2 | IQC > Rej: 3",
    ]


def test_rows_with_a_repeated_label_keep_the_block_count(tmp_path: Path) -> None:
    """Etiketi tekrar eden satır (6013448 s.11: iki "SL095", biri "↳ Tall") hangi varyanta ait
    olduğunu taşımaz: bloğun sayımı bu satırlara bugünkü gibi uygulanır (gerileme B2-F13448-23)."""
    paddle = [
        ["POM", "MD"],
        ["SL095 Forearm", "10 3/4"],
        ["SL095 Forearm", "11 1/4"],
        ["SL100 Cuff", "4 3/4"],
    ]
    other = "POM | MD\nSL095 Forearm | 10 3/4\nSL095 Forearm | 11 1/4\nSL100 Cuff | 4 3/4\n3/4"

    elements = _read(tmp_path, _paddle_table(paddle), str, _cloud(lambda _: other))

    assert [(e.text, e.ocr_uncertain) for e in elements] == [
        ("POM: SL095 Forearm | MD: 10 3/4", ("3/4",)),
        ("POM: SL095 Forearm | MD: 11 1/4", ()),
        ("POM: SL100 Cuff | MD: 4 3/4", ()),
    ]


_AQL_MOVED = "\n".join(  # ikinci okuma "Lot Size"ı alt kata yazdı (RL s.76)
    [
        "Applies to: | All Brands | | | |",
        "| | Measurement AQL 2.5 | | Workmanship AQL 2.5 Tightened | |",
        "Lot Size | Acc | Rej | Acc | Rej",
        "3,201-10,000 | 3 | 4 | 8 | 9",
    ]
)
_AQL_TIGHT = _AQL.replace("Workmanship AQL 2.5", "Workmanship AQL2.5 Tightened")


@pytest.mark.parametrize(
    ("second", "confirmed"),
    [
        (_AQL_MOVED, True),
        (_AQL_MOVED.replace("Workmanship AQL 2.5", "Workmanship AQL 2.0"), False),  # rakam
        (_AQL_MOVED.replace("Measurement", "Measured"), False),  # başka ad
        (_AQL_MOVED.replace("All Brands | | | |", "All Brands | | | | | Extra"), False),
        (
            _AQL_MOVED.replace(
                "Lot Size | Acc | Rej | Acc | Rej", "Lot Size | Rej | Acc | Rej | Acc"
            ),
            False,
        ),
        (  # üst kat adları yer değiştirmiş: her biri öbürünün aralığında
            _AQL_MOVED.replace(
                "| | Measurement AQL 2.5 | | Workmanship AQL 2.5 Tightened | |",
                "| | Workmanship AQL 2.5 Tightened | | Measurement AQL 2.5 | |",
            ),
            False,
        ),
        (
            _AQL_MOVED.replace("3,201-10,000 | 3 | 4 | 8 | 9", "Toplam | Var | Yok | Var | Yok"),
            False,
        ),
    ],
    ids=[
        "etiket-alt-katta",
        "rakam-farki",
        "baska-ad",
        "fazla-hucre",
        "alt-kat-yer-degistirmis",
        "ust-kat-araligin-disinda",
        "sayisal-satir-yok",
    ],
)
def test_grid_header_levels_are_matched_by_column_not_by_row(second: str, confirmed: bool) -> None:
    marks = page_reader.row_mismatches(
        page_reader.html_rows(_AQL_TIGHT), page_reader.text_rows(second)
    )

    rows = page_elements(
        _page([_block(0, "table", _AQL_TIGHT)]), 1, (5.0, 9.0), {}, tables={(0, 0): marks}
    )

    assert 1 in marks  # başlık satırları işaretli kalır; işaretler değişmez
    assert any("> Acc: 8" in row.text for row in rows) is confirmed


@pytest.mark.parametrize(
    ("table", "second", "disputed"),
    [
        # Rakamsız başlık ikinci okumayla karşılaştırılmadan onaylanır; beden kodları uyuşmuyor.
        (
            "<table><tr><td rowspan=2>POM</td><td colspan=3>SIZE</td></tr>"
            "<tr><td>XS</td><td>XL</td><td>XXL</td></tr>"
            "<tr><td>Waist</td><td>30</td><td>32</td><td>34</td></tr>"
            "<tr><td>Hip</td><td>40</td><td>42</td><td>44</td></tr></table>",
            "POM | SIZE | SIZE | SIZE\nPOM | S | M | L\nWaist | 30 | 32 | 34\nHip | 40 | 42 | 44",
            "XS",
        ),
        # Rakamlar arasındaki boşluk farkı hizada onay sayılmaz ("1 1/2" ile "11/2").
        (
            "<table><tr><td rowspan=2>Item</td><td rowspan=2>Qty</td>"
            "<td colspan=2>Hose diameter 1 1/2 inch</td></tr>"
            "<tr><td>Min bar</td><td>Max bar</td></tr>"
            "<tr><td>Pressure</td><td>2</td><td>10</td><td>20</td></tr>"
            "<tr><td>Flow</td><td>3</td><td>30</td><td>40</td></tr></table>",
            "Item | Qty | Hose diameter 11/2 inch | Hose diameter 11/2 inch\n"
            "Item | Qty | Min bar | Max bar\nPressure | 2 | 10 | 20\nFlow | 3 | 30 | 40",
            "1 1/2",
        ),
        # Birimin harf büyüklüğü farkı hizada onay sayılmaz ("10mA" ile "10MA", mili / mega).
        (
            "<table><tr><td rowspan=2>Item</td><td rowspan=2>Qty</td>"
            "<td colspan=2>Fuse rating 10mA type</td></tr>"
            "<tr><td>Min bar</td><td>Max bar</td></tr>"
            "<tr><td>Pressure</td><td>2</td><td>10</td><td>20</td></tr>"
            "<tr><td>Flow</td><td>3</td><td>30</td><td>40</td></tr></table>",
            "Item | Qty | Fuse rating 10MA type | Fuse rating 10MA type\n"
            "Item | Qty | Min bar | Max bar\nPressure | 2 | 10 | 20\nFlow | 3 | 30 | 40",
            "10mA",
        ),
        # Ayraç içindeki birimin harf büyüklüğü ("(MA)" ile "(mA)", mega / mili).
        (
            "<table><tr><td rowspan=2>Item</td><td rowspan=2>Qty</td>"
            "<td colspan=2>Current rating (MA) type</td></tr>"
            "<tr><td>Min bar</td><td>Max bar</td></tr>"
            "<tr><td>Pressure</td><td>2</td><td>10</td><td>20</td></tr>"
            "<tr><td>Flow</td><td>3</td><td>30</td><td>40</td></tr></table>",
            "Item | Qty | Current rating (mA) type | Current rating (mA) type\n"
            "Item | Qty | Min bar | Max bar\nPressure | 2 | 10 | 20\nFlow | 3 | 30 | 40",
            "(MA)",
        ),
    ],
)
def test_marks_of_a_header_not_aligned_with_the_second_reading_reach_the_rows(
    table: str, second: str, disputed: str
) -> None:
    """K3 incelemesi (2026-12-04, dört açık; K3 geri alındı): okumaların anlaşmadığı başlık
    metnini taşıyan her satır işaretlidir; başlığın işaretini satırlardan kaldıran bir kural
    bu durumların hepsinde işareti korumalı."""
    marks = page_reader.row_mismatches(page_reader.html_rows(table), page_reader.text_rows(second))

    rows = page_elements(
        _page([_block(0, "table", table)]), 1, (5.0, 9.0), {}, tables={(0, 0): marks}
    )

    shown = [row for row in rows if disputed in row.text]
    assert shown and all(row.ocr_uncertain for row in shown)


def test_swapped_tolerance_signs_are_not_confirmed() -> None:
    # İnceleme (KRİTİK): noktalamasız karşılaştırmada "Tol (+)" ile "Tol (-)" aynıydı; okumalar
    # hangi sütunun + tolerans olduğunda anlaşmadığı hâlde başlık onaylanıyordu (kural 1).
    table = (
        "<table><tr><td>Size</td><td colspan='4'>Spec</td></tr>"
        "<tr><td>POM</td><td colspan='2'>Waist</td><td colspan='2'>Hip Front 1/2</td></tr>"
        "<tr><td></td><td>Tol (+)</td><td>Tol (-)</td><td>Tol (+)</td><td>Tol (-)</td></tr>"
        "<tr><td>M</td><td>1/4</td><td>3/8</td><td>1/2</td><td>5/8</td></tr></table>"
    )
    second = "\n".join(
        [
            "Size | Spec | | | |",
            "| | Waist | | Hip Front 1/2 | |",
            "POM | Tol (-) | Tol (+) | Tol (-) | Tol (+)",
            "M | 1/4 | 3/8 | 1/2 | 5/8",
        ]
    )
    marks = page_reader.row_mismatches(page_reader.html_rows(table), page_reader.text_rows(second))

    rows = page_elements(
        _page([_block(0, "table", table)]), 1, (5.0, 9.0), {}, tables={(0, 0): marks}
    )

    assert not any("Tol (+): 1/4" in row.text for row in rows)


_TOL_ONE_ROW = (
    "<table><tr><td>POM</td><td>Tol (+)</td><td>Tol (-)</td><td>MD</td></tr>"
    "<tr><td>Waist</td><td>1/4</td><td>3/8</td><td>30</td></tr>"
    "<tr><td>Hip</td><td>1/2</td><td>5/8</td><td>40</td></tr></table>"
)


@pytest.mark.parametrize(
    ("second", "shown"),
    [
        ("POM | Tol (-) | Tol (+) | MD\nWaist | 1/4 | 3/8 | 30\nHip | 1/2 | 5/8 | 40", False),
        ("POM | Tol (+) | Tol (-) | MD\nWaist | 1/4 | 3/8 | 30\nHip | 1/2 | 5/8 | 40", True),
    ],
    ids=["isaretler-ters", "isaretler-ayni"],
)
def test_a_header_whose_signs_the_readings_dispute_is_not_used(second: str, shown: bool) -> None:
    # Kural 1 açığı (notlar, 2026-12-03): eski başlık onayı rakamsız hücrede işareti görmüyordu;
    # okumalar "+" toleransın hangi sütun olduğunda anlaşmasa da başlık onaylanıyordu.
    marks = page_reader.row_mismatches(
        page_reader.html_rows(_TOL_ONE_ROW), page_reader.text_rows(second)
    )

    rows = page_elements(
        _page([_block(0, "table", _TOL_ONE_ROW)]), 1, (5.0, 9.0), {}, tables={(0, 0): marks}
    )

    assert any("Tol (+): 1/4" in row.text for row in rows) is shown


def test_disputed_signs_also_block_a_grid_header() -> None:
    table = (
        "<table><tr><td>Size</td><td colspan='2'>Waist</td></tr>"
        "<tr><td>POM</td><td>Tol (+)</td><td>Tol (-)</td></tr>"
        "<tr><td>M</td><td>1/4</td><td>3/8</td></tr></table>"
    )
    second = "Size | Waist |\nPOM | Tol (-) | Tol (+)\nM | 1/4 | 3/8"
    marks = page_reader.row_mismatches(page_reader.html_rows(table), page_reader.text_rows(second))

    rows = page_elements(
        _page([_block(0, "table", table)]), 1, (5.0, 9.0), {}, tables={(0, 0): marks}
    )

    assert not any("Tol (+): 1/4" in row.text for row in rows)


_POM = (
    "<table><tr><td>POM</td><td>Tol (-)</td><td>MD</td></tr>"
    "<tr><td>AB025 Shoulder</td><td>-3 1/8</td><td>14 3/4</td></tr></table>"
)
_POM_SECOND = "POM | Tol (-) | MD\nAB025 Shoulder | -³⁄₈ | 14 3/4"  # Qwen üst/alt simgeyle


def _third(reply: str | None, calls: list[str]) -> Any:
    def read() -> str:
        calls.append("gemma")
        if reply is None:
            raise page_reader.CloudUnavailable("yok")
        return reply

    return read


@pytest.mark.parametrize(
    ("gemma", "expected"),
    [
        ("POM | Tol (-) | MD\nAB025 Shoulder | -3/8 | 14 3/4", "-3/8"),  # Qwen ile aynı
        ("POM | Tol (-) | MD\nAB025 Shoulder | - 3/8 | 14 3/4", "-3/8"),  # yalnız boşluk
        ("POM | Tol (-) | MD\nAB025 Shoulder | -³/₈ | 14 3/4", "-3/8"),  # yalnız yazım biçimi
        ("POM | Tol (-) | MD\nAB025 Shoulder | -3 1/8 | 14 3/4", None),  # okuyucuyla aynı
        ("POM | Tol (-) | MD\nAB025 Shoulder | 3/8 | 14 3/4", None),  # eksi işareti farklı
        (None, None),  # üçüncü okuma alınamadı
    ],
    ids=["ayni", "bosluk", "bicim", "okuyucuyla-ayni", "isaret-farkli", "alinamadi"],
)
def test_a_disputed_fraction_takes_the_second_reading_only_when_the_third_agrees(
    gemma: str | None, expected: str | None
) -> None:
    # Ürün sahibi kararı (2026-12-03): kesirde üçüncü okuma (Gemma), şekil bloklarındaki ilke.
    other = page_reader.text_rows(_POM_SECOND)
    marks = page_reader.row_mismatches(page_reader.html_rows(_POM), other)
    calls: list[str] = []

    fixed = page_reader._third_reading(_POM, other, marks, _third(gemma, calls))

    assert calls == ["gemma"]
    if expected is None:
        assert fixed is None
    else:
        assert fixed is not None
        shown = [page_reader.canonical(cell) for cell in page_reader.html_rows(fixed)[1]]
        assert shown == ["AB025 Shoulder", expected, "14 3/4"]  # parçaya yazılan biçim
        assert page_reader.row_mismatches(page_reader.html_rows(fixed), other) == {}


def test_a_mixed_number_is_not_joined_when_comparing_the_third_reading() -> None:
    # İnceleme: boşluk silinince "11/2" (Qwen) ile "1 1/2" (Gemma, Paddle) aynı sayılıyordu.
    table = "<table><tr><td>POM</td><td>MD</td></tr><tr><td>Waist</td><td>1 1/2</td></tr></table>"
    other = page_reader.text_rows("POM | MD\nWaist | 11/2")
    marks = page_reader.row_mismatches(page_reader.html_rows(table), other)
    calls: list[str] = []

    fixed = page_reader._third_reading(
        table, other, marks, _third("POM | MD\nWaist | 1 1/2", calls)
    )

    assert (fixed, calls) == (None, ["gemma"])


def test_rows_sharing_a_label_do_not_take_the_third_reading() -> None:
    # İnceleme: aynı etiketli satırlar ilk adaya bağlanır; Qwen ile Gemma aynı sırada okursa
    # değerler satır değiştirirdi.
    table = (
        "<table><tr><td>POM</td><td>MD</td></tr><tr><td>SL095</td><td>1/2</td></tr>"
        "<tr><td>SL095</td><td>3/8</td></tr></table>"
    )
    both = "POM | MD\nSL095 | 3/8\nSL095 | 1/2"
    other = page_reader.text_rows(both)
    marks = page_reader.row_mismatches(page_reader.html_rows(table), other)
    calls: list[str] = []

    fixed = page_reader._third_reading(table, other, marks, _third(both, calls))

    assert (fixed, calls) == (None, [])


def test_the_third_reading_reaches_the_page_and_keeps_the_disputed_cell_hidden(
    tmp_path: Path,
) -> None:
    # Bütün akış: Tol (-) üç okumanın ikisiyle açılır, Tol (+) Gemma Qwen'le uyuşmadığı için gizli.
    table = (
        "<table><tr><td>POM</td><td>Tol (-)</td><td>Tol (+)</td><td>MD</td></tr>"
        "<tr><td>AB025 Shoulder</td><td>-3 1/8</td><td>3 1/8</td><td>14 3/4</td></tr></table>"
    )
    qwen = "POM | Tol (-) | Tol (+) | MD\nAB025 Shoulder | -3/8 | 3/8 | 14 3/4"
    gemma = "POM | Tol (-) | Tol (+) | MD\nAB025 Shoulder | -3/8 | 1/8 | 14 3/4"
    cloud = page_reader.CloudReaders(lambda _: qwen, _unavailable, _unavailable, lambda _: gemma)

    elements = _read(tmp_path, _paddle(table, "table"), lambda _: "", cloud)

    [row] = [element for element in elements if "AB025" in element.text]
    assert "Tol (-): -3/8" in row.text
    assert "Tol (+): 3 1/8" in row.text
    assert "-3 1/8" not in row.text
    assert row.ocr_uncertain and "-3/8" not in row.ocr_uncertain


def test_a_disputed_whole_number_does_not_call_the_third_reading() -> None:
    table = "<table><tr><td>POM</td><td>MD</td></tr><tr><td>Waist</td><td>12</td></tr></table>"
    other = page_reader.text_rows("POM | MD\nWaist | 13")
    calls: list[str] = []

    fixed = page_reader._third_reading(
        table,
        other,
        page_reader.row_mismatches(page_reader.html_rows(table), other),
        _third("POM | MD\nWaist | 13", calls),
    )

    assert (fixed, calls) == (None, [])


def test_text_data_rows_are_not_swallowed_into_a_grid_header() -> None:
    # İnceleme: birleşik hücresiz tabloda metinli satırlar başlık katı sayılıyordu ("Color | OK"
    # satırı kayboluyor, "250 g" "OK" adını alıyordu).
    table = (
        "<table><tr><td>Item</td><td>Result</td><td>Note</td></tr>"
        "<tr><td>Color</td><td>OK</td><td>Matches</td></tr>"
        "<tr><td>Weight</td><td>250 g</td><td>Within</td></tr></table>"
    )

    rows = page_elements(_page([_block(0, "table", table)]), 1, (5.0, 9.0), {}, tables={(0, 0): {}})

    assert [row.text for row in rows] == [
        "Item: Color | Result: OK | Note: Matches",
        "Item: Weight | Result: 250 g | Note: Within",
    ]


@pytest.mark.parametrize(
    ("primary", "other", "expected"),
    [
        (["Lot", "Acc: 8"], ["Lot", "Acc: 6"], ("8",)),  # noktalamalı hücre (inceleme)
        (["Waist", '30"'], ["Waist", '32"'], ("30",)),
        (["Waist", "30 in"], ["Waist", "32 in"], ("30",)),  # birim cevapta çevrilse de yakalanır
        (["Date", "Apr 9th,2025"], ["Date", "Apr 9th,2026"], ("2025",)),
        (["AB025", "13 3/4", "14 3/4"], ["AB025", "13 1/4", "14 3/4"], ("13 3/4",)),
    ],
)
def test_cell_marks_survive_indexing(
    primary: list[str], other: list[str], expected: tuple[str, ...]
) -> None:
    marks = page_reader.row_mismatches([primary], [other])

    assert page_reader._uncertain(" | ".join(primary), marks[0]) == expected


def test_a_unit_prefix_still_differs_by_case() -> None:
    # İnceleme: "10MA" ile "10mA" (mega / mili) uyuşmuş sayılıyordu; harf büyüklüğü yalnız
    # ayraçlı kodda eşitlenir.
    assert page_reader.count_mismatches("Akım 10MA", "Akım 10mA") == ["10MA"]


def test_a_cover_form_does_not_get_a_grid_header() -> None:
    # Koruma: kapak formunda değerler ilk satırlardadır; iki kat çıkmaz.
    form = (
        "<table><tr><td>Style #</td><td>6013448</td><td>Season</td><td>FW27</td></tr>"
        "<tr><td>Status</td><td>Approved</td><td>Fit</td><td>Regular</td></tr>"
        "<tr><td>Size Range</td><td>XS-4XL</td><td>Base</td><td>LG</td></tr></table>"
    )

    rows = page_elements(_page([_block(0, "table", form)]), 1, (5.0, 9.0), {}, tables={(0, 0): {}})

    assert not any(" > " in row.text for row in rows)


def test_a_label_row_without_value_rows_below_is_not_a_context() -> None:
    # İnceleme (YÜKSEK): sondaki tam genişlik satır not sayılıp bütün satırlara geçiyordu.
    table = _pom(
        '<tr><td>10</td><td>SL095</td><td>11 1/4</td></tr><tr><td colspan="3">Tall</td></tr>'
    )

    rows = page_elements(_page([_block(0, "table", table)]), 1, (5.0, 9.0), {})

    assert all(row.context == "" for row in rows)


def test_an_upper_header_row_with_two_names_is_not_a_band() -> None:
    # İnceleme (ORTA): "POM | LG A" bant sayılınca alt kat tek başına başlık oluyordu.
    assert page_reader._bands([["", "", "Coaching and Control", ""]])
    assert not page_reader._bands([["POM", "LG A", ""]])
    assert not page_reader._bands([["Style #", "6013448", ""]])


# --- Form satırı yeniden denemesi (V2, 2026-12-09, `form-satiri-2`; 0050'nin denemesi, 0064): iki
# incelemede kural 1 açığı, geri alındı. Okuyucu yan yana iki tabloyu birleştiriyor, ikinci okuma
# onları blok blok yazıyor; hiçbir değer komşu sütunun etiketine bağlanmamalı. ---
_SIDE_BY_SIDE = [
    (
        [["Style #", "6013448", "Qty", "Price"], ["Gender", "Boys", "Pack", "12"]],
        "Style # | 6013448\nGender | Boys\nQty | Price\nPack | 12",
    ),
    (
        [
            ["Style #", "6013448", "Qty", "Weight (kg)"],
            ["Gender", "", "Pack", "12"],
            ["Season", "Spring"],
        ],
        "Style # | 6013448\nGender |\nSeason | Spring\nQty | Weight (kg)\nPack | 12",
    ),
    (
        [
            ["Style #", "6013448", "Qty", "Weight (kg)"],
            ["Gender", "", "Pack", "12"],
            ["Season", "Spring"],
        ],
        "Style # | 6013448\nQty | Weight (kg)\nGender |\nPack | 12\nSeason | Spring",
    ),
    (
        [
            ["Style #", "6013448", "Qty", "Weight (kg)"],
            ["GSM", "180 (g)", "Pack", "12"],
            ["Season", "Spring"],
        ],
        "Style # | 6013448\nGSM | 180 (g)\nSeason | Spring\nQty | Weight (kg)\nPack | 12",
    ),
    (
        [
            ["Style #", "6013448", "Qty", "Price"],
            ["Gender", "", "Pack", "12"],
            ["Season", "Spring"],
        ],
        "Style # | 6013448\nGender |\nSeason | Spring\nQty Price\nPack | 12",
    ),
    (
        [
            ["Style #", "6013448"],
            ["Gender", "", "Qty", "Price"],
            ["Fit", "", "Pack", "12"],
            ["Season", "Spring"],
        ],
        "Style # | 6013448\nGender |\nFit |\nSeason | Spring\nQty | Price\nPack | 12",
    ),
]


@pytest.mark.parametrize(("rows", "second"), _SIDE_BY_SIDE)
def test_side_by_side_tables_read_block_by_block_bind_no_value_to_a_neighbour_label(
    rows: list[list[str]], second: str
) -> None:
    table = _html([list(row) for row in rows])
    marks = page_reader.row_mismatches(page_reader.html_rows(table), page_reader.text_rows(second))

    texts = [
        row.text
        for row in page_elements(
            _page([_block(0, "table", table)]), 1, (5.0, 9.0), {}, tables={(0, 0): marks}
        )
    ]

    # Sağdaki tablonun etiketleri hiçbir satırda "etiket:" biçiminde geçmez.
    assert not any(label in text for text in texts for label in ("Pack:", "Qty:", "Price:"))


# --- Veri satırında üçüncü okuma (V3, 2026-12-10, `v3-okuma`, 0067): Paddle ile Qwen'in hizalı
# veri satırında anlaşamadığı hücreler tek istekte satır kodu ve sütun adıyla sorulur; üç
# okumanın ikisi aynıysa işaret konmaz. Aşağıdaki 19 hücre o günkü ölçümün hücreleridir (sahte
# cevaplarla). ---

_SIZES = ["XS", "SM", "MD", "LG", "XL", "XXL", "3XL", "4XL", "5XL"]
_POM_HEAD = ["Sort Order", "Dim", "Description", "Tol (-)", "Tol (+)"]
# (belge, satır kodu, okuyucunun satırı, ikinci okumanın satırı): 18 veri hücresi.
_DISPUTED_ROWS = [
    (
        "6026417 s.11",
        "RS005",
        ["2300", "RS005", "Front Rise", "-1 1/4", "1/4", *["12 1/4"] * 9],
        ["2300", "RS005", "Front Rise", "-1/4", "1/4", *["12 1/4"] * 9],
    ),
    (
        "6026417 s.11",
        "IO055",
        ["2340", "IO055", "Inseam - Shorts", "-1 1/4", "1/4", *["7"] * 9],
        ["2340", "IO055", "Inseam - Shorts", "-1/4", "1/4", *["7"] * 9],
    ),
    (
        "6026417 s.11",
        "WA025",
        ["2035", "WA025", "Waist Width at Edge - Relaxed", "-3 1/8", "3/8", *["18 1/2"] * 9],
        ["2035", "WA025", "Waist Width at Edge - Relaxed", "-3/8", "3/8", *["18 1/2"] * 9],
    ),
    (
        "6026417 s.11",
        "LG130",
        ["2230", "LG130", "Leg Opening at Edge", "-1 1/4", "1/4", *["11 3/4"] * 9],
        ["2230", "LG130", "Leg Opening at Edge", "-1/4", "1/4", *["11 3/4"] * 9],
    ),
    (
        "6026417 s.11",
        "DE141",
        ["2260", "DE141", "Bottom Hem Height (Bottoms)", "-1 1/8", "1/8", *["3 3/4"] * 9],
        ["2260", "DE141", "Bottom Hem Height (Bottoms)", "-1/8", "1/8", *["3/4"] * 9],
    ),
    (
        "6013448 s.24",
        "BW005",
        ["435", "BW005", "Chest Width 1 below Armhole", "-1 1/2", "1/2", *["25"] * 9],
        ["435", "BW005", "Chest Width 1 below Armhole", "-1/2", "1/2", *["25"] * 9],
    ),
    (
        "6026411 s.16",
        "BL005",
        ["5", "BL005", "Front Length from HPS", "-3 1/8", "3/8", "-1 1/2", "-1 1/2", *["5/8"] * 7],
        ["5", "BL005", "Front Length from HPS", "-3/8", "3/8", "-1/2", "-1/2", *["5/8"] * 7],
    ),
]


def _disputed(primary: list[str], second: list[str]) -> list[int]:
    return [column for column, (a, b) in enumerate(zip(primary, second, strict=True)) if a != b]


def _asked(reply: dict[str, str] | None, asks: list[str]) -> Any:
    def ask(cells: str) -> str:
        asks.append(cells)
        if reply is None:
            raise page_reader.CloudUnavailable("yok")
        return json.dumps(reply)

    return ask


def test_the_measured_cells_are_eighteen() -> None:
    assert sum(len(_disputed(primary, second)) for _, _, primary, second in _DISPUTED_ROWS) == 18


@pytest.mark.parametrize(
    ("code", "primary", "second"),
    [row[1:] for row in _DISPUTED_ROWS],
    ids=[f"{row[0]} {row[1]}" for row in _DISPUTED_ROWS],
)
def test_a_disputed_data_cell_takes_the_value_two_of_three_readings_agree_on(
    code: str, primary: list[str], second: list[str]
) -> None:
    head = [*_POM_HEAD, *_SIZES]
    table = _html([head, primary])
    other = [list(head), list(second)]
    marks = page_reader.row_mismatches(page_reader.html_rows(table), other)
    columns = _disputed(primary, second)
    assert marks  # bugün satır işaretli
    asks: list[str] = []
    # Üçüncü okuma görüntüdeki değeri verir; ölçümde 18 hücrenin 18'inde ikinci okumayla aynıydı.
    reply = {str(number): second[column] for number, column in enumerate(columns, start=1)}

    fixed = page_reader._third_reading(table, other, marks, None, _asked(reply, asks))

    assert len(asks) == 1  # tablo başına tek istek
    for number, column in enumerate(columns, start=1):
        assert f'{number}. satır "{code}", sütun "{head[column]}"' in asks[0]
    assert fixed is not None
    assert page_reader.html_rows(fixed)[1] == second
    assert page_reader.row_mismatches(page_reader.html_rows(fixed), other) == {}


def test_the_bottom_hem_height_row_reads_three_quarters_on_the_page(tmp_path: Path) -> None:
    # F7: okuyucu "¾"ü "3 3/4" okuyordu; satır "3/4" ile ve işaretsiz yazılır.
    head = [*_POM_HEAD, *_SIZES]
    _, _, primary, second = _DISPUTED_ROWS[4]
    qwen = "\n".join(" | ".join(row) for row in (head, second))
    columns = _disputed(primary, second)
    reply = json.dumps({str(number): second[c] for number, c in enumerate(columns, 1)})
    cloud = page_reader.CloudReaders(
        lambda _: qwen, _unavailable, _unavailable, None, lambda _image, _cells: reply
    )

    elements = _read(tmp_path, _paddle_table([head, primary]), lambda _: "", cloud)

    [row] = [element for element in elements if "DE141" in element.text]
    assert "MD: 3/4" in row.text and "3 3/4" not in row.text
    assert row.ocr_uncertain == ()


@pytest.mark.parametrize(
    ("third", "shown", "hidden"),
    [
        ("12", "12", False),  # okuyucuyla aynı: hücre kalır, işaret kalkar
        ("13", "13", False),  # ikinci okumayla aynı: hücre ikinci okumanın değerini alır
        ("18", "12", True),  # üçü de farklı: çoğunluk yok
        ("", "12", True),  # hücre okunamadı
        (None, "12", True),  # üçüncü okuma alınamadı
    ],
    ids=["okuyucuyla", "ikinciyle", "ucu-farkli", "bos", "alinamadi"],
)
def test_without_a_majority_the_cell_stays_marked(
    third: str | None, shown: str, hidden: bool
) -> None:
    table = _html([["POM", "MD", "LG"], ["Waist", "12", "40"]])
    other = [["POM", "MD", "LG"], ["Waist", "13", "40"]]
    marks = page_reader.row_mismatches(page_reader.html_rows(table), other)
    reply = None if third is None else {"1": third}

    fixed = page_reader._third_reading(table, other, marks, None, _asked(reply, []))

    rows = page_reader.html_rows(fixed or table)
    assert rows[1][1] == shown
    assert bool(page_reader.row_mismatches(rows, other)) is hidden
    assert (fixed is None) is hidden


def test_a_sign_or_a_joined_fraction_is_not_a_majority() -> None:
    # Kesirdeki korumalar burada da geçerli: eksi işareti birebir, "1 1/2" ile "11/2" ayrı.
    table = _html([["POM", "Tol (-)", "MD"], ["Waist", "-3 1/8", "1 1/2"]])
    other = [["POM", "Tol (-)", "MD"], ["Waist", "-3/8", "11/2"]]
    marks = page_reader.row_mismatches(page_reader.html_rows(table), other)

    fixed = page_reader._third_reading(
        table, other, marks, None, _asked({"1": "3/8", "2": "1 1/2"}, [])
    )

    # "3/8" hiçbiriyle aynı değil; "1 1/2" okuyucuyla aynı (ikinci okumanın "11/2"si değil).
    assert fixed == table
    assert page_reader.row_mismatches(page_reader.html_rows(table), other) == {1: ["-3", "1/8"]}


@pytest.mark.parametrize(
    ("rows", "second"),
    [
        # 19. hücre (RL s.76): uyuşmayan hücre başlık satırında; başlık sorulmaz.
        (
            [["Lot Size", "AQL1.0 Acc", "Rej"], ["2-8", "0", "1"]],
            [["Lot Size", "AQL 2.5 Acc", "Rej"], ["2-8", "0", "1"]],
        ),
        # Çok katlı başlığın alt katı veri satırı değildir.
        (
            [["Lot Size", "Level I", "Level II"], ["", "Acc 1", "Rej"], ["2-8", "0", "1"]],
            [["Lot Size", "Level I", "Level II"], ["", "Acc 2", "Rej"], ["2-8", "0", "1"]],
        ),
        # Sütun adında iki okuma anlaşmıyor: veri hücresi de sorulmaz.
        (
            [["POM", "MD 1", "LG"], ["Waist", "12", "40"]],
            [["POM", "MD 2", "LG"], ["Waist", "13", "40"]],
        ),
        # Başlıksız tablo (form): sütun adı yok.
        (
            [["Style", "6013448", "Season", "FW27"], ["Waist", "12", "Hip", "40"]],
            [["Style", "6013448", "Season", "FW27"], ["Waist", "13", "Hip", "40"]],
        ),
        # Etiketi tekrar eden satır eşinden emin değil.
        (
            [["POM", "MD"], ["SL095", "12"], ["SL095", "14"]],
            [["POM", "MD"], ["SL095", "13"], ["SL095", "14"]],
        ),
    ],
    ids=["baslik-hucresi", "alt-kat", "sutun-adi-onaysiz", "form", "ayni-etiket"],
)
def test_header_cells_and_unsure_rows_are_not_asked(
    rows: list[list[str]], second: list[list[str]]
) -> None:
    table = _html(rows)
    marks = page_reader.row_mismatches(page_reader.html_rows(table), second)
    asks: list[str] = []

    fixed = page_reader._third_reading(table, second, marks, None, _asked({"1": "13"}, asks))

    assert (fixed, asks) == (None, [])
    assert marks


def test_the_third_reader_is_asked_only_at_its_zero_retention_providers(tmp_path: Path) -> None:
    from visual_agent.ingest import tools

    opus = "anthropic/claude-opus-5.5"
    bodies: list[dict[str, Any]] = []

    def handle(request: httpx.Request) -> httpx.Response:
        if request.url.path.endswith("/endpoints/zdr"):
            tags = ("amazon-bedrock", "google-vertex/global", "anthropic")
            entries = [{"model_id": opus, "tag": tag, "safety_retention": False} for tag in tags]
            return httpx.Response(200, json={"data": entries})
        bodies.append(json.loads(request.content))
        return httpx.Response(200, json={"choices": [{"message": {"content": '{"1": "13"}'}}]})

    config = page_reader.CloudConfig(
        base_url="https://openrouter.test/api/v1",
        api_key="test",
        cache=tmp_path,
        reader_model=QWEN,
        figure_check_model=GEMMA,
        third_model=opus,
        third_providers=("amazon-bedrock", "google-vertex"),
        transport=httpx.MockTransport(handle),
    )
    readers = tools._cloud_readers(config)
    assert readers is not None and readers.cells is not None
    cells = readers.cells
    image = Image.new("RGB", (40, 20), "white")

    first = cells(image, '\n1. satır "Waist", sütun "MD"')
    again = cells(image, '\n1. satır "Waist", sütun "MD"')
    other = cells(image, '\n1. satır "Hip", sütun "MD"')

    assert (first, again, other) == ('{"1": "13"}',) * 3
    assert len(bodies) == 2  # aynı tablo ve aynı hücreler ikinci kez ödenmez
    body = bodies[0]
    assert body["model"] == opus
    assert body["provider"]["only"] == ["amazon-bedrock", "google-vertex"]
    assert body["provider"]["zdr"] is True
    assert "cache_control" not in json.dumps(body)  # istem önbelleği yok
    text = body["messages"][0]["content"][0]["text"]
    assert text == page_reader.CELLS_PROMPT + '\n1. satır "Waist", sütun "MD"'


def test_without_a_zero_retention_provider_the_third_reading_is_unavailable(
    tmp_path: Path,
) -> None:
    server = _OpenRouter('{"1": "13"}')  # dizinde yalnız Qwen ve Gemma'nın sağlayıcısı var
    config = server.config(tmp_path)
    cells = page_reader.cloud_reader(
        config, "anthropic/claude-opus-5.5", page_reader.CELLS_PROMPT, 100, providers=("x",)
    )

    with pytest.raises(page_reader.CloudUnavailable):
        cells(Image.new("RGB", (40, 20), "white"), "\n1.")
    assert server.bodies == []


def _spanned(head: str, *rows: list[str]) -> str:
    body = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in row) + "</tr>" for row in rows)
    return f"<table><tr>{head}</tr>{body}</table>"


@pytest.mark.parametrize(
    ("table", "second", "reply"),
    [
        # Uyuşmayan hücre satır kodunun kendisi: soru okuyucunun kodunu taşır, cevap yankılar.
        (
            _html(
                [
                    ["Sort Order", "Dim", "Description", "MD"],
                    ["2300", "RS005", "Front Rise", "12"],
                    ["2340", "IO055", "Inseam", "7"],
                ]
            ),
            [
                ["Sort Order", "Dim", "Description", "MD"],
                ["2300", "RS006", "Front Rise", "12"],
                ["2340", "IO055", "Inseam", "7"],
            ],
            "RS005",
        ),
        # Kodu uyuşmayan satırın öbür hücresi de sorulmaz (ön ekle bağlanan etiket).
        (
            _html([["Code", "MD", "LG"], ["A1234", "12", "40"]]),
            [["Code", "MD", "LG"], ["A12345", "13", "40"]],
            "12",
        ),
        # Sütun adı tekrar ediyor: hangi "Acc" belli değil.
        (
            _html(
                [
                    ["Lot", "Acc", "Rej", "Acc", "Rej"],
                    ["Small", "0", "1", "0", "2"],
                    ["Large", "0", "1", "2", "3"],
                ]
            ),
            [
                ["Lot", "Acc", "Rej", "Acc", "Rej"],
                ["Small", "0", "1", "1", "2"],
                ["Large", "0", "1", "2", "3"],
            ],
            "0",
        ),
        # İki katlı başlık: üst katın adı iki sütunu kaplar.
        (
            _spanned(
                "<td>Lot</td><td colspan='2'>Level I</td><td colspan='2'>Level II</td>",
                ["", "Acc", "Rej", "Acc", "Rej"],
                ["Small", "1", "1", "1", "2"],
                ["Large", "0", "1", "2", "3"],
            ),
            [
                ["Lot", "Level I", "", "Level II", ""],
                ["", "Acc", "Rej", "Acc", "Rej"],
                ["Small", "0", "1", "1", "2"],
                ["Large", "0", "1", "2", "3"],
            ],
            "1",
        ),
        # Sayısal alt başlık (beden numaraları) veri satırı sanılmaz.
        (
            _spanned(
                "<td>POM</td><td colspan='3'>Size</td>",
                ["Code", "32", "34", "36"],
                ["Waist", "12", "13", "14"],
                ["Hip", "20", "21", "22"],
            ),
            [
                ["POM", "Size", "", ""],
                ["Code", "82", "34", "36"],
                ["Waist", "12", "13", "14"],
                ["Hip", "20", "21", "22"],
            ],
            "32",
        ),
        # Satır kodu boş: soru satırı tarif edemez.
        (
            _html([["POM", "MD", "LG"], ["Waist", "12", "40"], ["7", "15", "44"]]),
            [["POM", "MD", "LG"], ["Waist", "12", "40"], ["7", "16", "44"]],
            "15",
        ),
        # Başlıkta işaret çelişkisi: iki okuma sütun adında anlaşmıyor.
        (
            _html([["POM", "Tol (-)", "Tol (+)"], ["Waist", "-1 1/4", "1/4"]]),
            [["POM", "Tol (+)", "Tol (-)"], ["Waist", "-1/4", "1/4"]],
            "-1 1/4",
        ),
        # Başlıkta aynı adlar başka sırada.
        (
            _html([["POM", "Chest", "Waist"], ["A1", "12", "40"]]),
            [["POM", "Waist", "Chest"], ["A1", "13", "40"]],
            "12",
        ),
        # İkinci okuma hücreyi boş görmüş: okuyucu + üçüncü çoğunluk sayılmaz.
        (
            _html([["POM", "MD", "LG"], ["Waist", "12", "40"]]),
            [["POM", "MD", "LG"], ["Waist", "", "40"]],
            "12",
        ),
    ],
    ids=[
        "kod-hucresi",
        "kodu-uyusmayan-satir",
        "tekrar-eden-sutun",
        "iki-katli-baslik",
        "sayisal-alt-baslik",
        "bos-kod",
        "isareti-celisen-baslik",
        "sirasi-farkli-baslik",
        "ikinci-okuma-bos",
    ],
)
def test_a_cell_the_question_cannot_single_out_keeps_its_mark(
    table: str, second: list[list[str]], reply: str
) -> None:
    """0067 incelemesi (2026-12-10; C1, C2, R1, R2, R3): bu girdilerde üçüncü okumanın cevabı
    okuyucuyla aynı olsa da işaret kalkmamalı. Kuralı değiştiren her deneme bunları korumalı."""
    rows = page_reader.html_rows(table)
    before = page_reader.row_mismatches(rows, second)
    assert before
    replies = {str(number): reply for number in range(1, 6)}

    fixed = page_reader._third_reading(table, second, before, None, _asked(replies, []))

    assert fixed is None
    assert page_reader.row_mismatches(rows, second) == before

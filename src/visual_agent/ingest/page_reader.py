"""Taranmış sayfaların ve gömülü görsellerin okuyucusu: PaddleOCR-VL okur, ikinci okuma bloğu
yeniden okur.

Sayfa PaddleOCR-VL'nin resmi akışıyla (düzen + bölge) okunur; her bloğun sayı ve kodları ikinci
okumanın aynı bloktaki okumasıyla sayılarak karşılaştırılır, sayısı tutmayan değer belirsiz
sayılır ve cevapta gizlenir. OpenRouter anahtarı varsa ikinci okuma Qwen3-VL'dir (ZDR), alınamayan
blokta Tesseract; okuyucunun boş bıraktığı şekil bloklarını Qwen3-VL okur, Gemma denetler
(kararlar 0010, 0035).

Eşdeğerlik kuralları ve sayarak karşılaştırma `evals/ocr_score.py` ile `evals/ocr_truth.py`
içindeki kodun kopyasıdır; uygulama ölçüm paketinden içe aktarmaz. İki kopyanın kayıtlı
okumalarda aynı sonucu verdiğini `tests/test_page_reader.py` sınar.
"""

import asyncio
import email.utils
import hashlib
import html
import io
import ipaddress
import json
import logging
import math
import re
import tempfile
import threading
import time
from collections import Counter
from collections.abc import Awaitable, Callable, Iterator, Mapping, Sequence
from collections.abc import Set as AbstractSet
from dataclasses import dataclass, replace
from datetime import UTC, datetime
from functools import partial
from html.parser import HTMLParser
from pathlib import Path
from typing import Any, Protocol, cast
from urllib.parse import urlsplit

import httpx
import pypdfium2
import pypdfium2.raw as pdfium_c
from PIL import Image, ImageOps

from visual_agent.domain.document import Box, SourceLocation
from visual_agent.generation.helpers import JsonModel
from visual_agent.generation.openrouter import fetch_zdr_index, select_providers
from visual_agent.ingest.elements import (
    CLOUD_OUTAGE,
    NUMERIC_TEXT_RE,
    CloudOutage,
    Element,
    ElementKind,
    carries_value,
    header_fits,
    report_progress,
    with_empty_cells_marked,
)
from visual_agent.ingest.external import ReaderUnavailable, tesseract_text
from visual_agent.ingest.pdf_tables import TableCell, TableRow, group_table_rows
from visual_agent.ingest.text_layer import IMAGE_COVER_RATIO

logger = logging.getLogger(__name__)

LOCAL_BACKEND = "local"
_MODEL = "PaddlePaddle/PaddleOCR-VL-1.6"
_PIPELINE_VERSION = "v1.6"
RENDER_DPI = 300
POINTS_PER_INCH = 72
_SERVER_TIMEOUT_SECONDS = 5.0
_TESSERACT_TIMEOUT_SECONDS = 120
_BLANK_LEVEL = 250
"""En koyu pikseli bu kadar açık olan sayfa boştur."""
_HEADING_LABELS = frozenset({"paragraph_title", "doc_title"})

NOT_CONFIGURED = (
    "Taranmış sayfalar ve görseller için okuyucu ayarlanmamış (VA_PAGE_READER); belge okuyucuyu"
    " bekliyor."
)
UNREACHABLE = "Taranmış sayfaların okuyucusuna ulaşılamadı; belge okuyucuyu bekliyor."


# --- Ölçülmüş kodun kopyası: eşdeğerlik (evals/ocr_truth.py) ---

_VULGAR = {
    "½": "1/2",
    "⅓": "1/3",
    "⅔": "2/3",
    "¼": "1/4",
    "¾": "3/4",
    "⅛": "1/8",
    "⅜": "3/8",
    "⅝": "5/8",
    "⅞": "7/8",
}
_SUPER = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹", "0123456789")
_SUB = str.maketrans("₀₁₂₃₄₅₆₇₈₉", "0123456789")
_SCRIPT_FRACTION_RE = re.compile(r"(\d?)([⁰¹²³⁴⁵⁶⁷⁸⁹]+)[⁄/∕]([₀₁₂₃₄₅₆₇₈₉0-9]+)")
_LATEX_FRACTION_RE = re.compile(
    r"(\d?)\s*\\[dt]?frac\{(\{)?([^{}]*)\}(?(2)\})\{(\{)?([^{}]*)\}(?(4)\})"
)
"""Okuyucu kesrin argümanlarını tek ya da çift süslü parantezle yazabilir ("1\\frac{{1}}{{8}}");
kapanış açılışla aynı sayıda parantezdir: kesre ait olmayan parantez yutulmaz."""
_LATEX_GROUP_RE = re.compile(
    r"\{(\s*-?\d*\s*\\[dt]?frac\{(\{)?[^{}]*\}(?(2)\})\{(\{)?[^{}]*\}(?(3)\})\s*)\}"
)
"""Kesri saran LaTeX grup parantezi biçimdir: "-{1\\frac{1}{4}}" "-1 1/4" okunur."""
_ORDINAL_RE = re.compile(r"\s*\^\{(st|nd|rd|th|\*)\}", re.IGNORECASE)
"""Okuyucunun sıra eki ve yıldız üst simgesi düz yazıdır: "Apr 9 ^{th}" "Apr 9th" okunur.
Öbür üst simgeler ("^{\\circ}", "^{{a}}" çoğu kez yanlış okunmuş inç işareti, "^{2}") kalır:
çevirmek yanlış birim gösterebilir."""
_LATEX_SYMBOLS = {
    "rightarrow": "→",
    "leftarrow": "←",
    "leftrightarrow": "↔",
    "Rightarrow": "⇒",
    "Leftarrow": "⇐",
    "times": "×",
    "pm": "±",
    "geq": "≥",
    "leq": "≤",
    "ge": "≥",
    "le": "≤",
}
_LATEX_SYMBOL_RE = re.compile(
    r"\\(" + "|".join(sorted(_LATEX_SYMBOLS, key=len)[::-1]) + r")(?![A-Za-z])"
)
"""Okuyucunun LaTeX işaretleri düz yazıdır: "10mm \\rightarrow 11mm" "10mm → 11mm" okunur;
yoksa cevapta "\\rightarrow" görünür. Ölçüm kopyasında yok; kayıtlı okumalarda bu işaretler
geçmez."""
_MINUS_RE = re.compile(r"[−–‑]")
_SIGN_SPACE_RE = re.compile(r"(?<![\w)])- +(?=\d)")
_SLASH_SPACE_RE = re.compile(r"(?<=\d) */ *(?=\d)")
_QUOTES = str.maketrans({"″": '"', "“": '"', "”": '"', "’": "'", "‘": "'", "$": None})


def _script_fraction(match: re.Match[str]) -> str:
    lead, top, bottom = match.groups()
    space = " " if lead else ""
    return f"{lead}{space}{top.translate(_SUPER)}/{bottom.translate(_SUB)}"


def canonical(text: str) -> str:
    """Değerin karşılaştırılan yazımı: kesir, eksi, boşluk ve tırnak yazımları tekleşir.
    Kesir yazımları ölçüm kopyasından (evals/ocr_truth.py) geniştir: çift parantezli argüman ve
    kesri saran grup parantezi; kayıtlı okumalarda ikisi de geçmez."""
    text = _ORDINAL_RE.sub(r"\1", text)
    text = _LATEX_SYMBOL_RE.sub(lambda match: _LATEX_SYMBOLS[match.group(1)], text)
    text = _LATEX_GROUP_RE.sub(r"\1", text)
    text = _LATEX_FRACTION_RE.sub(
        lambda m: f"{m.group(1)} {m.group(3)}/{m.group(5)}".lstrip(), text
    )
    for glyph, plain in _VULGAR.items():
        text = re.sub(rf"(\d?){glyph}", rf"\1 {plain}", text)
    text = _SCRIPT_FRACTION_RE.sub(_script_fraction, text)
    text = text.replace("⁄", "/").replace("∕", "/").translate(_QUOTES)
    text = _MINUS_RE.sub("-", text)
    text = " ".join(text.split())
    text = _SIGN_SPACE_RE.sub("-", text)
    text = _SLASH_SPACE_RE.sub("/", text)
    return text.replace(" %", "%")


# --- Ölçülmüş kodun kopyası: sayarak karşılaştırma (evals/ocr_score.py) ---


class _HtmlTable(HTMLParser):
    """HTML tablonun satırları; birleşik hücre kapladığı yer kadar yer tutar: colspan yanındaki
    sütunlarda, rowspan alttaki satırlarda boş hücre ("") bırakır. Yer tutucu olmadan alt satırlar
    kısa kalır, sütunlar sola kayar ve başlık uyumu (`header_fits`) tutmaz. Boş hücre metne
    girmez; sayarak karşılaştırma değişmez."""

    def __init__(self) -> None:
        super().__init__()
        self.rows: list[list[str]] = []
        self._cell: list[str] | None = None
        self._span = 1
        self._down = 1
        self._carry: dict[int, int] = {}
        """Sütun → yukarıdaki rowspan'in daha kaplayacağı satır sayısı."""
        self.spans: list[list[tuple[int, int, int]]] = []
        self.own: list[list[str]] = []
        """Satırların yalnız kendi hücreleri (rowspan yer tutucusu yok); başlıksız yazım için."""

    def _fill_carried(self) -> None:
        row = self.rows[-1]
        while self._carry.get(len(row), 0) > 0:
            self._carry[len(row)] -= 1
            row.append("")

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag == "tr":
            self.rows.append([])
            self.spans.append([])
            self.own.append([])
        elif tag in ("td", "th"):
            values = dict(attrs)
            self._cell = []
            self._span = int(values.get("colspan") or 1)
            self._down = int(values.get("rowspan") or 1)
            if self.rows:
                self._fill_carried()

    def handle_endtag(self, tag: str) -> None:
        if tag in ("td", "th") and self._cell is not None and self.rows:
            # PaddleOCR-VL hücre içi satır sonunu "\\n" diye yazar: biçimdir, boşluk sayılır.
            text = "".join(self._cell).replace("\\n", "\n")
            start = len(self.rows[-1])
            self.rows[-1] += [" ".join(text.split())] + [""] * (self._span - 1)
            self.spans[-1].append((start, start + self._span, self._down))
            self.own[-1] += [" ".join(text.split())] + [""] * (self._span - 1)
            for column in range(start, start + self._span):
                if self._down > 1:
                    self._carry[column] = self._down - 1
            self._cell = None
        elif tag == "tr" and self.rows:
            self._fill_carried()

    def handle_data(self, data: str) -> None:
        if self._cell is not None:
            self._cell.append(data)


def html_rows(table: str, merged_down: bool = True) -> list[list[str]]:
    """merged_down=False: rowspan alttaki satırlarda yer tutmaz (başlıksız yazım; yer tutucu
    "(boş)" olurdu, oysa hücre boş değil, üstteki grup etiketinin devamıdır)."""
    parser = _HtmlTable()
    parser.feed(table)
    return parser.rows if merged_down else parser.own


def html_spans(table: str) -> list[list[tuple[int, int, int]]]:
    """Her satırın gerçek hücreleri: (ilk sütun, son sütun + 1, kapladığı satır sayısı); yer
    tutucular yok."""
    parser = _HtmlTable()
    parser.feed(table)
    return parser.spans


_TOKEN_EDGES = ".,;:()[]{}|\"'"
_CODE_RE = re.compile(r"^[A-ZÇĞİÖŞÜ]{2,}(?:-[A-Z0-9ÇĞİÖŞÜ]+)*$")
"""Rakamsız kod: en az iki büyük harf, tireyle parçalar ("AXL", "XS-AXL")."""


_LETTER_COMMA_DIGIT_RE = re.compile(r"(?<=[^\W\d_]),(?=\d)")
"""Harften sonra virgül, ardından rakam iki sözcüktür ("9th,2025"; öbür okuma
"9th, 2025" yazar). Rakamlar arasındaki virgül sayının parçasıdır ("3,201")."""


def _words(text: str) -> list[str]:
    """Metnin sözcükleri, karşılaştırılan yazımla ve kenar noktalaması atılmış."""
    spaced = _LETTER_COMMA_DIGIT_RE.sub(", ", canonical(text))
    return [token for raw in spaced.split() if (token := raw.strip(_TOKEN_EDGES))]


def value_tokens(text: str) -> list[str]:
    """Karşılaştırılan sayı ve kod parçaları: rakam içeren her parça ve rakamsız kodlar.
    "27 1/2" iki parçadır: "27" ve "1/2"."""
    return [
        token
        for token in _words(text)
        if any(ch.isdigit() for ch in token) or _CODE_RE.match(token)
    ]


def count_mismatches(primary: str, second: str) -> list[str]:
    """Birinci okumanın sayı ve kod parçalarından, iki okumada geçiş sayısı farklı olanlar.
    Bilinen zayıflık: aynı bloktaki iki hata birbirini dengelerse sayılar tutar ve geçer.

    Rakamlı parçada harf büyüklüğü karşılaştırmaya girmez ("KNT-226131/LIVe" ile "…/LIVE"):
    rakamlar aynen karşılaştırılır. Rakamsız kodlar
    büyük-küçük harfe duyarlı kalır. İşaret parçanın kendi yazımıyla döner."""
    first, other = (
        Counter(map(_folded, value_tokens(primary))),
        Counter(map(_folded, value_tokens(second))),
    )
    return sorted(
        {token for token in value_tokens(primary) if other[_folded(token)] != first[_folded(token)]}
    )


def _folded(token: str) -> str:
    """Harf büyüklüğü yalnız ayraçlı kodda eşitlenir ("KNT-226131/LIVe"); bitişik birimli sayı
    ("10mA" / "10MA", mili / mega) harfe duyarlı kalır."""
    coded = any(ch.isdigit() for ch in token) and any(ch in "-/" for ch in token)
    return token.casefold() if coded else token


# --- Satır düzeyinde uyuşma: tablo okumalarında sayım satır satır ---


class RowMarks(dict[int, list[str]]):
    """Tablonun satır numarasına göre uyuşmayan parçalar ({kaynak satır no: [parça]}).

    second: ikinci okumanın satırları; yalnız ızgara başlığının sütun hizasıyla onayı okur
    (`_headers_aligned`). signed: aynı harfli rakamsız hücresinin işareti öbür okumada farklı
    olan satırlar ("Tol (+)" / "Tol (-)"); böyle satır başlık olarak onaylanmaz (`_confirmed`).
    İşaretler bunlardan etkilenmez."""

    second: tuple[tuple[str, ...], ...] = ()
    signed: frozenset[int] = frozenset()
    bound: Mapping[int, int] = {}
    """Öbür okumada aynı genişlikte tek satıra bağlanan satırlar ({satır no: öbür satır no});
    kesirde üçüncü okuma (`_third_reading`) hücreleri bunlarla karşılaştırır."""


def _row_key(cells: Sequence[str]) -> str:
    """Satır etiketi: satırın ilk dolu hücresi, harf ve rakam dışı karakterler atılmış, küçük
    harfle ("LG040 Waist:" ile "lg040 waist" aynı)."""
    return _squash(next((cell for cell in cells if cell.strip()), ""))


def text_rows(text: str) -> list[list[str]]:
    """Düz metin okumasının satırları: her satır bir tablo satırıdır, hücreler "|" ile ayrılır
    (iki istem de tabloyu böyle ister); ayraçsız satır tek hücredir (form satırını
    "Size Range XS-4XL" diye yazabilir). Ayraç satırları ("---|---") atılır."""
    rows = []
    for line in text.splitlines():
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if any(ch.isalnum() for cell in cells for ch in cell):
            rows.append(cells)
    return rows


def _squash(text: str) -> str:
    """Hücre karşılaştırma biçimi: harf büyüklüğü, noktalama ve boşluk yok sayılır."""
    return "".join(ch for ch in canonical(text).casefold() if ch.isalnum())


_MIN_PREFIX_LABEL = 4
"""Etiket ön ek olarak eşleşebilir ("styleactualsizes" ile "styleactualsizesxssm…": öbür okuma
etiketle değeri aynı hücreye yazdı); çok kısa etiket ön ek olarak eşleşmez."""


def _label_matches(label: str, key: str, exact: bool) -> bool:
    if exact or min(len(label), len(key)) < _MIN_PREFIX_LABEL:
        return label == key
    return key.startswith(label) or label.startswith(key)


_Keyed = Sequence[tuple[str, str]]
"""Öbür okumanın satırları: (etiket, karşılaştırma biçimindeki bütün metni)."""


def _candidates(label: str, keyed: _Keyed, used: set[int], taken: Sequence[int]) -> Iterator[int]:
    for exact in (True, False):
        for index, (key, _) in enumerate(keyed):
            if index not in used and index not in taken and _label_matches(label, key, exact):
                yield index


_MIN_WORD_LETTERS = 3
"""Sayısal hücre ölçütünde sözcük sayılan en kısa harf dizisi ("in", "mm", "W" birimdir)."""


def _numeric_cell(cell: str) -> bool:
    """Rakam içeren ve ağırlıklı olarak sayı ya da sayı + birim olan hücre ("-3 1/8", "1.5454",
    "KNIT 2 (K2)"): rakamlı parçaları en az üç harfli sözcükleri kadar. Böyle hücrenin değerleri
    sayımla denetlenir; hücre karşılaştırmasına girmez (tek bir yanlış okunan ölçü satırın
    öbür ölçülerini gizlemesin). Rakamsız büyük harfli sözcük ("RISK") sözcük sayılır."""
    words = _words(cell)
    digits = sum(1 for word in words if _DIGIT_RE.search(word))
    letters = sum(
        1
        for word in words
        if not _DIGIT_RE.search(word) and sum(ch.isalpha() for ch in word) >= _MIN_WORD_LETTERS
    )
    return digits > 0 and digits >= letters


def _bind(row: Sequence[str], keyed: _Keyed, used: set[int]) -> list[int] | None:
    """Satırın öbür okumadaki eşleri (`row_mismatches`); bulunamazsa None. Bulunanlar
    kullanılmış sayılır."""
    cells = [(cell, text) for cell in row if (text := _squash(cell))]
    if not cells:
        return None
    for first in _candidates(cells[0][1], keyed, used, ()):
        chosen = [first]
        for cell, text in cells:
            if text in keyed[chosen[-1]][1] or _numeric_cell(cell):
                continue
            digits = _DIGIT_RE.search(cell)
            pair = None if digits else next(_candidates(text, keyed, used, chosen), None)
            if pair is None:
                break
            chosen.append(pair)
        else:
            used.update(chosen)
            return chosen
    return None


def row_mismatches(primary: Sequence[Sequence[str]], other: Sequence[Sequence[str]]) -> RowMarks:
    """Birinci okumanın her satırı öbür okumada eşine bağlanır: ilk dolu hücre (etiket) öbür
    satırın ilk hücresiyle eşleşir (önce birebir, yoksa ön ek; aynı etiket birden çok geçerse
    hücreleri tutan ilk satır; bir satır bir kez kullanılır), sonraki her hücre de eşlenen
    satırda geçmelidir (harf büyüklüğü, noktalama ve boşluk yok sayılır); sayısal hücreler
    (`_numeric_cell`) bu karşılaştırmaya girmez, değerleri sayımla denetlenir. Geçmeyen rakamsız
    hücre yeni bir "etiket | değer" çiftinin etiketi olabilir: form satırını öbür okuma çift
    çift ayrı satıra yazar ("Sample Status | … | Main Material # | KNT-222888"). Satırın sayı ve
    kodları eşlenen satırlarla sayılır.

    Eşi olmayan satırın bütün hücreleri (sayı içermeyen sözcükleri de) belirsizdir: satır
    indekste kalır, ondan alıntı yapan cümle gizlenir. Satır sırası önemsizdir, bağı önemlidir:
    sütun bir satır kayarsa (Bold s.21: risk doğru, azaltma bir öncekinin) blokta sözcükler ve
    sayılar tutar, satırda tutmaz. Değer taşıyan satırlar önce eşlenir.

    Sınır: öbür okuma her hücreyi ayrı satıra yazarsa (ayraçsız satır listesi) rakamsız hücre
    çift etiketi gibi her yerde bulunur; rakamsız hücrenin kayması bu durumda yakalanmaz."""
    keyed = [(_row_key(row), _squash(" ".join(row))) for row in other]
    used: set[int] = set()

    marks = RowMarks()
    marks.second = tuple(tuple(row) for row in other)
    signed: set[int] = set()
    bound: dict[int, int] = {}
    texts = [" ".join(row) for row in primary]
    for index in sorted(range(len(primary)), key=lambda i: not value_tokens(texts[i])):
        text = texts[index]
        matched = _bind(primary[index], keyed, used)
        if matched is None:
            if words := [word for word in _words(text) if any(ch.isalnum() for ch in word)]:
                marks[index] = sorted(set(words))
            continue
        aligned = len(matched) == 1 and len(other[matched[0]]) == len(primary[index])
        mismatched = _cell_mismatches(primary[index], other[matched[0]]) if aligned else None
        if aligned:
            bound[index] = matched[0]
        if aligned and _sign_differs(primary[index], other[matched[0]]):
            signed.add(index)
        if mismatched is None:
            mismatched = count_mismatches(text, " ".join(" ".join(other[i]) for i in matched))
        if mismatched:
            marks[index] = mismatched
    marks.signed = frozenset(signed)
    marks.bound = bound
    return marks


_SIGNS = frozenset("+-±<>≤≥")


def _signed(row_marks: Mapping[int, Sequence[str]] | None) -> frozenset[int]:
    return row_marks.signed if isinstance(row_marks, RowMarks) else frozenset()


def _sign_differs(row: Sequence[str], other: Sequence[str]) -> bool:
    """Rakamsız hücre öbür okumada aynı harflerle ama başka işaretle ("Tol (+)" / "Tol (-)"):
    iki okuma sütunun adında anlaşmıyor. Satır eşlemesi (`_squash`) işareti görmez."""
    return any(
        _squash(cell) == _squash(second)
        and {ch for ch in canonical(cell) if ch in _SIGNS}
        != {ch for ch in canonical(second) if ch in _SIGNS}
        for cell, second in zip(row, other, strict=True)
        if cell.strip() and not _DIGIT_RE.search(cell)
    )


def _cell_mismatches(row: Sequence[str], other: Sequence[str]) -> list[str]:
    """Satır öbür okumada tek bir satıra ve aynı hücre sayısıyla bağlandıysa sayım hücre
    hücredir: uyuşmayan hücrenin uyuşmayan parçaları işaretlenir. Parça satırın uyuşan bir
    hücresinde de geçiyorsa ("13 3/4" yanlış, "14 3/4" doğru: ortak "3/4") işaret uyuşmayan
    hücrenin bitişik değer yazımıdır ("13 3/4"): doğru hücre gizlenmez.
    Yazım bitişik değilse parçanın kendisi işaretlenir (fazla gizler, eksik değil).
    Hizası doğrulanamayan satır (`row_mismatches`) bugünkü gibi parça parça sayılır."""
    wrong = [count_mismatches(cell, second) for cell, second in zip(row, other, strict=True)]
    agreed = {
        t for cell, bad in zip(row, wrong, strict=True) if not bad for t in value_tokens(cell)
    }
    found: set[str] = set()
    for cell, bad in zip(row, wrong, strict=True):
        if not bad:
            continue
        values = value_tokens(cell)
        spelled = " ".join(values)
        joined = f" {' '.join(_words(cell))} "
        whole = len(values) > 1 and f" {spelled} " in joined
        found |= {spelled if whole and token in agreed else token for token in bad}
    return sorted(found)


SecondReader = Callable[[Image.Image], str]
_BLOCK_PAD = 4


def _block_text(block: Mapping[str, Any]) -> str:
    content = str(block.get("block_content") or "")
    if block.get("block_label") == "table":
        return " ".join(text for row in html_rows(content) for text in row)
    return content


def _block_crop(
    data: Mapping[str, Any], image: Image.Image, block: Mapping[str, Any]
) -> Image.Image:
    """Bloğun kırpıntısı; blok kutusu okuyucuya verilen görüntünün pikselidir."""
    scale_x = image.width / float(data.get("width") or image.width)
    scale_y = image.height / float(data.get("height") or image.height)
    left, top, right, bottom = block["block_bbox"]
    return image.crop(
        (
            max(0, int(left * scale_x) - _BLOCK_PAD),
            max(0, int(top * scale_y) - _BLOCK_PAD),
            min(image.width, int(right * scale_x) + _BLOCK_PAD),
            min(image.height, int(bottom * scale_y) + _BLOCK_PAD),
        )
    )


def second_reading_marks(
    data: Mapping[str, Any], image: Image.Image, read: SecondReader
) -> dict[int, list[str]]:
    """Her blok için ikinci okumayla geçiş sayısı tutmayan parçalar ({blok numarası: [parça]})."""
    marks: dict[int, list[str]] = {}
    for block in data["parsing_res_list"]:
        content = _block_text(block)
        if not value_tokens(content):
            continue
        mismatched = count_mismatches(content, read(_block_crop(data, image, block)))
        if mismatched:
            marks[int(block["block_id"])] = mismatched
    return marks


def tesseract_reader(executable: str, language: str = "tur+eng") -> SecondReader:
    """İkinci okuma: Tesseract, eğiklik düzeltmesiz, seyrek kip (psm 11): sayım için sıra
    gerekmez, tablodaki dağınık hücreler de okunur."""

    def read(image: Image.Image) -> str:
        with tempfile.TemporaryDirectory() as work:
            source = Path(work) / "blok.png"
            image.save(source)
            return tesseract_text(executable, source, language, "11", _TESSERACT_TIMEOUT_SECONDS)

    return read


# --- Bulut okuması: ikinci okuma Qwen3-VL, şekil blokları Qwen3-VL + Gemma ---

CHECK_PROMPT = (
    "Görüntüdeki bütün yazıyı, sayıları ve işaretleri olduğu gibi aynen yaz. Tablo varsa her satırı"
    " ayrı satıra yaz, hücreleri ' | ' ile ayır. Düzeltme, çeviri, özet ya da yorum ekleme;"
    " okuyamadığını yazma. Yalnız metni ver."
)
FIGURE_PROMPT = (
    "Görseldeki bütün yazıları, sayıları ve etiketleri satır satır aynen yaz; tablo varsa"
    " satır/sütunla; yorum ekleme. Okuyamadığını yazma."
    ' Yalnız JSON ver: {"lines": ["..."], "tables": [{"rows": [["hücre", "..."]]}]}.'
    " Yazı yoksa boş listeler ver."
)
"""İki istem de ölçülen istemlerdir (docs/okuma-planlari.md, A-q1)."""
CELLS_PROMPT = (
    "Görüntüdeki tabloda aşağıda satır kodu ve sütun adıyla verilen hücrelerde yazanı olduğu"
    " gibi aynen oku. Düzeltme, çeviri ya da yorum ekleme; okuyamadığın hücreyi boş bırak."
    ' Yalnız JSON ver: {"1": "...", "2": "..."}.'
)
"""Veri satırında üçüncü okumanın istemi (`_third_reading`); hücre listesi sonuna eklenir."""
CHECK_MAX_TOKENS = 4096
FIGURE_MAX_TOKENS = 2048
CELLS_MAX_TOKENS = 2048
_CLOUD_SECONDS = 120.0
_RATE_LIMIT_RETRIES = 3
"""429 (istek sınırı) alınan çağrı en çok bu kadar kez beklenip yeniden denenir."""
_PACED_RETRIES = 6
"""Okuyucu modelinde (Qwen; tek ZDR sağlayıcısı DeepInfra) 6 deneme (2, 4, 8, 16, 32, 60 sn: devre
yaklaşık 2 dakikadan sonra açılır): 3 deneme (14 sn) saatlik 429 dalgasında tükeniyordu.
Gemma'nın 12 ZDR sağlayıcısı var; onun çağrıları bu sınıra girmez."""
_MIN_REQUEST_GAP = 2.0
"""Okuyucu modelinin istekleri arası en az bu kadar saniye ve aynı anda tek istek (süreç
içinde). Saatte ≈90 çağrı (dakikada 1,5) sınıra yetmez; 429'lar art arda isteklerde geldi
(13:39'da 3 sn'de 4 çağrı). 2 sn aralık okumayı yavaşlatmaz: okuyucu sayfası dakikalar sürer."""
_pause = time.sleep
"""Testler sahte bekleme verir."""
_REQUEST_LOCK = threading.Lock()
_last_request = [0.0]
_RATE_LIMIT_FIRST_WAIT = 2.0
_RATE_LIMIT_MAX_WAIT = 60.0
_sleep = asyncio.sleep
"""Testler sahte uykuyla değiştirir."""


def _rate_limit_wait(response: httpx.Response, attempt: int) -> float:
    """Retry-After (saniye ya da HTTP tarihi) varsa ona uyulur, yoksa 2, 4, 8 sn; üst sınır
    60 sn."""
    header = str(response.headers.get("retry-after", "")).strip()
    wait: float = _RATE_LIMIT_FIRST_WAIT * 2**attempt
    if header:
        try:
            seconds = float(header)
            if math.isfinite(seconds):  # "nan" ve "inf" yok sayılır
                wait = seconds
        except ValueError:
            try:
                when = email.utils.parsedate_to_datetime(header)
                wait = (when - datetime.now(when.tzinfo or UTC)).total_seconds()
            except (TypeError, ValueError):
                pass
    return min(max(wait, 0.0), _RATE_LIMIT_MAX_WAIT)


async def _with_retries[T](
    request: Callable[[], Awaitable[T]], retries: int = _RATE_LIMIT_RETRIES
) -> T:
    """429 alan istek (okuma ya da ZDR dizini) beklenip yeniden denenir; denemeler tükenirse
    hata yükselir ve çağıran belgenin devresini açar."""
    for attempt in range(retries):
        try:
            return await request()
        except httpx.HTTPStatusError as error:
            if error.response.status_code != httpx.codes.TOO_MANY_REQUESTS:
                raise
            await _sleep(_rate_limit_wait(error.response, attempt))
    return await request()


class CloudUnavailable(RuntimeError):
    """Bulut okuması alınamadı: ağ, HTTP hatası, süre, ZDR sağlayıcısı yok."""


@dataclass(frozen=True)
class CloudConfig:
    base_url: str
    api_key: str
    cache: Path
    reader_model: str
    figure_check_model: str
    third_model: str = ""
    """Veri satırında üçüncü okumanın modeli; boşsa bu okuma yapılmaz."""
    third_providers: tuple[str, ...] = ()
    """Üçüncü okuma modelinin izinli sağlayıcıları (ZDR dizininde de olmalı); boşsa hepsi."""
    transport: httpx.AsyncBaseTransport | None = None
    """Yalnız testler verir."""


_REQUEST_ERRORS = frozenset({400, 413, 415, 422})
"""İsteğin kendisine özgü hatalar (bozuk ya da çok büyük görüntü): belgenin devresini açmaz."""


def _rejected_request(error: Exception) -> bool:
    """Okuma isteği bu bloğa özgü bir 4xx ile reddedildi: yalnız o blok yedeğe düşer. Ağ
    hatası, zaman aşımı, 5xx, kimlik/yetki hataları ve denemeleri tükenmiş 429 devreyi açar."""
    return (
        isinstance(error, httpx.HTTPStatusError)
        and error.response.status_code in _REQUEST_ERRORS
        and error.request.url.path.endswith("/chat/completions")
    )


def _paced[T](request: Callable[[], T]) -> T:
    """Okuyucu modelinin istekleri sırayla ve aralıklı gider (`_MIN_REQUEST_GAP`)."""
    with _REQUEST_LOCK:
        _pause(max(_last_request[0] + _MIN_REQUEST_GAP - time.monotonic(), 0.0))
        try:
            return request()
        finally:
            _last_request[0] = time.monotonic()


def _cached_content(path: Path) -> str | None:
    """Önbellekteki cevap; dosya yoksa ya da bozuksa (yarım yazılmış, elle değişmiş) None:
    bozuk dosya yok sayılır, cevap yeniden istenir ve dosyanın üstüne yazılır."""
    try:
        content = json.loads(path.read_text(encoding="utf-8"))["content"]
    except (OSError, ValueError, KeyError, TypeError):
        return None
    return content if isinstance(content, str) else None


def _store(path: Path, model: str, content: str) -> None:
    """Önce geçici dosyaya yazılır: yarım kalan yazım önbellekte geçerli cevap sayılmaz."""
    path.parent.mkdir(parents=True, exist_ok=True)
    partial = path.with_suffix(".tmp")
    partial.write_text(json.dumps({"model": model, "content": content}), encoding="utf-8")
    partial.replace(path)


class CloudReader(Protocol):
    def __call__(self, image: Image.Image, ask: str = "") -> str: ...


def cloud_reader(
    config: CloudConfig,
    model: str,
    prompt: str,
    max_tokens: int,
    accept: Callable[[str], bool] | None = None,
    paced: bool = False,
    providers: Sequence[str] = (),
) -> CloudReader:
    """Bloğun kırpıntısını bulut modeli okur: buluta bütün sayfa değil blok gider, yalnız ZDR
    sağlayıcılarla (kural 4). Cevap diskte sha256(model + istem + görüntü) adıyla saklanır:
    aynı kırpıntı ikinci kez ödenmez. Okunamazsa `CloudUnavailable`; o modelin ilk hatasından
    sonra belgenin kalanında istek gitmez (`CLOUD_OUTAGE`, ZDR dizini de yeniden istenmez).

    accept: cevabın kullanılabilir olduğu denetimi (ör. şekil okumasında JSON). Kullanılamayan
    cevap önbelleğe yazılmaz ve bir kez yeniden istenir; yine kullanılamazsa olduğu gibi döner.
    Boş cevap da önbelleğe yazılmaz.

    paced: istekler sırayla, aralıklı gider ve 429'da daha uzun denenir (okuyucu modeli, tek
    ZDR sağlayıcısı); öbür modellerin çağrıları beklemez.

    providers: verilirse yalnız bu sağlayıcıların ZDR olanları kullanılır. ask: çağrıya özel
    istem eki (sorulan hücreler); önbellek anahtarına girer."""
    retries = _PACED_RETRIES if paced else _RATE_LIMIT_RETRIES
    chosen: list[tuple[tuple[str, ...], tuple[str, ...]]] = []
    own = CloudOutage()

    async def call(text: str, png: bytes) -> str:
        async with httpx.AsyncClient(transport=config.transport, timeout=_CLOUD_SECONDS) as http:
            if not chosen:
                index = await _with_retries(
                    lambda: fetch_zdr_index(http, config.base_url, config.api_key), retries
                )
                chosen.append(select_providers(model, providers, index))
            allowed, ignored = chosen[0]
            client = JsonModel(http, config.base_url, config.api_key, model, allowed, ignored)
            return await _with_retries(lambda: client.read_image(text, png, max_tokens), retries)

    def read(image: Image.Image, ask: str = "") -> str:
        buffer = io.BytesIO()
        image.save(buffer, format="PNG")
        png, text = buffer.getvalue(), prompt + ask
        key = hashlib.sha256(b"\0".join([model.encode(), text.encode(), png])).hexdigest()
        cached = config.cache / f"{key}.json"
        if (stored := _cached_content(cached)) is not None:
            return stored
        outage = CLOUD_OUTAGE.get() or own
        if model in outage.reasons:
            raise CloudUnavailable(f"{model}: {outage.reasons[model]}")
        for _ in range(1 if accept is None else 2):
            try:
                content = (
                    _paced(lambda: asyncio.run(call(text, png)))
                    if paced
                    else asyncio.run(call(text, png))
                )
            except Exception as error:  # okuma durmaz; çağıran yedeğe geçer ya da değeri gizler
                if _rejected_request(error):
                    logger.warning("Bulut bu bloğu reddetti; yalnız blok yedeğe düşer: %s", error)
                    outage.reject(cast(httpx.HTTPStatusError, error).response.status_code)
                else:
                    outage.reasons[model] = repr(error)[:200]
                    logger.warning(
                        "Bulut okuması alınamadı; belgenin kalanında istenmez: %s", error
                    )
                raise CloudUnavailable(f"{model}: {error!r}"[:300]) from error
            if content.strip() and (accept is None or accept(content)):
                _store(cached, model, content)
                break
        return content

    return read


def _outage() -> CloudOutage:
    """Belgenin bulut durumu; belge dışında (doğrudan çağrı) sayım bir yere yazılmaz."""
    return CLOUD_OUTAGE.get() or CloudOutage()


@dataclass(frozen=True)
class CloudReaders:
    """Bulut okuyucuları: `check` okuyucunun bloklarını ikinci kez okur; okuyucunun
    boş bıraktığı şekil bloklarını `figure_read` okur, `figure_check` denetler (ikisi de JSON).
    Sayfayı kaplayan blok da buluta gider."""

    check: SecondReader
    figure_read: SecondReader
    figure_check: SecondReader
    third: SecondReader | None = None
    """Kesirde üçüncü okuma: tablo bloğunu `check` istemiyle Gemma
    okur (`_third_reading`)."""
    cells: Callable[[Image.Image, str], str] | None = None
    """Veri satırında üçüncü okuma: tablo kırpıntısında yalnız sorulan hücreler
    (`CELLS_PROMPT` + hücre listesi; `_third_reading`)."""


TableMarks = dict[tuple[int, int], Mapping[int, list[str]]]
"""Tablo parçalarının satır düzeyindeki işaretleri ({(blok no, parça no): satır işaretleri});
okuyucunun kendi tablosu bloğun 0. parçasıdır."""


def _cloud_marks(
    data: Mapping[str, Any], image: Image.Image, second: SecondReader, cloud: CloudReaders
) -> tuple[dict[int, list[str]], TableMarks, dict[int, str]]:
    """İkinci okuma bulutta: her blok bugünkü gibi sayılır; tablo bloğu ayrıca satır satır
    (`row_mismatches`). Bulut okuması alınamayan blok `second` (Tesseract) ile yalnız blok
    düzeyinde sayılır: Tesseract'ın seyrek okuması satır vermez. Üçüncü dönen: kesirde üçüncü
    okumayla düzeltilen tablo blokları ({blok no: yeni içerik})."""
    marks: dict[int, list[str]] = {}
    tables: TableMarks = {}
    fixed: dict[int, str] = {}
    for block in data["parsing_res_list"]:
        content = _block_text(block)
        if not value_tokens(content):
            continue
        block_id, crop = int(block["block_id"]), _block_crop(data, image, block)
        try:
            text, rows = cloud.check(crop), True
        except CloudUnavailable:
            _outage().fallback_blocks += 1
            text, rows = second(crop), False
        if mismatched := count_mismatches(content, text):
            marks[block_id] = mismatched
        if rows and block.get("block_label") == "table":
            table = str(block.get("block_content") or "")
            other = text_rows(text)
            # Boş sözlük de yazılır: satırlar denetlendi, hepsi tuttu (başlık onayı buna bakar).
            checked = row_mismatches(html_rows(table), other)
            tables[(block_id, 0)] = checked
            read = partial(cloud.third, crop) if cloud.third is not None else None
            ask = partial(cloud.cells, crop) if cloud.cells is not None else None
            if better := _third_reading(table, other, checked, read, ask):
                fixed[block_id] = better
                tables[(block_id, 0)] = row_mismatches(html_rows(better), other)
                marks.pop(block_id, None)
                if again := count_mismatches(_block_text({**block, "block_content": better}), text):
                    marks[block_id] = again
    return marks, tables, fixed


_FRACTION_RE = re.compile(r"(?<![\w/])\d+/\d+(?![\w/])")  # tarih ve kod değil


def cell_answers(content: str) -> dict[str, str] | None:
    """Hücre okumasının JSON'u ({"1": "değer"}); JSON nesnesi yoksa None."""
    match = _JSON_OBJECT_RE.search(content)
    try:
        parsed = json.loads(match.group(0)) if match else None
    except json.JSONDecodeError:
        return None
    if not isinstance(parsed, dict):
        return None
    return {str(key): value for key, value in parsed.items() if isinstance(value, str)}


def _third_reading(
    table: str,
    other: list[list[str]],
    row_marks: RowMarks,
    read: Callable[[], str] | None,
    ask: Callable[[str], str] | None = None,
) -> str | None:
    """Üçüncü okuma, iki aşama; ikisi de yalnız hizası doğrulanan ve etiketi tabloda tek olan
    satırın, okuyucu ile ikinci okumanın uyuşmadığı hücresine bakar (etiketi birden çok geçen
    satır bağlanan eşinden emin olunamadığı için girmez: `_bind` ilk adayı alır).

    Kesirde (`read`, Gemma): kesirli hücre için tablo bir kez üçüncü okumaya gider.
    Üçüncü okumanın aynı hücresi ikinci okumanınkiyle birebir aynıysa hücre ikinci okumanın
    yazımıyla değişir; değilse hiçbir şey değişmez, değer bugünkü gibi gizli kalır. Karşılaştırma
    yalnız yazım biçimini eşitler (`canonical`: üst/alt simge ve kesir çizgisi türü, "³⁄₈" ile
    "³/₈" ve "3/8" aynı; boşluk tekleşir ama silinmez: "1 1/2" ≠ "11/2"); rakamlar ve eksi
    işareti birebir. Şekil bloklarındaki Qwen + Gemma ilkesi.

    Veri satırında (`ask`, 0067): hâlâ uyuşmayan hücreler tek istekte satır kodu ve sütun adıyla
    sorulur (`_asked_cells`). Üç okumanın ikisi aynıysa (aynı karşılaştırma) hücre çoğunluğun
    değerini taşır ve işaret konmaz: cevap ikinci okumayla aynıysa hücre ikinci okumanın
    yazımıyla değişir; okuyucuyla aynıysa hücre kalır ve `other`'daki eşi okuyucunun yazımını
    alır (`other` yerinde değişir: çağıran işaretleri onunla yeniden sayar). Çoğunluk yoksa ya da
    cevap alınamazsa hücre bugünkü gibi işaretli kalır.

    Döner: çağıranın işaretleri yeniden sayacağı tablo ya da None (hiçbir şey değişmedi)."""
    primary = html_rows(table)
    labels = Counter(_row_label(row) for row in primary)
    disputed = [
        (row, column)
        for row, match in row_marks.bound.items()
        if row in row_marks and labels[_row_label(primary[row])] == 1
        for column, (cell, second) in enumerate(zip(primary[row], other[match], strict=True))
        if count_mismatches(cell, second)
    ]
    result = table
    if read is not None:
        result, _ = _majority(
            table, other, row_marks, _fraction_answers(primary, other, row_marks, disputed, read)
        )
    confirmed = False
    if ask is not None and (left := _asked_cells(result, other, row_marks, disputed)):
        lines = [
            f'{number}. satır "{_row_label(primary[row])}", sütun "{canonical(primary[0][column])}"'
            for number, (row, column) in enumerate(left, start=1)
        ]
        try:
            replies = cell_answers(ask("\n" + "\n".join(lines))) or {}
        except CloudUnavailable as error:
            logger.warning("Veri satırında üçüncü okuma alınamadı; değerler gizli kalır: %s", error)
            replies = {}
        answers = {cell: replies.get(str(number), "") for number, cell in enumerate(left, start=1)}
        result, confirmed = _majority(result, other, row_marks, answers, primary)
    return result if result != table or confirmed else None


def _fraction_answers(
    primary: Sequence[Sequence[str]],
    other: Sequence[Sequence[str]],
    row_marks: RowMarks,
    disputed: Sequence[tuple[int, int]],
    read: Callable[[], str],
) -> dict[tuple[int, int], str]:
    """Kesirde üçüncü okumanın (tam tablo) uyuşmayan kesirli hücrelerdeki değerleri."""
    wanted = [
        (row, column)
        for row, column in disputed
        if _FRACTION_RE.search(
            canonical(f"{primary[row][column]} {other[row_marks.bound[row]][column]}")
        )
    ]
    if not wanted:
        return {}
    try:
        third_rows = text_rows(read())
    except CloudUnavailable as error:
        logger.warning("Kesirde üçüncü okuma alınamadı; değerler gizli kalır: %s", error)
        return {}
    third_bound = row_mismatches(primary, third_rows).bound
    return {
        (row, column): third_rows[third_bound[row]][column]
        for row, column in wanted
        if row in third_bound
    }


def _majority(
    table: str,
    other: list[list[str]],
    row_marks: RowMarks,
    answers: Mapping[tuple[int, int], str],
    primary: Sequence[Sequence[str]] | None = None,
) -> tuple[str, bool]:
    """Üçüncü okumanın değeri ikinci okumanınkiyle aynıysa hücre ikinci okumanın yazımıyla
    değişir. primary verilirse (veri satırı aşaması) okuyucununkiyle aynı olan değer de çoğunluktur:
    hücre kalır, `other`'daki eşi okuyucunun yazımını alır. Döner: tablo ve `other` değişti mi."""
    spans, confirmed = html_spans(table), False
    for (row, column), third in answers.items():
        match = row_marks.bound[row]
        second = other[match][column]
        cell = next((k for k, (start, _, _) in enumerate(spans[row]) if start == column), None)
        if cell is None or not third.strip():
            continue
        if not second.strip():
            continue  # ikinci okuma hücreyi boş gördü: hiza şüpheli, çoğunluk aranmaz
        if canonical(second) == canonical(third):
            table = _replace_cell(table, row, cell, second)
        elif primary is not None and canonical(primary[row][column]) == canonical(third):
            other[match][column] = primary[row][column]
            confirmed = True
    return table, confirmed


def _asked_cells(
    table: str,
    other: Sequence[Sequence[str]],
    row_marks: RowMarks,
    disputed: Sequence[tuple[int, int]],
) -> list[tuple[int, int]]:
    """Veri satırında üçüncü okumaya sorulacak hücreler: kesir aşamasından sonra hâlâ uyuşmayan
    hücrelerden, soruda tek anlamlı tarif edilebilenler (satır kodu + sütun adı).

    Sütun adı ilk satırdır: yapıdan başlık olmalı, birleşik hücre taşımamalı (çok katlı başlıkta
    üst katın adı birden çok sütunu kaplar) ve ikinci okumadaki eşiyle hücre hücre aynı olmalı
    (`_header_name`: harf büyüklüğü, boşluk ve sondaki ":" dışında; işaret korunur); yoksa hiçbir
    hücre sorulmaz. Adı boş ya da ilk satırda tekrar eden sütun sorulmaz (iki "Acc": üçüncü
    okuma komşu sütunu okuyup kaymayı onaylardı).

    Satır kodu boş olan ya da kod hücresi iki okumada uyuşmayan satır sorulmaz: soru satırı
    okuyucunun yazdığı kodla tarif eder, cevap o okumayı yankılayabilir. Başlık satırları
    sorulmaz: veri satırı, ilk sütunu dışında sayısal hücresi olan satırdır."""
    rows, match = html_rows(table), row_marks.bound.get(0)
    canon = [[canonical(text) for text in row] for row in rows]
    if len(rows) < 2 or match is None or 0 in row_marks or 0 in row_marks.signed:
        return []
    if any(end - start != 1 or down != 1 for start, end, down in html_spans(table)[0]):
        return []
    if not _first_row_is_header(canon) or any(
        _header_name(name) != _header_name(second)
        for name, second in zip(rows[0], other[match], strict=True)
    ):
        return []
    names = Counter(_header_name(name) for name in rows[0])
    unsure = {
        row
        for row in {row for row, _ in disputed}
        if not _row_label(rows[row])
        or (row, rows[row].index(_row_label(rows[row]))) in set(disputed)
    }
    return [
        (row, column)
        for row, column in disputed
        if row > 0
        and row not in unsure
        and names[_header_name(rows[0][column])] == 1
        and _header_name(rows[0][column])
        and any(_numeric_cell(cell) for cell in rows[row][1:])
        and count_mismatches(rows[row][column], other[row_marks.bound[row]][column])
    ]


_ROW_RE = re.compile(r"<tr\b.*?</tr>", re.S | re.I)
_CELL_RE = re.compile(r"(<t[dh]\b[^>]*>)(.*?)(</t[dh]>)", re.S | re.I)


def _replace_cell(table: str, row: int, cell: int, value: str) -> str:
    """HTML tablonun `row`. satırındaki `cell`. gerçek hücresinin metni (yer tutucular yok)."""
    rows = list(_ROW_RE.finditer(table))
    cells = list(_CELL_RE.finditer(rows[row].group(0))) if row < len(rows) else []
    if cell >= len(cells):
        return table
    start = rows[row].start() + cells[cell].start(2)
    end = rows[row].start() + cells[cell].end(2)
    return table[:start] + html.escape(value) + table[end:]


_FIGURE_LABELS = frozenset({"image", "chart", "figure", "seal", "header_image", "footer_image"})
FigurePart = tuple[str, str]
"""Şekil okumasının bir parçası, okuyucunun blok biçiminde: ("text", satır) ya da
("table", HTML tablo)."""
_JSON_OBJECT_RE = re.compile(r"\{.*\}", re.DOTALL)


def figure_parts(content: str) -> list[FigurePart] | None:
    """Şekil okumasının JSON'u parçalara: her satır bir metin, her tablo bir HTML tablo. JSON
    nesnesi yoksa None."""
    match = _JSON_OBJECT_RE.search(content)
    try:
        parsed = json.loads(match.group(0)) if match else None
    except json.JSONDecodeError:
        parsed = None
    if not isinstance(parsed, dict):
        return None
    lines, tables = parsed.get("lines"), parsed.get("tables")
    parts = [
        ("text", str(line))
        for line in (lines if isinstance(lines, list) else [])
        if str(line).strip()
    ]
    for table in tables if isinstance(tables, list) else []:
        rows = table.get("rows") if isinstance(table, dict) else table
        cells = [
            [html.escape(str(cell)) for cell in (row if isinstance(row, list) else [row])]
            for row in (rows if isinstance(rows, list) else [])
        ]
        body = "".join(
            "<tr>" + "".join(f"<td>{cell}</td>" for cell in row) + "</tr>"
            for row in cells
            if any(cell.strip() for cell in row)
        )
        if body:
            parts.append(("table", f"<table>{body}</table>"))
    return parts


def _parts_text(parts: Sequence[FigurePart]) -> str:
    return " ".join(
        _block_text({"block_label": label, "block_content": content}) for label, content in parts
    )


def read_figures(
    data: Mapping[str, Any], image: Image.Image, readers: CloudReaders
) -> tuple[dict[int, list[FigurePart]], dict[int, list[str]], TableMarks]:
    """Okuyucunun içeriğini boş bıraktığı şekil blokları ({blok numarası: parçalar}),
    denetimde geçiş sayısı tutmayan değerleri ve tablo parçalarının satır işaretleri. Değer iki
    okumada sayısı tutarsa (tabloda: aynı etiketli satırda) gösterilir; denetim okuması
    alınamazsa bloğun bütün değerleri belirsizdir (denetlenmeden gösterilmez)."""
    figures: dict[int, list[FigurePart]] = {}
    marks: dict[int, list[str]] = {}
    tables: TableMarks = {}
    for block in data["parsing_res_list"]:
        if block.get("block_label") not in _FIGURE_LABELS or _block_text(block).strip():
            continue
        crop = _block_crop(data, image, block)
        if _is_blank(crop):
            continue
        try:
            parts = figure_parts(readers.figure_read(crop))
        except CloudUnavailable as error:
            logger.warning("Şekil bloğu okunamadı; atlanır: %s", error)
            _outage().skipped_figures += 1
            continue
        if not parts:
            continue
        block_id = int(block["block_id"])
        figures[block_id] = parts
        primary = _parts_text(parts)
        if not value_tokens(primary):
            continue  # gizlenecek değer yok; denetim okumasına gerek yok
        try:
            other = readers.figure_check(crop)
        except CloudUnavailable as error:
            logger.warning("Şekil bloğu denetlenemedi; değerleri gizlenir: %s", error)
            _outage().unchecked_figures += 1
            marks[block_id] = sorted(set(value_tokens(primary)))
            continue
        checked = figure_parts(other)
        mismatched = count_mismatches(primary, other if checked is None else _parts_text(checked))
        if mismatched:
            marks[block_id] = mismatched
        for index, rows in _figure_rows(parts, other, checked).items():
            tables[(block_id, index)] = rows
    return figures, marks, tables


def _figure_rows(
    parts: Sequence[FigurePart], other: str, checked: Sequence[FigurePart] | None
) -> dict[int, RowMarks]:
    """Şeklin her tablo parçası denetim okumasının satırlarıyla satır satır sayılır: denetimin
    tablolarının satırları ve "|" ile ayrılmış metin satırları ({parça no: satır işaretleri})."""
    other_rows = (
        text_rows(other)
        if checked is None
        else [
            row
            for label, content in checked
            for row in (html_rows(content) if label == "table" else text_rows(content))
        ]
    )
    found = {}
    for index, (label, content) in enumerate(parts):
        if label == "table" and (rows := row_mismatches(html_rows(content), other_rows)):
            found[index] = rows
    return found


# --- Bloklardan öğelere ---


def _uncertain(text: str, tokens: Sequence[str]) -> tuple[str, ...]:
    """Metinde geçen işaretler; hücre işareti ("-3 1/8") metinde bütün olarak geçmelidir."""
    present, joined = set(_words(text)), f" {' '.join(_words(text))} "
    return tuple(
        token for token in tokens if token in present or (" " in token and f" {token} " in joined)
    )


_DIGIT_RE = re.compile(r"\d")


_SERIES_RE = re.compile(r"^([^\W\d_][^\d]*?)\s*(\d+)")
_MIN_SERIES = 3


def _series_cells(header: Sequence[str]) -> set[int]:
    """(c) Sayı dizisi başlığı: aynı sözcükle başlayıp ardışık sayıyla süren en az üç hücre
    ("LEVEL 0 (NEW)", "LEVEL 1", "LEVEL 2"). Rakamı sütunun adıdır, değer değildir."""
    groups: dict[str, list[tuple[int, int]]] = {}
    for column, cell in enumerate(header):
        if match := _SERIES_RE.match(cell.strip()):
            key = match.group(1).casefold().strip()
            groups.setdefault(key, []).append((int(match.group(2)), column))
    series: set[int] = set()
    for members in groups.values():
        numbers = sorted(number for number, _ in members)
        if len(members) >= _MIN_SERIES and numbers == list(
            range(numbers[0], numbers[0] + len(numbers))
        ):
            series |= {column for _, column in members}
    return series


def _first_row_is_header(rows: Sequence[Sequence[str]], series: bool = False) -> bool:
    """Okuyucu başlık hücresini işaretlemez (HTML'de yalnız <td> var); karar tablonun yapısından
    verilir. Başlık kanıtı: bir sütunda ilk hücrede rakam yok, altındaki dolu hücrelerin en az
    yarısında var (etiketin altında değerler). Karşı kanıt: ilk hücrede rakam var, altındakilerin
    çoğunda yok (ilk hücre kendisi bir değer). Form gibi tablolarda (etiket ile değeri aynı
    satırda yan yana) kanıt çıkmaz ya da karşı kanıt çıkar: ilk satır başlık değildir."""
    evidence = counter = False
    named = _series_cells(rows[0]) if series else set()
    for column in range(max((len(row) for row in rows), default=0)):
        head = rows[0][column] if column < len(rows[0]) else ""
        body = [row[column] for row in rows[1:] if column < len(row) and row[column].strip()]
        if not head.strip() or not body:
            continue
        numeric = sum(bool(_DIGIT_RE.search(cell)) for cell in body) * 2 >= len(body)
        if _DIGIT_RE.search(head) and column not in named:
            counter = counter or not numeric
        else:
            evidence = evidence or numeric
    return evidence and not counter


def _aligned(
    rows: Sequence[Sequence[str]], spans: Sequence[Sequence[tuple[int, int, int]]], header: int
) -> bool:
    """Başlık hücreleriyle değer sütunlarının hizası doğrulanabilir mi. Başlık satırının ilk
    sütunu boşken gövdenin ilk sütununda birleşik (rowspan) grup hücresi varsa okuyucu başlığı
    bir sütun kaydırmış olabilir (RL s.25: ok bandı ve seviyeler etiket sütununun üstünde); hiza
    doğrulanamaz, tablo başlıksız yazılır (güvenli yön)."""
    if rows[header] and rows[header][0].strip():
        return True
    return not any(start == 0 and down > 1 for row in spans[header + 1 :] for start, _, down in row)


_HEADER_ROWS = 3
"""(b) İlk satır başlık değilse başlık ilk üç satırda aranır."""


def _later_header(
    rows: Sequence[Sequence[str]],
    spans: Sequence[Sequence[tuple[int, int, int]]],
    row_marks: Mapping[int, Sequence[str]] | None,
) -> tuple[int, int] | None:
    """(b) İlk satır tek başına başlık değilse başlık ilk üç satırda aranır: üstte bant ya da
    başlık yazısı olabilir (bu satırlar başlıksız yazılır); başlık birden çok satır kaplayabilir
    (birleşik hücrenin rowspan'i kadar, 6013448 s.10: "LG 1 … > Target"). Aday, birleşik başlıkla
    gövde aynı sayıda hücre taşıyorsa, yapıdan başlıksa ve hizası doğrulanabiliyorsa kabul edilir.
    (d) Rakamlı başlık hücresi ikinci okumada birebir eşlenmeli: başlık satırları satır
    denetiminden işaretsiz geçmiş olmalı (denetim yapılmadıysa rakamlı aday kabul edilmez)."""
    for first in range(min(_HEADER_ROWS, len(rows) - 1)):
        height = max((down for _, _, down in spans[first]), default=1)
        last = first + max(height, 1)
        if (
            (first, last) == (0, 1)
            or last > _HEADER_ROWS
            or last >= len(rows)
            or not _bands(rows[:first])
            or _spans_past(spans, first, last)
        ):
            continue
        if _header_holds(rows, spans, first, last) and _confirmed(rows, first, last, row_marks):
            return first, last
    return None


def _header_holds(
    rows: Sequence[Sequence[str]],
    spans: Sequence[Sequence[tuple[int, int, int]]],
    first: int,
    last: int,
) -> bool:
    """Birleşik başlık (`first`–`last` satırları) gövdeye uyuyor mu: hücre sayısı tutuyor, değer
    sütunlarının adları ayrı, yapıdan başlık kanıtı var, hiza doğrulanıyor (b ve ızgara)."""
    header, body = _combined_header(rows, spans, first, last), rows[last:]
    return (
        header_fits(header, body)
        and not _repeated_names(header, body)
        and _first_row_is_header([header, *body], series=True)
        and _aligned([header, *body], [[], *spans[last:]], 0)
    )


_MIN_GRID_LEVELS = 2


def _grid_header(
    rows: Sequence[Sequence[str]],
    spans: Sequence[Sequence[tuple[int, int, int]]],
    row_marks: Mapping[int, Sequence[str]] | None,
) -> int | None:
    """Çok katlı başlık: ilk sayısal satırdan (ilk sütun dışında sayısal hücre) önceki satırlar
    başlığın katlarıdır; her değer bütün katların adıyla yazılır ("All Brands > Workmanship AQL
    2.5 > Acc: 8"; RL s.76, 77). Izgara tutarlı olmalı: bütün satırlar aynı genişlikte, başlık
    gövdeye uyuyor, üst katlarda birleşik hücre var, yapıdan başlık kanıtı var, değer
    sütunlarının adları ayrı, hiza doğrulanıyor, başlık hücresi gövdeye inmiyor ve rakamlı
    başlık ikinci okumada işaretsiz (d). Tutmazsa None: tablo bugünkü
    yoldan yazılır. Kapak formunun ilk satırları değer taşıdığı için iki kat çıkmaz."""
    depth = next(
        (index for index, row in enumerate(rows) if any(_numeric_cell(c) for c in row[1:])), None
    )
    if depth is None or depth < _MIN_GRID_LEVELS or len({len(row) for row in rows}) != 1:
        return None
    # Gerçek çok katlı başlıkta üst katlar birleşik hücre taşır; yoksa metinli veri satırları
    # başlığa yutulurdu ("Color | OK" satırı kaybolur, "250 g" "OK" adını alır).
    merged = any(end - start > 1 for row in spans[: depth - 1] for start, end, _ in row)
    fits = (
        merged
        and _header_holds(rows, spans, 0, depth)
        and not _spans_past(spans, 0, depth)
        and (
            _confirmed(rows, 0, depth, row_marks)
            or _headers_aligned(
                rows, spans, depth, row_marks.second if isinstance(row_marks, RowMarks) else ()
            )
        )
    )
    return depth if fits else None


def _headers_aligned(
    rows: Sequence[Sequence[str]],
    spans: Sequence[Sequence[tuple[int, int, int]]],
    depth: int,
    second: Sequence[Sequence[str]],
) -> bool:
    """(d) Izgara başlığının katları ikinci okumada sütun hizasıyla eşleşiyor mu: satır sırası
    önemsiz (RL s.76: "Lot Size" bir okumada üst, öbüründe alt katta). Öbür okumanın her dolu
    başlık hücresi, birincide o sütunu kaplayan bir başlık hücresiyle aynıdır; birincinin her
    başlık hücresi öbüründe kendi sütun aralığında geçer. Karşılaştırma yalnız harf büyüklüğü,
    boşluk ve sondaki ":" dışında birebir (`_header_name`): "Tol (+)" ile "Tol (-)", "2.5" ile
    "25" ayrıdır. Kesin değilse False: tablo başlıksız kalır."""
    head = _second_header(second, len(rows[0]))
    if head is None:
        return False
    names = [
        (start, end, name)
        for index in range(depth)
        for start, end, _ in spans[index]
        if (name := _header_name(rows[index][start]))
    ]
    seen = {(column, _header_name(cell)) for row in head for column, cell in enumerate(row)}
    seen = {(column, name) for column, name in seen if name}
    covered = all(any(s <= column < e and n == name for s, e, n in names) for column, name in seen)
    return covered and all(
        any((column, name) in seen for column in range(start, end)) for start, end, name in names
    )


def _header_name(cell: str) -> str:
    """Başlık adının karşılaştırma biçimi: harf büyüklüğü, boşluk ve sondaki ":" yok sayılır
    ("AQL1.0" ile "AQL 1.0" aynı); işaret, nokta ve kesir çizgisi korunur."""
    return "".join(canonical(cell).casefold().split()).rstrip(":")


def _second_header(second: Sequence[Sequence[str]], width: int) -> list[list[str]] | None:
    """İkinci okumanın başlık satırları: ilk sayısal satırından öncekiler, birinci okumanın
    genişliğinde (sondaki fazla boş hücreler atılır). Başlık yoksa ya da genişlik tutmazsa None."""
    depth = next((i for i, row in enumerate(second) if any(_numeric_cell(c) for c in row[1:])), 0)
    head = second[:depth]
    if not head or any(len(row) < width or any(c.strip() for c in row[width:]) for row in head):
        return None
    return [list(row[:width]) for row in head]


def _side_by_side(header: Sequence[str]) -> list[tuple[int, int]]:
    """Yan yana tablolar: ilk sütunun en alt başlık adı ("Lot Size") başka bir sütunda da en alt
    ad olarak geçiyorsa okuyucu iki tabloyu tek tablo okumuştur (RL s.77: Luxury ve IQC
    tablolarının ayrı "Lot Size" sütunları). Satır o sütunlarda bölünür; her parça kendi
    etiketiyle yazılır, bir satır iki ayrı lot aralığının değerlerini taşımaz."""
    label = header[0].split(" > ")[-1].strip() if header else ""
    starts = [0] + [
        column
        for column in range(1, len(header))
        if label and header[column].split(" > ")[-1].strip() == label
    ]
    return list(zip(starts, [*starts[1:], len(header)], strict=True))


def _spans_past(spans: Sequence[Sequence[tuple[int, int, int]]], first: int, last: int) -> bool:
    """Başlık satırlarındaki bir hücre başlığın altına iniyorsa başlık daha çok katlıdır; kesilen
    başlıkta alt katın adları eksik kalır (tolerans ölçü sütununun adını alır)."""
    return any(index + down > last for index in range(first, last) for _, _, down in spans[index])


def _repeated_names(header: Sequence[str], body: Sequence[Sequence[str]]) -> bool:
    """Altında değer olan iki sütun aynı adı taşıyorsa birleşik başlık sütunları ayırmıyor."""
    named = [
        name
        for column, name in enumerate(header)
        if name and any(column < len(row) and row[column].strip() for row in body)
    ]
    return len(named) != len(set(named))


def _bands(rows: Sequence[Sequence[str]]) -> bool:
    """Başlığın üstünde kalan satırlar bant ya da başlık yazısıdır: rakam taşımaz ve en çok bir
    dolu hücresi vardır. İki dolu hücreli satır başlığın üst katı olabilir ("POM | LG A"); rakamlı
    satır bir veri satırıdır (form tablosunun ilk satırı: "Style # | 6013448 | …"). Altındaki
    satır başlık sayılmaz."""
    return all(
        not any(_DIGIT_RE.search(cell) for cell in row)
        and sum(1 for cell in row if cell.strip()) <= 1
        for row in rows
    )


def _combined_header(
    rows: Sequence[Sequence[str]],
    spans: Sequence[Sequence[tuple[int, int, int]]],
    first: int,
    last: int,
) -> list[str]:
    """Başlık satırlarının sütun sütun birleşimi: birleşik hücre kapladığı her sütunun adıdır,
    üst üste adlar " > " ile ("6013448 - FW27 - … - LG 1 - JADECA > Target")."""
    names: list[list[str]] = [[] for _ in range(max(len(row) for row in rows))]
    for index in range(first, last):
        for start, end, _ in spans[index]:
            text = rows[index][start]
            for column in range(start, end):
                if text and text not in names[column]:
                    names[column].append(text)
    return [" > ".join(parts) for parts in names]


def _confirmed(
    rows: Sequence[Sequence[str]],
    first: int,
    last: int,
    row_marks: Mapping[int, Sequence[str]] | None,
) -> bool:
    """Başlık satırları ikinci okumayla onaylı mı: işareti çelişen satır hiçbir zaman
    (ters "Tol (+)" / "Tol (-)"); rakamsız başlık onaylı; rakamlı başlık işaretsizse."""
    if any(index in _signed(row_marks) for index in range(first, last)):
        return False
    if not any(_DIGIT_RE.search(cell) for row in rows[first:last] for cell in row):
        return True
    return row_marks is not None and not any(index in row_marks for index in range(first, last))


def _grouped(
    rows: Sequence[Sequence[str]],
    has_header: bool,
    origins: Sequence[Sequence[int]],
    labels: AbstractSet[int] = frozenset(),
) -> list[TableRow]:
    """Satırlar "Başlık: değer" satırlarına; kaynak satır numaraları tablodaki asıl satırlardır.

    (g) Tabloyu tek hücreyle kaplayan ara satır ("↳ Tall") gerçek genişliğiyle kurulur: altındaki
    satırların bağlamı olur (`group_table_rows`). Aynı etiketli satırlardan hemen sonra gelen ara
    satır hangi varyanta ait belli değildir (6013448 s.11: SL095, SL095, "↳ Tall"); bağlam olmaz,
    satır olarak kalır."""
    cells = [
        TableCell(
            r, r + 1, c, len(row) if r in labels else c + 1, text, header=has_header and r == 0
        )
        for r, row in enumerate(rows)
        for c, text in enumerate(row)
        if not (r in labels and c > 0)
    ]
    return [
        replace(row, sources=tuple(sorted({o for r in row.sources for o in origins[r]})))
        for row in group_table_rows(cells, infer_header=False)
    ]


_MIN_LABEL_SHARE = 0.8


def _label_rows(
    rows: Sequence[Sequence[str]], spans: Sequence[Sequence[tuple[int, int, int]]]
) -> set[int]:
    """(g) Tek hücresi tablonun en az %80'ini kaplayan satırlar (okuyucunun colspan'i); önündeki
    iki satırın etiketi aynıysa ara satır o varyantların hangisine ait belli değildir, alınmaz."""
    found = set()
    for index, row_spans in enumerate(spans):
        width = len(rows[index]) if index < len(rows) else 0
        if len(row_spans) != 1 or width < 2 or not rows[index][row_spans[0][0]].strip():
            continue
        start, end, _ = row_spans[0]
        if start != 0 or end - start < _MIN_LABEL_SHARE * width:
            continue
        if not any(len(spans[below]) > 1 for below in range(index + 1, len(spans))):
            continue  # altında değer satırı yok: tablonun notu ya da sonraki sayfanın başı
        labels = [_row_label(rows[i]) for i in (index - 1, index - 2) if i >= 0]
        if not (len(labels) == 2 and labels[0] and labels[0] == labels[1]):
            found.add(index)
    return found


def _row_label(row: Sequence[str]) -> str:
    """Satırın etiketi: ilk sayısal olmayan dolu hücre (sıra numarası atlanır)."""
    return next((cell for cell in row if cell.strip() and not NUMERIC_TEXT_RE.match(cell)), "")


def _table_elements(
    content: str,
    location: SourceLocation,
    tokens: Sequence[str],
    row_marks: Mapping[int, Sequence[str]] | None = None,
) -> list[Element]:
    """row_marks: satır düzeyindeki işaretler (kaynak satır no); satırın değerleri yalnız kendi
    satırında belirsizdir. Satıra dönüşmeyen kaynak satırın (başlık, etiket, not) sayı ve kod
    işaretleri bütün tabloya uygulanır: o metin her satırın başlığında ya da bağlamında geçer.
    Eşi olmayan böyle bir satırın sayısız sözcükleri tabloya yayılmaz: sütun adı her satırda
    geçtiği için doğru eşleşen satırları da gizlerdi.

    Başlıklı tabloda satır "Başlık: değer" biçimindedir; başlıksız tabloda (form, tek satır)
    satır okunduğu gibi kalır: hücreler sırayla, ilk satır da bir satırdır, aradaki boş hücre
    yerini korur. Başlık satırının hücre sayısı bir veri satırınınkinden farklıysa tablo da
    başlıksız yazılır: okuyucu bir hücreyi düşürdüyse başlıklar bir sütun kayar ve değer yanlış
    sütunun adını alır (fotoğrafta "S: Bel | M: 38,0"; doğrusu S 38,0). İkinci okuma bunu
    yakalamaz, sayılar doğrudur."""
    rows = [[canonical(text) for text in row] for row in html_rows(content)]
    spans = html_spans(content)
    structural = len(rows) > 1 and _first_row_is_header(rows)
    grid = _grid_header(rows, spans, row_marks)
    has_header = (
        grid is None
        and len(rows) > 1
        and header_fits(rows[0], rows[1:])
        and structural
        and _aligned(rows, spans, 0)
        and 0 not in _signed(row_marks)
        # Birleşik hücresi alttaki satıra inen ilk satır başlığın yalnız üst katıdır (b).
        and all(down == 1 for _, _, down in spans[0])
    )
    own = [[canonical(text) for text in row] for row in html_rows(content, merged_down=False)]
    if grid is not None:
        found: tuple[int, int] | None = (0, grid)
    else:
        found = None if has_header else _later_header(rows, spans, row_marks)
    if found is not None:
        first, last = found
        header = _combined_header(rows, spans, first, last)
        parts = _side_by_side(header) if grid is not None else [(0, len(header))]
        grouped = [
            *_grouped(
                [with_empty_cells_marked(row) for row in own[:first]],
                False,
                [[r] for r in range(first)],
            ),
            *(
                row
                for start, end in parts
                for row in _grouped(
                    [header[start:end], *(r[start:end] for r in rows[last:])],
                    True,
                    [range(first, last), *([r] for r in range(last, len(rows)))],
                    {r - last + 1 for r in _label_rows(rows, spans) if r >= last},
                )
            ),
        ]
    elif has_header:
        grouped = _grouped(
            rows, True, [[r] for r in range(len(rows))], _label_rows(rows, spans) - {0}
        )
    else:
        grouped = _grouped(
            [with_empty_cells_marked(row) for row in own], False, [[r] for r in range(len(rows))]
        )
    by_row = row_marks or {}
    covered = {source for row in grouped for source in row.sources}
    header_marks = (t for r, marks in by_row.items() if r not in covered for t in marks)
    # Satırları denetlenen tabloda bloğun sayımı satırlara taşınmaz: her satır kendi
    # eşiyle sayıldı; bloktaki "3/4" farkı bütün satırların "3/4"ünü gizliyordu (3. soru).
    # Etiketi tabloda tekrar eden satır hangi varyanta ait olduğunu taşımaz (6013448 s.11: iki
    # "SL095", biri "↳ Tall"); bu satırlar bloğun sayımını bugünkü gibi alır.
    labels = Counter(_row_label(row) for row in rows)
    ambiguous = {r for r, row in enumerate(rows) if labels[_row_label(row)] > 1 and _row_label(row)}
    header_tokens = [t for t in header_marks if value_tokens(t)]

    def shared(sources: Sequence[int]) -> list[str]:
        block = row_marks is None or any(source in ambiguous for source in sources)
        return [*(tokens if block else ()), *header_tokens]

    return [
        Element(
            ElementKind.TABLE_ROW,
            row.text,
            location,
            from_ocr=True,
            # Bölüm etiketi ve tablo notu satırın bağlamına girer; değerleri de satıra bağlanır.
            ocr_uncertain=_uncertain(
                f"{row.text} {row.context}",
                list(
                    dict.fromkeys(
                        [*shared(row.sources), *(t for r in row.sources for t in by_row.get(r, ()))]
                    )
                ),
            ),
            context=row.context,
        )
        for row in grouped
    ]


def page_elements(
    data: Mapping[str, Any],
    page: int,
    page_size: tuple[float, float],
    marks: Mapping[int, Sequence[str]],
    region: Box | None = None,
    figures: Mapping[int, Sequence[FigurePart]] | None = None,
    tables: TableMarks | None = None,
) -> list[Element]:
    """tables: tablo parçalarının satır düzeyindeki işaretleri (`_cloud_marks`, `read_figures`).

    Okuyucunun sayfa sonucu, okuma sırasıyla öğelere çevrilir. Metin karşılaştırılan yazımla
    yazılır ("14⅞" → "14 7/8"): belirsiz değerler cevap denetiminde aynı yazımla aranır.
    Tabloda hücre konumu yoktur; satırın kaynağı tablonun kutusudur. region: okunan görüntü
    sayfanın bir bölgesiyse (gömülü görsel) kutular o bölgeden sayfaya taşınır; görseldeki başlık
    bölüm açmaz, metin olarak kalır (altındaki dijital metin görselin başlığına bağlanmasın).
    figures: okuyucunun boş bıraktığı şekil bloklarının bulut okuması (`read_figures`); şeklin
    her satırı ve tablosu bloğun yerinde ayrı öğedir."""
    page_width, page_height = page_size
    left0, top0 = (region.left, region.top) if region else (0.0, 0.0)
    width = region.right - region.left if region else page_width
    height = region.bottom - region.top if region else page_height
    scale_x = width / float(data.get("width") or width)
    scale_y = height / float(data.get("height") or height)
    elements: list[Element] = []
    for block in data["parsing_res_list"]:
        block_id = int(block.get("block_id", -1))
        content = str(block.get("block_content") or "")
        parts: Sequence[FigurePart] = (
            [(str(block.get("block_label")), content)]
            if content.strip()
            else (figures or {}).get(block_id, ())
        )
        if not parts:
            continue
        left, top, right, bottom = block["block_bbox"]
        box = Box(
            page=page,
            left=left0 + left * scale_x,
            top=top0 + top * scale_y,
            right=left0 + right * scale_x,
            bottom=top0 + bottom * scale_y,
            page_width=page_width,
            page_height=page_height,
        )
        location = SourceLocation(page=page, boxes=(box,))
        tokens = marks.get(block_id, ())
        if not content.strip():
            # (e) Şekil bloğunun metin satırları tek öğedir: çubukların sayıları ve adları aynı
            # parçada kalır (Bold s.6). Şekil tabloları satır denetimiyle ayrı kalır.
            lines = [canonical(part) for label, part in parts if label != "table"]
            if lines:
                text = "\n".join(lines)
                elements.append(
                    Element(
                        ElementKind.TEXT,
                        text,
                        location,
                        from_ocr=True,
                        ocr_uncertain=_uncertain(text, tokens),
                    )
                )
            parts = [(label, part) if label == "table" else ("", "") for label, part in parts]
        for index, (label, part) in enumerate(parts):
            if not label:
                continue
            if label == "table":
                rows = (tables or {}).get((block_id, index))
                elements += _table_elements(part, location, tokens, rows)
                continue
            text = canonical(part)
            heading = region is None and label in _HEADING_LABELS
            element = Element(
                ElementKind.HEADING if heading else ElementKind.TEXT,
                text,
                location,
                from_ocr=True,
                ocr_uncertain=_uncertain(text, tokens),
            )
            elements.append(element)
            # Değer taşıyan başlık metin olarak da kalır (docling yolundaki kural).
            if heading and carries_value(text):
                elements.append(replace(element, kind=ElementKind.TEXT))
    return elements


# --- Okuyucu ---


@dataclass(frozen=True)
class ReaderConfig:
    backend: str
    url: str | None = None


def _on_local_network(url: str) -> bool:
    """Bu makine ya da yerel ağ: localhost, ".local" adı ya da özel/yerel IP adresi."""
    host = urlsplit(url).hostname or ""
    if host == "localhost" or host.endswith(".local"):
        return True
    try:
        address = ipaddress.ip_address(host)
    except ValueError:
        return False
    return address.is_private or address.is_loopback or address.is_link_local


def parse_reader_setting(value: str | None) -> ReaderConfig | None:
    """`VA_PAGE_READER`: "local" (model bu süreçte; GPU varsa onu, yoksa işlemciyi kullanır) ya
    da "<arka uç>@<adres>" (ör. "mlx-vlm-server@http://localhost:8111/"). Boşsa okuyucu yoktur."""
    if value is None or not value.strip():
        return None
    backend, _, url = value.strip().partition("@")
    if backend == LOCAL_BACKEND and not url:
        return ReaderConfig(LOCAL_BACKEND)
    if not backend or backend == LOCAL_BACKEND or not url.startswith(("http://", "https://")):
        raise ValueError(
            f'VA_PAGE_READER "local" ya da "<arka uç>@http://adres/" biçiminde olmalı: {value!r}'
        )
    if not _on_local_network(url):
        # Okuyucuya bütün sayfa görüntüsü gider; ZDR denetimi yok (kural 4).
        raise ValueError(
            f"VA_PAGE_READER sunucusu bu makinede ya da yerel ağda olmalı "
            f"(localhost, .local adı ya da özel IP): {url!r}"
        )
    return ReaderConfig(backend, url)


def _result_data(result: Any) -> dict[str, Any]:
    data = result.json
    inner = data.get("res", data)
    if not isinstance(inner, dict) or "parsing_res_list" not in inner:
        raise ReaderUnavailable(UNREACHABLE)
    return inner


class PaddleVlReader:
    """PaddleOCR-VL'nin resmi akışı. Model ve sunucu bağlantısı ilk sayfada kurulur.

    cache: ham çıktı diskte sha256(model + akış sürümü + arka uç + görüntü) adıyla saklanır
    (bulut okumalarıyla aynı yol): kural değişince yeniden işlemede okuyucu
    yeniden çalışmaz, kuralın etkisi aynı okumayla ölçülür. Arka uç anahtardadır: süreç içi ve
    sunucu okuması aynı görüntüde farklı çıkabilir."""

    def __init__(self, config: ReaderConfig, cache: Path | None = None) -> None:
        self._config = config
        self._cache = cache
        self._pipeline: Any = None

    def _check_server(self) -> None:
        if self._config.url is None:
            return
        try:
            httpx.get(self._config.url, timeout=_SERVER_TIMEOUT_SECONDS)
        except httpx.HTTPError as error:
            raise ReaderUnavailable(UNREACHABLE) from error

    def _open(self) -> Any:
        if self._pipeline is None:
            try:
                from paddleocr import PaddleOCRVL
            except ImportError as error:
                raise ReaderUnavailable(NOT_CONFIGURED) from error
            server = (
                {}
                if self._config.url is None
                else {
                    "vl_rec_backend": self._config.backend,
                    "vl_rec_server_url": self._config.url,
                    "vl_rec_api_model_name": _MODEL,
                    # Bloklar sunucuya tek tek gider. Aynı anda giden istekleri sunucu birlikte
                    # işler ve çıktı isteklerin denk gelişine göre değişir: aynı fotoğrafta
                    # tablonun başlık hücresi bir okumada düştü, sonrakilerde düşmedi.
                    "vl_rec_max_concurrency": 1,
                }
            )
            self._pipeline = PaddleOCRVL(pipeline_version=_PIPELINE_VERSION, **server)
        return self._pipeline

    def read(self, image_path: Path) -> dict[str, Any]:
        """Okuyucunun hatası belgeyi bozuk saydırmaz: belge okuyucuyu bekler."""
        cached = None
        if self._cache is not None:
            parts = [_MODEL, _PIPELINE_VERSION, self._config.backend]
            key = hashlib.sha256(
                b"\0".join([*(part.encode() for part in parts), image_path.read_bytes()])
            ).hexdigest()
            cached = self._cache / f"{key}.json"
            if (stored := _cached_content(cached)) is not None:
                return cast(dict[str, Any], json.loads(stored))
        self._check_server()
        try:
            results = list(self._open().predict(str(image_path)))
            data = _result_data(results[0])
        except ReaderUnavailable:
            raise
        except Exception as error:
            logger.exception("Sayfa okuyucusu sayfayı okuyamadı")
            raise ReaderUnavailable(UNREACHABLE) from error
        if cached is not None:
            _store(cached, _MODEL, json.dumps(data, ensure_ascii=False))
        return data


_OCR_LAYER_SHARE = 0.9
"""Metin nesnelerinin bu kadarı gizliyse sayfanın metni bir taramanın OCR katmanıdır."""


def is_ocr_layer(page: Any, page_area: float) -> bool:
    """Sayfayı kaplayan bir görüntü var ve metin görünmüyor: yazım kipi görünmez ya da metin
    o görüntünün altında. Böyle metin dijital değil, başka bir aracın OCR çıktısıdır
    (ocrmypdf, tarayıcı yazılımı); sayfa taranmış sayılır ve sayfa okuyucusuna gider."""
    kinds = [pdfium_c.FPDF_PAGEOBJ_IMAGE, pdfium_c.FPDF_PAGEOBJ_TEXT]
    items = [(item, item.get_bounds()) for item in page.get_objects(filter=kinds, max_depth=4)]
    covers = [
        (index, bounds)
        for index, (item, bounds) in enumerate(items)
        if item.type == pdfium_c.FPDF_PAGEOBJ_IMAGE
        and (bounds[2] - bounds[0]) * (bounds[3] - bounds[1]) >= IMAGE_COVER_RATIO * page_area
    ]
    texts = [
        (index, item, bounds)
        for index, (item, bounds) in enumerate(items)
        if item.type == pdfium_c.FPDF_PAGEOBJ_TEXT
    ]
    if not covers or not texts:
        return False
    hidden = sum(
        pdfium_c.FPDFTextObj_GetTextRenderMode(item.raw) == pdfium_c.FPDF_TEXTRENDERMODE_INVISIBLE
        or any(
            above > index
            and left >= cover[0] - 1
            and bottom >= cover[1] - 1
            and right <= cover[2] + 1
            and top <= cover[3] + 1
            for above, cover in covers
        )
        for index, item, (left, bottom, right, top) in texts
    )
    return bool(hidden >= _OCR_LAYER_SHARE * len(texts))


ReadPage = Callable[[Path], dict[str, Any]]


_MIN_IMAGE_SCALE = 1.0
_MAX_IMAGE_SCALE = 600 / POINTS_PER_INCH
"""Gömülü görsel 72–600 dpi arasına sıkıştırılarak kendi çözünürlüğüyle çizilir: çok küçük
çözünürlük okunamaz, çok büyüğü (küçültülerek konmuş fotoğraf) belleği taşırır. Taramada üst
sınır aynı; alt sınırın altı `_NOT_A_SCAN_DPI`."""
_NOT_A_SCAN_DPI = 70
"""Sayfanın en büyük görüntüsü bundan düşükse tarama değildir. 72'nin biraz altı: 595 piksellik
72 dpi tarama A4'e (595,28 pt) konunca 71,96 dpi görünür."""


def _native_scale(page: Any) -> float:
    """Tarama kendi pikselleriyle okunur: sayfadaki en büyük görüntünün çözünürlüğü. Büyütülmüş
    görüntüde Tesseract'ın ikinci okuması bozulur (120 dpi tarama 300 dpi'ye çizilince tablodaki
    bütün değerler uyuşmadı, kendi çözünürlüğünde hepsi uyuştu). Görüntü yoksa 300 dpi.

    En büyük görüntü ≈72 dpi'dan düşükse sayfanın taraması değildir (sayfaya gerilmiş 2x2
    piksellik dolgu, küçük simge; içerik çizim ya da daha küçük görsellerdir): sayfa görüntüsüz
    sayfa gibi 300 dpi'da çizilir. 72'ye sıkıştırmak yetmez: böyle bir sayfanın ölçü tablosu
    72 dpi'da okunamadı. Üstte 600 dpi sınırı çok yüksek çözünürlüklü taramada belleği korur."""
    best_area, scale = 0.0, RENDER_DPI / POINTS_PER_INCH
    for image in page.get_objects(filter=[pdfium_c.FPDF_PAGEOBJ_IMAGE]):
        left, bottom, right, top = image.get_bounds()
        width, area = right - left, (right - left) * (top - bottom)
        if width > 0 and area > best_area:
            best_area, scale = area, image.get_px_size()[0] / width
    if scale * POINTS_PER_INCH < _NOT_A_SCAN_DPI:
        return RENDER_DPI / POINTS_PER_INCH
    return min(scale, _MAX_IMAGE_SCALE)


def page_reader_from_setting(value: str | None, cache: Path | None = None) -> ReadPage | None:
    """Ayar boşsa okuyucu yoktur; taranmış sayfası olan belgeler okuyucuyu bekler."""
    config = parse_reader_setting(value)
    if config is None:
        logger.warning(NOT_CONFIGURED)
        return None
    return PaddleVlReader(config, cache).read


def _is_blank(image: Image.Image) -> bool:
    darkest, _ = cast(tuple[int, int], image.convert("L").getextrema())
    return darkest >= _BLANK_LEVEL


_Reading = tuple[dict[str, Any], dict[int, list[str]], dict[int, list[FigurePart]], TableMarks]


def _read_image(
    image: Image.Image,
    source: Path,
    read_page: ReadPage | None,
    second: SecondReader,
    cloud: CloudReaders | None,
    whole_page: bool = False,
) -> _Reading | None:
    """Okuyucu sonucu, ikinci okumanın işaretleri ve şekil blokları; görüntü boşsa None (okuyucu
    gerekmez). Bulut yoksa ikinci okuma `second`, şekil blokları bugünkü gibi atlanır.
    whole_page: görüntü metin katmanı olmayan bir sayfanın tamamı; düzen modeli üzerinde hiç
    blok bulamazsa ya da blokları sayfanın çok küçük bir kısmını kaplıyorsa (k, `_sparse`; Bold
    s.14) sayfa ayrıca tek şekil bloğu sayılır ve şekil gibi okunur."""
    if _is_blank(image):
        return None
    if read_page is None:
        raise ReaderUnavailable(NOT_CONFIGURED)
    image.save(source)
    data = read_page(source)
    if cloud is None:
        return data, second_reading_marks(data, image, second), {}, {}
    marks, tables, fixed = _cloud_marks(data, image, second, cloud)
    if fixed:
        blocks = [
            {**block, "block_content": fixed[int(block.get("block_id", -1))]}
            if int(block.get("block_id", -1)) in fixed
            else block
            for block in data["parsing_res_list"]
        ]
        data = {**data, "parsing_res_list": blocks}
    if whole_page and _sparse(data, image):
        width, height = data.get("width") or image.width, data.get("height") or image.height
        blocks = list(data["parsing_res_list"])
        number = max((int(block.get("block_id", -1)) for block in blocks), default=-1) + 1
        page_block = {"block_id": number, "block_label": "image", "block_content": ""}
        blocks.append({**page_block, "block_bbox": [0, 0, width, height]})
        data = {**data, "parsing_res_list": blocks}
    read, figure_marks, figure_tables = read_figures(data, image, cloud)
    return data, {**marks, **figure_marks}, read, {**tables, **figure_tables}


_SPARSE_PAGE_SHARE = 0.05
"""(k) Düzen modelinin blokları sayfanın bundan azını kaplıyorsa (Bold s.14: ≈%2) sayfa ayrıca
tek şekil bloğu olarak da okunur."""


def _sparse(data: Mapping[str, Any], image: Image.Image) -> bool:
    """Blok yok ya da bloklar sayfanın çok küçük bir kısmı: sayfanın içeriği okunmamış olabilir."""
    width = float(data.get("width") or image.width)
    height = float(data.get("height") or image.height)
    covered = sum(
        max(0.0, right - left) * max(0.0, bottom - top)
        for left, top, right, bottom in (block["block_bbox"] for block in data["parsing_res_list"])
    )
    return bool(covered < _SPARSE_PAGE_SHARE * width * height)


def _image_scale(page: Any, box: Box) -> float:
    """Kutuyla en çok örtüşen görsel nesnesinin kendi çözünürlüğü (sınırlar içinde)."""
    height = page.get_size()[1]
    best, scale = 0.0, RENDER_DPI / POINTS_PER_INCH
    for image in page.get_objects(filter=[pdfium_c.FPDF_PAGEOBJ_IMAGE], max_depth=4):
        left, bottom, right, top = image.get_bounds()
        overlap = max(0.0, min(right, box.right) - max(left, box.left)) * max(
            0.0, min(height - bottom, box.bottom) - max(height - top, box.top)
        )
        if overlap > best and right > left:
            best, scale = overlap, image.get_px_size()[0] / (right - left)
    return min(max(scale, _MIN_IMAGE_SCALE), _MAX_IMAGE_SCALE)


def read_embedded_images(
    path: Path,
    images: Sequence[Box],
    work: Path,
    read_page: ReadPage | None,
    second: SecondReader,
    cloud: CloudReaders | None = None,
) -> list[Element]:
    """Metinli sayfadaki gömülü görseller sayfa okuyucusuyla okunur: yalnız görselin
    bölgesi kendi çözünürlüğünde çizilir, öğelerin kutuları sayfaya taşınır. Okuyucu yoksa
    `ReaderUnavailable`: belge okuyucuyu bekler."""
    document = pypdfium2.PdfDocument(path)
    try:
        elements: list[Element] = []
        report_progress("images", 0, len(images))
        for index, box in enumerate(images):
            page = document[box.page - 1]
            width, height = page.get_size()
            margins = (box.left, height - box.bottom, width - box.right, box.top)
            bitmap = page.render(scale=_image_scale(page, box), crop=margins)
            crop = bitmap.to_pil().convert("RGB")
            source = work / f"okuyucu-s{box.page}-g{index}.png"
            read = _read_image(crop, source, read_page, second, cloud)
            if read is not None:
                data, marks, shapes, tables = read
                elements += page_elements(
                    data,
                    box.page,
                    page.get_size(),
                    marks,
                    region=box,
                    figures=shapes,
                    tables=tables,
                )
            report_progress("images", index + 1, len(images))
        return elements
    finally:
        document.close()


def read_scanned_pages(
    path: Path,
    pages: Sequence[int],
    work: Path,
    read_page: ReadPage | None,
    second: SecondReader,
    source_image: Path | None = None,
    cloud: CloudReaders | None = None,
) -> list[Element]:
    """Metin katmanı olmayan, zayıf ya da taranmış metin katmanlı sayfaları okur.
    Okuyucu yoksa ya da ulaşılamıyorsa `ReaderUnavailable`: sayfa başka yoldan okunmaz, belge
    okuyucuyu bekler.

    source_image: belge bir görsel dosyasıysa (jpg, png) dosyanın kendisi. Okuyucuya PDF'e
    çevrilmiş kopyası değil, kendi pikselleri verilir (yalnız çekim yönü düzeltilir)."""
    document = pypdfium2.PdfDocument(path)
    try:
        elements: list[Element] = []
        report_progress("pages", 0, len(pages))
        for done, number in enumerate(pages, start=1):
            page = document[number - 1]
            if source_image is not None:
                with Image.open(source_image) as opened:
                    image = ImageOps.exif_transpose(opened).convert("RGB")
            else:
                image = page.render(scale=_native_scale(page)).to_pil().convert("RGB")
            source = work / f"okuyucu-s{number}.png"
            read = _read_image(image, source, read_page, second, cloud, whole_page=True)
            if read is not None:  # boş sayfada okunacak bir şey yok, okuyucu da gerekmez
                data, marks, shapes, tables = read
                elements += page_elements(
                    data, number, page.get_size(), marks, figures=shapes, tables=tables
                )
            report_progress("pages", done, len(pages))
        return elements
    finally:
        document.close()

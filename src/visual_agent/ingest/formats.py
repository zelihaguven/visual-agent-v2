"""Yüklenen dosyanın gerçek biçimini ve biçimin parçalama kuralı sürümünü belirler.

Ağır paket yüklemez: API, belge işleme paketleri olmadan da bu modülü kullanır.
"""

from collections.abc import Mapping
from enum import StrEnum
from pathlib import Path


class InputFormat(StrEnum):
    PDF = "pdf"
    OFFICE = "office"
    SPREADSHEET = "spreadsheet"
    LEGACY_SPREADSHEET = "legacy_spreadsheet"
    IMAGE = "image"
    SQL = "sql"
    TEXT = "text"
    MARKDOWN = "markdown"


class UnsupportedFormat(ValueError):
    """Dosya desteklenmiyor ya da uzantısıyla içeriği uyuşmuyor."""


_ZIP = (b"PK\x03\x04",)
_OLE = (b"\xd0\xcf\x11\xe0",)
_TYPES: dict[str, tuple[InputFormat, tuple[bytes, ...]]] = {
    ".pdf": (InputFormat.PDF, (b"%PDF",)),
    ".docx": (InputFormat.OFFICE, _ZIP),
    ".pptx": (InputFormat.OFFICE, _ZIP),
    ".odt": (InputFormat.OFFICE, _ZIP),
    ".doc": (InputFormat.OFFICE, _OLE),
    ".ppt": (InputFormat.OFFICE, _OLE),
    ".rtf": (InputFormat.OFFICE, (b"{\\rtf",)),
    ".xlsx": (InputFormat.SPREADSHEET, _ZIP),
    ".xls": (InputFormat.LEGACY_SPREADSHEET, _OLE),
    ".jpg": (InputFormat.IMAGE, (b"\xff\xd8\xff",)),
    ".jpeg": (InputFormat.IMAGE, (b"\xff\xd8\xff",)),
    ".png": (InputFormat.IMAGE, (b"\x89PNG",)),
    ".tif": (InputFormat.IMAGE, (b"II*\x00", b"MM\x00*")),
    ".tiff": (InputFormat.IMAGE, (b"II*\x00", b"MM\x00*")),
    ".sql": (InputFormat.SQL, ()),
    ".txt": (InputFormat.TEXT, ()),
    ".md": (InputFormat.MARKDOWN, ()),
}
_MAGIC_LENGTH = 8

RULES_VERSIONS: dict[InputFormat, int] = {
    # Sürümlerin ne değiştirdiği: docs/kararlar/parcalama-ve-donusturme.md, "Parçalama kuralının
    # sürümü belgeye kaydedilir" (sürüm geçmişi).
    InputFormat.PDF: 36,
    InputFormat.OFFICE: 36,
    InputFormat.IMAGE: 25,
    InputFormat.SPREADSHEET: 7,
    InputFormat.LEGACY_SPREADSHEET: 7,
    InputFormat.SQL: 5,
    InputFormat.TEXT: 2,
    InputFormat.MARKDOWN: 3,
}
"""Biçimin parçalarını üreten kuralların sürümü. Bir biçimin parçalarını ya da konumlarını
değiştiren her değişiklikte o biçimin sürümü artırılır; eski sürümle işlenmiş belge yeniden
işlenene kadar eski parçalarıyla kalır."""
UNRECORDED_RULES = 1
"""Sürüm kaydedilmeden önce işlenen belgeler ilk sürümle işlenmiştir."""


def format_of_name(name: str) -> InputFormat | None:
    """Uzantıya göre biçim; içerik denetlenmez. Desteklenmeyen uzantıda None."""
    known = _TYPES.get(Path(name).suffix.lower())
    return known[0] if known else None


def detect_format(path: Path) -> InputFormat:
    known = _TYPES.get(path.suffix.lower())
    if known is None:
        raise UnsupportedFormat(f"{path.name}: bu dosya türü desteklenmiyor")
    input_format, signatures = known
    if signatures:
        with path.open("rb") as stream:
            start = stream.read(_MAGIC_LENGTH)
        if not start.startswith(signatures):
            raise UnsupportedFormat(f"{path.name}: dosya içeriği uzantısıyla uyuşmuyor")
    return input_format


_CHANGED_PAGE_KINDS = {
    7: ("none", "scanned"),
    8: ("weak", "scanned"),
    9: ("none", "scanned"),
    10: ("none", "scanned"),
    11: ("none", "scanned"),
    12: ("none", "scanned"),
    15: ("none", "weak", "scanned"),
    18: ("none", "scanned"),
    19: ("text", "weak", "scanned"),
    20: ("text",),
    21: ("text",),
    22: ("none", "weak", "scanned", "text"),
    23: ("weak", "scanned", "text"),
    24: ("text",),
    25: ("none", "weak", "scanned", "text"),
    26: ("none", "weak", "scanned", "text"),
    27: ("none", "weak", "scanned", "text"),
    28: ("none", "weak", "scanned", "text"),
    29: ("none", "weak", "scanned", "text"),
    30: ("none", "weak", "scanned", "text"),
    31: ("none", "weak", "scanned", "text"),
    32: ("none", "weak", "scanned", "text"),
    33: ("none", "weak", "scanned"),
    34: ("none", "weak", "scanned", "text"),
    35: ("none", "weak", "scanned", "text"),
}
"""Bu sürümden bir sonrakine geçiş yalnız bu tür sayfası olan belgelerin çıktısını değiştirdi:
7→8 taranmış sayfalar sayfa okuyucusuna gitti ("scanned": OCR katmanlı tarama öyle kaydedilmiş
olabilir); 8→9 eski OCR yolundaki (zayıf ya da taranmış metin katmanlı) sayfaların tabloları;
9→10, 10→11 ve 11→12 sayfa okuyucusundan geçen sayfalardaki form tabloları; 12→13 aynı
sayfalarda başlığı ile satırları aynı sayıda hücre taşımayan tablolar; 19→20 eski OCR yolunun
parçaları (metinli sayfadaki gömülü görsel, zayıf ya da taranmış metin katmanlı sayfa); 20→21
metinli sayfadaki gömülü görsellerin belirsiz değerleri; 21→22 metinli sayfaların üst bilgisi;
22→23 bütün sayfa türleri (bölüm yolu ortak kodda); 23→24 zayıf ya da taranmış metin katmanlı
sayfalar (okuyucuya) ve metinli sayfalar (gömülü görseller okunmaz); 24→25 metinli sayfalar
(gömülü görseller okuyucuyla okunur); 25→26 okuyucudan geçen bütün sayfalar (taranmış sayfa ve
metinli sayfadaki gömülü görsel; LaTeX kesri); 26→27 yine okuyucudan geçen bütün sayfalar
(ikinci okuma ve şekil blokları, 0035); 27→28 okuyucudan geçen bütün sayfalar ve metinli
sayfalar (metinli sayfadaki gömülü görsel; kayıt onu metinli sayfadan ayırmaz); 28→29 bütün
sayfa türleri (okuyucu tabloları ve ortak parçalama kuralları, B2 turu); 29→30 bütün sayfa
türleri (tablo ve okuma düzeltmeleri, ortak parçalama; 2026-12-03); 30→31 okuyucudan geçen
sayfalar (taranmış ve zayıf sayfa, metinli sayfadaki gömülü görsel; ızgara başlığının onayı);
31→32 yine okuyucudan geçen sayfalar (başlıkta işaret çelişkisi, kesirde üçüncü okuma); 32→33
yine okuyucudan geçen sayfalar (başlık yolları; K4); 33→34 metinli olmayan sayfalar (çizim
çözünürlüğü 72–600 dpi sınırında; metinli sayfadaki gömülü görsel değişmedi); 34→35 Form
XObject içindeki görselin kutusu sayfaya taşındı: metinli sayfadaki gömülü görselin
kırpıntısı, görsel kaplama oranıyla belirlenen tür ve metin katmanı sayımı (kutu içi
sayılmaz; zayıf sayfa) değişebilir; 35→36 okuyucudan geçen sayfalar (taranmış ve zayıf sayfa,
metinli sayfadaki gömülü görsel; kayıt onu metinli sayfadan ayırmaz): başlıksız form tablosunda
ikinci okumanın da çift okuduğu hücreler "etiket: değer" yazılır.

Numaralar PDF ve Office sürümleridir. Görselin sürümleri başka numaradan gider; tablo ona
uygulanmaz: sürümü eski görsel her zaman yeniden işlenir (bütünüyle okuyucudan geçer;
2026-12-03'e kadar "dikim-foto.jpg" görsel 19'da kalmıştı). Görsel 24→25, PDF ve Office
35→36 ile aynı değişiklik (başlıksız form tablosunda "etiket: değer")."""
_PAGE_FORMATS = (InputFormat.PDF, InputFormat.OFFICE)


def is_outdated(report: Mapping[str, object], filename: str) -> bool:
    """Belge, biçiminin bugünkü kuralından eski bir kuralla işlendiyse True (kayıtlı rapordan)."""
    recorded = report.get("input_format")
    input_format = InputFormat(recorded) if isinstance(recorded, str) else format_of_name(filename)
    if input_format is None:
        return False
    version = report.get("rules_version", UNRECORDED_RULES)
    if not isinstance(version, int) or version >= RULES_VERSIONS[input_format]:
        return False
    steps = range(version, RULES_VERSIONS[input_format])
    if input_format not in _PAGE_FORMATS or any(step not in _CHANGED_PAGE_KINDS for step in steps):
        return True
    kinds = report.get("page_kinds")
    changed = {kind for step in steps for kind in _CHANGED_PAGE_KINDS[step]}
    return isinstance(kinds, Mapping) and any(kinds.get(kind) for kind in changed)

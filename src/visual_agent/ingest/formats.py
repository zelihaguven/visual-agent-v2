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
    # 2: tek büyük harf OCR çöpü sayılmaz, düşen sayfa için uyarı (Office dahil).
    # 3 (PDF, görsel, Office): yeniden işlemede de OCR tur+eng (kayıtlı dile bağlı değil).
    # 4 (PDF, görsel, Office): OCR'lı tablo hücreleri iki okumayla doğrulanır (kesirler okunur).
    # 5 (PDF, görsel, Office): tabloyu kaplayan etiket ve not satırları satırların bölümüne girer.
    # 6 (PDF, görsel, Office): taranmış çizgili tablolar çizgilerinden, hücre hücre okunur.
    # 7 (PDF, görsel, Office): OCR'da eğiklik düzeltme yok; fark filtresi tablo notuna bakar.
    # 8 (PDF, görsel, Office): metin katmanı olmayan sayfalar sayfa okuyucusuyla okunur (0010).
    # 9 (PDF, görsel, Office): OCR'lı sayfalardaki tablolar hücre hücre yeniden okunmaz.
    # 10 (PDF, görsel, Office): sayfa okuyucusunda form gibi tablolar başlıksız, okunduğu gibi.
    # 11 (PDF, görsel, Office): okunduğu gibi yazılan satırda boş hücre yerini korur.
    # 12 (PDF, görsel, Office): boş hücre işareti "(boş)".
    # 13 (PDF, görsel, Office): başlığı ile satırları aynı sayıda hücre taşımayan tablo başlıksız.
    # 14 (PDF, Office): docling tablosunda da aynı iki koruma (ortak yardımcı): tahmin edilen
    #    başlık her veri satırıyla aynı sayıda dolu hücre taşımalı; başlıksız satırda boş sütun
    #    "(boş)". Excel 4, Markdown 3: hiç başlığı olmayan satırda boş hücre "(boş)".
    # 15 (PDF, Office): eski OCR yolu ve gömülü görsellerin ikinci okuması okuyucu kuralıyla
    #    (sayım; harf-rakam eşdeğerliği yok, rakamsız kod denetlenir, virgül ≠ nokta).
    # 16 (PDF, Office; görsel 14): başlıkta ve satır bağlamında belirsiz okunan değer parçanın
    #    belirsiz listesine girer (yalnız OCR'lı sayfalar).
    # 17 (PDF, Office): gömülü görselin öğeleri sayfadaki yerine girer (sona değil).
    # 18 (PDF, Office): docling'in sayfa üst bilgisi de gezilir; kod taşıyan üst bilgi bölüm olur.
    # 19 (PDF, Office; görsel 15): okuyucu yolunda değer taşıyan başlık metin olarak da kalır.
    # 20 (PDF, Office): eski OCR yolundan (gömülü görsel, ocrmypdf) gelen parçalar işaretlenir;
    #    değerleri doğrulanmış gösterilmez (karar 0022). Okuyucu yolunun parçaları değişmedi.
    # 21 (PDF, Office): gömülü görselin iki Tesseract kipi art arda eklenmez; her parça kiplerin
    #    en çok okuduğu sayıyla karşılaştırılır (iki kipin okuduğu değer çift sayılıyordu).
    # 22 (PDF, Office): U+2010/U+2011 tireli kod taşıyan sayfa üst bilgisi de bölüm olur
    #    (karşılaştırma bu tireleri kısa tire okur; tools.page_header_identifies).
    # 23 (PDF, Office; görsel 16): okuyucu yolunda önceki sayfada yapıdan kabul edilen başlık
    #    satırının aynısı başlıktır; içerikten sonra gelen kodsuz ilk başlık kök değildir,
    #    düzeyi bilinmeyen başlıklar kardeştir (bütün yollar; SQL 3, Markdown ve Excel düzeyli).
    # 24 (PDF, Office): eski OCR yolu kaldırıldı (karar 0028). Zayıf ya da taranmış metin
    #    katmanlı sayfa okuyucuya gider; metinli sayfadaki gömülü görsel okunmaz, uyarı çıkar.
    # 25 (PDF, Office): metinli sayfadaki gömülü görseller sayfa okuyucusuyla okunur (0028).
    # 26 (PDF, Office; görsel 17): okuyucunun LaTeX kesri çift parantezli argümanla ve kesri
    #    saran grup parantezle de kesre çevrilir ("1\\frac{{1}}{{8}}", "-{1\\frac{1}{4}}").
    # 27 (PDF, Office; görsel 18): okuyucu yolunun ikinci okuması Qwen3-VL (alınamazsa
    #    Tesseract); okuyucunun boş bıraktığı şekil blokları Qwen3-VL ile okunur, Gemma denetler
    #    (karar 0035). Aynı sürüm parçalamayı da kapsar (bulut anahtarı olmasa da): tablo satırının
    #    bölümü üstündeki ve yatayda örtüşen başlıktan; düzeyi bilinmeyen başlıklar kardeştir.
    # 28 (PDF, Office; görsel 19): okuyucunun sıra eki ve yıldız üst simgesi düz yazı ("9^{th}"
    #    "9th"); görünen yazısının çoğu metin katmanında olmayan metinli sayfa okuyucuya gider
    #    (B1, Tesseract sayımı). Okuyucu ham çıktısının önbelleği ve bulut istek aralığı çıktıyı
    #    değiştirmez (2026-12-01).
    # 29 (PDF, Office; görsel 20): B2 turu (2026-12-02). Okuyucu tablosunda rowspan yer tutar,
    #    başlık ilk üç satırda ve birden çok satırda aranır (rakamlı başlık ikinci okumayla
    #    onaylı), sayı dizisi başlığı, grup ara satırı bağlam olur, şekil satırları tek öğe,
    #    seyrek sayfa tam sayfa şekil olarak da okunur; parçalamada belirsiz işaret komşu öğeye
    #    ve başlıktan parçaya taşmaz, sayfa başındaki başlıksız satır önceki sayfanın bölümünü
    #    devralmaz, numaralı başlıklar düzey verir ("4.3" > "4.3.2").
    # 30 (PDF, Office; görsel 21): tablo ve okuma düzeltmeleri (2026-12-03, önbellekten
    #    ölçüldü). Çok katlı başlık ızgarayla, yan yana tablolar ayrı; tekrar eden genel alt
    #    başlık önceki ayırt edici başlığın altına; LaTeX işaretleri düz yazı; karşılaştırmada
    #    harf-virgül-rakam bölünür, rakamlı parçada harf büyüklüğü eşit; belirsiz işaret hücre
    #    düzeyinde, satırları denetlenen tabloda blok sayımı satırlara taşınmaz.
    # 31 (PDF, Office; görsel 22): ızgara başlığının katları ikinci okumayla sütun hizasından
    #    eşlenir (satır sırası önemsiz; RL s.76, 2026-12-03).
    # 32 (PDF, Office; görsel 23): işareti iki okumada çelişen başlık onaylanmaz; kesirli
    #    hücrede okuyucu ile Qwen3-VL uyuşmazsa Gemma üçüncü kez okur, Gemma Qwen'le aynıysa
    #    değer Qwen'in yazımıyla gösterilir (ürün sahibi kararı, 2026-12-03).
    # 33 (PDF, Office; görsel 24): onaylı tablo başlığının belirsiz işareti veri satırlarına
    #    geçmez, üçüncü okumadan sonra blok yeniden sayılmaz; önceki sayfada öğrenilen başlık ve
    #    ilk satırdaki sayı dizisi başlığı yolları kalktı (K3, K4; 2026-12-04).
    InputFormat.PDF: 33,
    InputFormat.OFFICE: 33,
    InputFormat.IMAGE: 24,
    # Excel 5: altında satır olmayan başlık satırı başlık sayılmaz; satırları etiketsiz yazılır.
    # Excel 6: tek sütunlu sayfa başlıksızdır; her hücre ayrı, etiketsiz satır (ürün sahibi kararı).
    # Excel 7: para birimi simgesi ("[$₺-41F]", tırnaksız "TL") gösterilen yazıda kalır (B2 l).
    InputFormat.SPREADSHEET: 7,
    InputFormat.LEGACY_SPREADSHEET: 7,
    # SQL 3: içerikten sonra gelen kodsuz ilk başlık kök değildir (bölüm yolu ortak kodda).
    # SQL 4: yorum başlıkları düzeysizdir, kardeştir; kod taşımayan ilk başlık kök değildir
    #    ("-- Rapor A" / "-- Rapor B": ikinci bölüm "Rapor B"; karar 0035).
    # SQL 5: tekrar eden genel yorum başlığı önceki ayırt edici başlığın altına girer.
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
yine okuyucudan geçen sayfalar (onaylı başlığın işareti, başlık yolları; K3, K4).

Numaralar PDF ve Office sürümleridir. Görselin sürümleri başka numaradan gider; tablo ona
uygulanmaz: sürümü eski görsel her zaman yeniden işlenir (bütünüyle okuyucudan geçer;
2026-12-03'e kadar "dikim-foto.jpg" görsel 19'da kalmıştı)."""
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

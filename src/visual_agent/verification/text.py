"""Karşılaştırma için metin biçimi; sayı ve teknik ad ayıklama."""

import re
import unicodedata
from collections import Counter
from collections.abc import Iterable

from markdown_it import MarkdownIt

from visual_agent.domain.result import MAX_QUESTION_CHARS

# Bir sayı bütün ayraçlarıyla tek değerdir: "1,234.50" ve "12.05.2024" bölünmez. Sahiplenici
# (possessive) eşleşme geri çekilmez; sayının yalnız başı ayrı bir değer olarak yakalanamaz.
NUMBER = r"\d++(?:[.,]\d++)*+"
MINUS_SIGNS = "-−–"
_SIGNED_NUMBER_RE = re.compile(rf"(?:(?<![\w.,])[{MINUS_SIGNS}](?=\d))?{NUMBER}")
_AMBIGUOUS_GROUPING_RE = re.compile(r"[1-9]\d{0,2}[.,]\d{3}")
TOLERANCE_RE = re.compile(rf"({NUMBER})\s*\(\s*±\s*({NUMBER})\s*\)")
CITATION_RE = re.compile(r"\[(\d+)\]")
_ANY_CITATION_RE = re.compile(r"\[\d+(?:\s*[,;–-]\s*\d+)*\]")
CUT_CITATION_RE = re.compile(r"\s*\[\d*$")
FOREIGN_SCRIPT_RE = re.compile("[぀-ヺー-ヿ㐀-鿿가-힯＀-､ｦ-￯Ѐ-ӿ؀-ۿͰ-Ͽ]")
_LETTER_PREFIXED_CODE_RE = re.compile(r"\b[A-Za-z]{1,5}-?\d+[A-Za-z]*\b")
_LIST_MARK_RE = re.compile(r"(?:^\s*|(?<=[.:;])\s+)\d{1,2}[.)]\s+(?=[A-ZÇĞİÖŞÜ*])", re.MULTILINE)
_LINE_BREAK_RE = re.compile(r"<br\s*/?>", re.IGNORECASE)
_MARKED_WORD_RE = re.compile(r"\**(\w+)")
_LEADING_DECIMAL_RE = re.compile(r"(?<![\d.,])(?:\.|,(?=\d{1,3}(?!\d)))(\d)")  # ",2025" yıl

UPPER = "A-ZÇĞİÖŞÜ"
_LOWER = "a-zçğıöşü"
_IDENTIFIER_RE = re.compile(
    r"(?<![\w-])(?:"
    rf"[{UPPER}][{UPPER}0-9]*(?:[_-][{UPPER}0-9]+)+"
    rf"|[{_LOWER}][{_LOWER}0-9]*(?:_[{_LOWER}0-9]+)+"
    rf"|[{UPPER}]+\d+[{UPPER}]*"
    r")(?![\w-])"
)
_BACKTICK_RE = re.compile(r"`([^`\n]+)`")
# Sayının hemen ardından gelen birimler: yazım -> (ortak biçim, Türkçe okunuşu).
# Doğrulama, akış maskesi ve sesli okuma bu tek tablodan beslenir; okunuşu boş birim seste
# yazıldığı gibi kalır.
UNITS: dict[str, tuple[str, str]] = {
    "mm": ("mm", "milimetre"),
    "cm": ("cm", "santimetre"),
    "m": ("m", "metre"),
    "km": ("km", "kilometre"),
    "in": ("inch", ""),
    "inch": ("inch", ""),
    "inches": ("inch", ""),
    "inç": ("inch", ""),
    "″": ("inch", ""),
    '"': ("inch", ""),
    "ft": ("ft", ""),
    "µm": ("µm", ""),
    "g": ("g", ""),  # ivme de olabilir ("50 g"); seste yazıldığı gibi kalır
    "gr": ("gr", "gram"),  # Türkçe belgede gram, İngilizce belgede grain
    "kg": ("kg", "kilogram"),
    "mg": ("mg", "miligram"),
    "lb": ("lb", ""),
    "oz": ("oz", ""),
    "n": ("n", ""),
    "nm": ("nm", ""),
    "v": ("v", ""),
    "kv": ("kv", ""),
    "a": ("a", ""),
    "ma": ("ma", ""),
    "w": ("w", ""),
    "kw": ("kw", ""),
    "hz": ("hz", ""),
    "khz": ("khz", ""),
    "rpm": ("rpm", ""),
    "dk": ("min", ""),
    "dakika": ("min", ""),
    "sn": ("s", ""),
    "saniye": ("s", ""),
    "s": ("s", ""),
    "sec": ("s", ""),
    "min": ("min", ""),
    "h": ("h", ""),
    "saat": ("h", ""),
    "gün": ("gün", ""),
    "°c": ("°c", "santigrat derece"),
    "°f": ("°f", ""),
    "°": ("°", ""),
    "%": ("%", ""),
    "bar": ("bar", ""),
    "psi": ("psi", ""),
    "pa": ("pa", ""),
    "kpa": ("kpa", ""),
    "mpa": ("mpa", ""),
    "l": ("l", "litre"),
    "lt": ("l", "litre"),
    "ml": ("ml", "mililitre"),
    "cc": ("cc", ""),
    # "lira": iyelikli "Türk lirası"na ek doğru bağlanmıyordu ("TL'de" → "lirasıda").
    "tl": ("tl", "lira"),
}
UNIT_PATTERN = "|".join(sorted((re.escape(unit) for unit in UNITS), key=len, reverse=True))
_MEASURE_RE = re.compile(rf"(?<![\w.,])({NUMBER})\s?({UNIT_PATTERN})(?!\w)", re.IGNORECASE)
_HEADER_UNIT_RE = re.compile(rf"[(\[]\s*({UNIT_PATTERN})\s*[)\]]", re.IGNORECASE)
_IDENTIFIER_SEPARATOR_RE = re.compile(r"[-_\s]+")

# Yazıyla sayılar. "-" sayılmayan yazımdır: Fransızca "un" belirsiz tanımlık, İspanyolca "once"
# İngilizce sözcük, Türkçe "on" aşağıda ayrı.
_WORD_NUMBER_LISTS = (
    "one two three four five six seven eight nine ten eleven twelve",
    "uno dos tres cuatro cinco seis siete ocho nueve diez - doce",
    "- deux trois quatre cinq six sept huit neuf dix onze douze",
    "bir iki üç dört beş altı yedi sekiz dokuz - onbir oniki",
)
_WORD_NUMBERS = {
    word: value
    for words in _WORD_NUMBER_LISTS
    for value, word in enumerate(words.split(), start=1)
    if word != "-"
} | {"twice": 2}
_WORD_NUMBER_RE = re.compile(
    r"(?<!\w)(" + "|".join(sorted(_WORD_NUMBERS, key=len, reverse=True)) + r")(?!\w)",
    re.IGNORECASE,
)
# Türkçe "on" başka sözcüklerle karışır: "turn on", "click on", anahtar konumu "ON". Yalnız Türkçe
# metinde, küçük harfle ya da büyük harfle başlayarak yazılınca sayıdır; tamamı büyük "ON" değildir.
_TURKISH_TENS = {"on": 10, "on bir": 11, "on iki": 12}
# Ardından rakam gelen "on" sayı değildir: Türkçe cümledeki İngilizce alıntı ("blocking on 3
# stripes").
_TURKISH_TENS_RE = re.compile(r"(?<!\w)([oO]n(?:\s+(?:bir|iki))?)(?!\w)(?!\s+\d)(?:\s+(\w+))?")
_FOLLOWED_NUMBER_RE = re.compile(rf"(?<![\w.,])({NUMBER})\s+(\w+)")


def word_number_spans(text: str, language: str) -> list[tuple[int, int]]:
    """Yazıyla sayıların konumları; akışta değer doğrulanana kadar gizlenir."""
    spans = [match.span() for match in _WORD_NUMBER_RE.finditer(text)]
    if language == "tr":
        spans += [match.span(1) for match in _TURKISH_TENS_RE.finditer(text)]
    return spans


def _build_char_table() -> dict[int, str]:
    # U+2010 kısa tiredir: kod ve eksi işareti tanınır. U+2011'i (Word'ün bölünmez tiresi) NFKC
    # U+2010'a indirir.
    table = {ord("×"): "x", ord("✕"): "x", ord("⁄"): "/", ord("⓿"): "0", 0x2010: "-"}
    for start, first in ((0x2776, 1), (0x2780, 1), (0x278A, 1), (0x24F5, 1), (0x24EB, 11)):
        for offset in range(10):
            table[start + offset] = str(first + offset)
    return table


_CHAR_TABLE = _build_char_table()


def canon_chars(text: str) -> str:
    """Kaynak, alıntı ve cevabı aynı karakter biçimine getirir."""
    return unicodedata.normalize("NFKC", text.translate(_CHAR_TABLE)).translate(_CHAR_TABLE)


def normalize(text: str) -> str:
    """Boşluk, tırnak, tire ve büyük-küçük harf farklarını yok sayar."""
    folded = canon_chars(text).casefold().replace("\xa0", " ")
    for original, replacement in (("’", "'"), ("“", '"'), ("”", '"'), ("–", "-"), ("—", "-")):
        folded = folded.replace(original, replacement)
    return re.sub(r"\s+", " ", re.sub(r"\s*-\s*", "-", folded)).strip()


_QUOTE_MARKS = str.maketrans({mark: '"' for mark in "'‘’‚‛“”„‟«»"})
# Yalnız satır içi vurgu, satır içi kod ve kaçış; başlık, liste, tablo, bağlantı, HTML kapalı.
_MARKDOWN = MarkdownIt("zero").enable(["emphasis", "backticks", "escape"])
_INTRAWORD_STARS_RE = re.compile(r"(?<=[^\W_])\*+(?=[^\W_])")
_UNESCAPED_UNDERSCORE_RE = re.compile(r"(?<!\\)_")
_CODE_SPAN_RE = re.compile(r"(?<![`\\])(`+)(?!`).*?(?<!`)\1(?!`)", re.DOTALL)
"""Satır içi kod: aynı uzunlukta iki ters tırnak dizisinin arası. Önünde ters bölü olan diziyle
aralık başlamaz (kaçışlı ters tırnak düz harftir; "\\\\`" de sayılmaz). Bilinen uyuşmazlıkta
ayrıştırıcı kod görüp bu desen görmezse içerik kaçışlanır: sonuç haksız ret olur, yanlış kabul
değil."""
_PLAIN_TOKENS = {"text", "text_special", "code_inline"}


_CELL_SEPARATOR_RE = re.compile(r"\s*\|\s*")


def quote_form(text: str) -> str:
    """Birebir yol: yalnız tırnak türü ve boşluk tek biçime iner.

    Tablo hücreleri "a | b" diye bizim ayırıcımızla birleşir; ayırıcının çevresindeki boşluk
    biçimdir ("33|" ile "33 |" aynı alıntıdır).
    """
    return normalize(_CELL_SEPARATOR_RE.sub(" | ", text.translate(_QUOTE_MARKS)))


def _escape_marks(text: str) -> str:
    stars = _INTRAWORD_STARS_RE.sub(lambda match: "\\*" * len(match.group()), text)
    return _UNESCAPED_UNDERSCORE_RE.sub(r"\\_", stars)


def _escape_content_marks(text: str) -> str:
    """Biçim bilinmediği için kelime içindeki yıldız (2*3, x**2) ve alt çizgi içerik sayılır.
    Satır içi kodun içi kaçışlanmaz: orada ters bölü harfiyen kalır (`my_var` "my\\_var" olurdu)."""
    pieces, last = [], 0
    for span in _CODE_SPAN_RE.finditer(text):
        pieces += [_escape_marks(text[last : span.start()]), span.group()]
        last = span.end()
    return "".join([*pieces, _escape_marks(text[last:])])


def markdown_plain_form(text: str) -> str:
    """Sade yol: markdown vurgusu, satır içi kod işareti ve kaçış standart ayrıştırıcıyla kalkar.

    Hangi yıldızın vurgu, hangisinin içerik olduğuna CommonMark ayrıştırıcısı karar verir
    (pass **kwargs ve ABC* içerik kalır). Alıntıya ve parçaya aynı biçimde uygulanır; saklanan
    ve gösterilen metin değişmez. Sonra tırnak ve boşluk birebir yoldaki gibi tek biçime iner.
    """
    tokens = _MARKDOWN.parseInline(_escape_content_marks(text))
    plain = "".join(
        child.content
        for token in tokens
        for child in token.children or ()
        if child.type in _PLAIN_TOKENS
    )
    return quote_form(plain)


def strip_citations(text: str) -> str:
    """Tekli ("[3]") ve çoklu ("[1, 2]", "[4-6]") atıfları siler."""
    return _ANY_CITATION_RE.sub("", text)


def canonical_number(raw: str) -> str:
    """Aynı sayının yazım farkı yok sayılır; binlik mi ondalık mı belirsizse yazıldığı gibi kalır.

    "40,0" ile "40" aynıdır. "1.000" ve "1.500" binlik de olabilir, bu yüzden "1" ya da "1,5"
    ile eşleşmez. Birden çok ayraçlı sayı ("1.234,50", "12.05.2024") da yazıldığı gibi kalır.
    Eksi işareti değerin parçasıdır.
    """
    sign = "-" if raw[:1] in MINUS_SIGNS else ""
    digits = raw.lstrip(MINUS_SIGNS)
    if _AMBIGUOUS_GROUPING_RE.fullmatch(digits) or len(re.findall("[.,]", digits)) > 1:
        return sign + digits
    value = digits.replace(",", ".")
    return sign + (value.rstrip("0").rstrip(".") if "." in value else value)


_MODEL_NUMBER_RE = re.compile(r"(?<![\d.,])\d{5,}(?![\d]|[.,]\d)")


def model_numbers(text: str) -> set[str]:
    """Sayısal model ya da sipariş numaraları: en az 5 haneli, bağımsız sayılar. Ölçü değeri
    ("76,5"), yıl ("2027") ve adet ("1500 adet") bu kadar uzun değildir; ondalık ya da binlik
    ayraçlı sayının parçası da sayılmaz."""
    return set(_MODEL_NUMBER_RE.findall(text))


def numbers_in(text: str) -> set[str]:
    """Değer sayıları: atıf, liste numarası ve kod içindeki rakamlar hariç."""
    return {
        canonical_number(match.group(0)) for match in _SIGNED_NUMBER_RE.finditer(_value_text(text))
    }


def _value_text(text: str) -> str:
    cleaned = strip_citations(_LINE_BREAK_RE.sub("\n", canon_chars(text)))
    cleaned = _LEADING_DECIMAL_RE.sub(r"0.\1", cleaned)
    return _LETTER_PREFIXED_CODE_RE.sub(" ", _LIST_MARK_RE.sub("", cleaned))


# Kesir ("1/4") ve boşlukla yazılmış karma kesir ("12 1/4") tek değerdir. Tarih ("12/08"), beş
# ve daha çok haneli kod ("1361426 1/2 Zip") ve bileşik kesir ("3/2") kesir sayılmaz.
_WHOLE_VALUE_RE = re.compile(
    rf"(?<![\w.,/])(?:(\d{{1,4}}) )?([1-9]\d*)/([1-9]\d*)(?![\w/]|[.,]\d)|{NUMBER}"
)
_PLUS_MINUS_RE = re.compile(rf"±\s*({NUMBER})")


def whole_values(text: str) -> tuple[Counter[str], set[str]]:
    """(bütün değerlerin sayımı, kesirlerin parçaları). İşaret sayılmaz: "-1 1/4" ile "1 1/4"
    aynı bütündür. `numbers_in`in okuması değişmez (0056); bu yalnız ek denetim içindir."""
    whole: Counter[str] = Counter()
    pieces: set[str] = set()
    for match in _WHOLE_VALUE_RE.finditer(_value_text(text)):
        head, top, bottom = match.groups()
        if top is None or int(top) >= int(bottom):
            whole.update(canonical_number(n) for n in re.findall(NUMBER, match.group(0)))
            continue
        whole[match.group(0)] += 1
        pieces |= {top, bottom} | ({head, f"{top}/{bottom}"} if head else set())
    return whole, pieces


def plus_minus_numbers(text: str) -> set[str]:
    return {canonical_number(n) for n in _PLUS_MINUS_RE.findall(canon_chars(text))}


def list_marks(text: str) -> set[tuple[str, str]]:
    """`numbers_in`'in liste numarası diye dışarıda bıraktığı sayılar, ardındaki sözcükle
    birlikte: "30. Gün" → ("30", "gün"), "1. Kaydet" → ("1", "kaydet")."""
    cleaned = strip_citations(_LINE_BREAK_RE.sub("\n", canon_chars(text)))
    marks = set()
    for match in _LIST_MARK_RE.finditer(cleaned):
        word = _MARKED_WORD_RE.match(cleaned, match.end())
        number = canonical_number(match.group(0).strip().rstrip(".)"))
        marks.add((number, fold_identifier(word.group(1)) if word else ""))
    return marks


def word_numbers(text: str) -> set[str]:
    """Metinde yazıyla geçen, başka sözcükle karışmayan sayılar."""
    values = (_word_value(word) for word in _WORD_NUMBER_RE.findall(text))
    return {str(value) for value in values if value is not None}


def turkish_tens(text: str, language: str) -> set[tuple[str, str]]:
    """Türkçe metinde "on", "on bir", "on iki" ve ardındaki sözcük: ("10", "dakika").

    Başka dilde ya da dil bilinmiyorsa boş. Ardında sözcük yoksa ikinci öğe boştur.
    """
    if language != "tr":
        return set()
    return {
        (str(_TURKISH_TENS[" ".join(word.casefold().split())]), fold_identifier(following))
        for word, following in _TURKISH_TENS_RE.findall(text)
    }


_TURKISH_UPPER_I = str.maketrans({"I": "ı", "İ": "i"})


def turkish_lower(text: str, *, merge_dotless_i: bool = False) -> str:
    """Türkçe küçük harf (I → ı, İ → i). merge_dotless_i: ı ile i ayrılmaz ("KILIF", "kilif",
    "kılıf" aynı); büyük harfle ya da Türkçe klavyesiz yazılmış ad ve kodları eşleştirmek için."""
    lowered = text.translate(_TURKISH_UPPER_I).casefold()
    return lowered.replace("ı", "i") if merge_dotless_i else lowered


def _word_value(word: str) -> int | None:
    """Büyük harfli yazımlar ("İki", "ALTI", "SIX") da okunur; tanınmayan sözcük atlanır."""
    for candidate in (turkish_lower(word), turkish_lower(word, merge_dotless_i=True)):
        if candidate in _WORD_NUMBERS:
            return _WORD_NUMBERS[candidate]
    return None


# Kaynaktaki "gr" Türkçe belgede cümledeki "g"yi de karşılar. Tersi yok: "g" ivme olabilir,
# İngilizce belgede "gr" grain olabilir.
_TURKISH_UNIT_ALIASES = {"gr": "g"}


def _unit_forms(unit: str, language: str) -> set[str]:
    """Eş anlamlı birimlerin ortak biçimi ("dakika" -> "min"). Cümle için dil "" verilir: birim
    yazıldığı gibi kalır; kaynak için belgenin dili verilir, eş anlamlısı da eklenir."""
    name = unit.casefold()
    form = UNITS.get(name, (name, ""))[0]
    alias = _TURKISH_UNIT_ALIASES.get(form) if language == "tr" else None
    return {form, alias} if alias else {form}


def measures_in(text: str, language: str) -> set[tuple[str, str]]:
    """Birimiyle yazılmış değerler: ("5", "mm"); eş anlamlı birimler tek biçime iner."""
    return {
        (canonical_number(number), form)
        for number, unit in _MEASURE_RE.findall(canon_chars(text))
        for form in _unit_forms(unit, language)
    }


def header_units(label: str, language: str) -> set[str]:
    """Sütun başlığında parantez içinde yazan birimler ("Ücret (TL)", "Boy [mm]"); parantezsiz
    tek harf ("Beden M") birim sayılmaz."""
    units = _HEADER_UNIT_RE.findall(canon_chars(label))
    return {form for unit in units for form in _unit_forms(unit, language)}


def numbers_with_next_word(text: str) -> set[tuple[str, str]]:
    """Rakamla yazılmış sayı ve ardındaki sözcük: ("10", "dakika")."""
    return {
        (canonical_number(number), fold_identifier(following))
        for number, following in _FOLLOWED_NUMBER_RE.findall(canon_chars(text))
    }


def prefixed_codes_in(text: str) -> set[str]:
    """Harfle başlayan kodlar (büyük ya da küçük harf): içlerindeki rakam sayı sayılmaz."""
    return {
        compact_identifier(m.group(0)) for m in _LETTER_PREFIXED_CODE_RE.finditer(canon_chars(text))
    }


def fold_identifier(value: str) -> str:
    return turkish_lower(value, merge_dotless_i=True)


def contains_token(text: str, token: str) -> bool:
    """Değer yalnız tam değer olarak geçiyorsa eşleşir ("4", "74,5" içinde sayılmaz)."""
    return re.search(rf"(?<![\w.,-]){re.escape(token)}(?![\w,-]|\.\d)", text) is not None


def compact_identifier(value: str) -> str:
    """Tire, alt çizgi ve boşluk farkını yok sayan biçim; söylenen kodlar böyle eşleşir."""
    return _IDENTIFIER_SEPARATOR_RE.sub("", fold_identifier(value))


def identifier_spans(text: str) -> list[tuple[int, int]]:
    """Teknik adların metindeki konumları; ters tırnaklar dahil."""
    spans = [match.span() for match in _BACKTICK_RE.finditer(text)]
    spans += [match.span() for match in _IDENTIFIER_RE.finditer(text)]
    return spans


def identifiers_in(text: str) -> set[str]:
    """Kod, tablo, kolon ve komut adları gibi birebir olması gereken teknik adlar."""
    canon = canon_chars(text)
    quoted = {fold_identifier(match) for match in _BACKTICK_RE.findall(canon)}
    remainder = _BACKTICK_RE.sub(" ", canon)
    return quoted | {fold_identifier(m.group(0)) for m in _IDENTIFIER_RE.finditer(remainder)}


# --- grounding -----------------------------------------------------------------------------------
# Tamamlanan soruda kullanıcının söylemediği bir değer olmamasını denetler.

_MARKED_TOKEN_RE = re.compile(
    r"(?<![\w-])(?:"
    r"\w[\w.,/]*-[A-ZÇĞİÖŞÜ0-9][\w.,/-]*"  # tireli sözcük bütünüyle: "değeri-17", "pnt-4417"
    r"|-(?=[0-9])[0-9][A-ZÇĞİÖŞÜ0-9_.,/-]*"  # eksi işaretli sayı: "-5"
    r"|[A-ZÇĞİÖŞÜ0-9][A-ZÇĞİÖŞÜ0-9_.,/-]*"
    r")(?!\w)"
)
"""Rakam içeren ya da büyük harfle başlayan sözcükler. Sözcük içindeki tireden sonra işaretli parça
geliyorsa sözcük bütünüyle işaretlidir; boşluktan ya da metin başından sonra rakamdan önce gelen
tire eksi işaretidir ve sayıda kalır."""
_WORD_RE = re.compile(r"[\w.,/-]+")
_TOKEN_EDGES = ".,/-"


def _words(text: str) -> set[str]:
    return {word.strip(_TOKEN_EDGES) for word in _WORD_RE.findall(normalize(text))}


def _marked(token: str) -> str:
    """Kenar işaretleri düşer; sayının önündeki eksi kalır ("-5" ile "5" ayrı değerdir)."""
    core = normalize(token).rstrip(_TOKEN_EDGES)
    signed = core.startswith("-") and core[1:2].isdigit()
    return "-" + core.lstrip(_TOKEN_EDGES) if signed else core.strip(_TOKEN_EDGES)


_RANGE_DASH_RE = re.compile(r"(?<=[0-9A-ZÇĞİÖŞÜ])\s*[-–—]\s*(?=[0-9A-ZÇĞİÖŞÜ])")
"""İki işaretli parça arasındaki tire (uzun ya da boşluklu): "6–9", "6 - 9" tek aralıktır
(`_words` gibi). Yalnız iki yanı işaretliyse: "değeri - 12" birleşirse "12" denetimden kaçar."""


def marked_tokens(text: str) -> set[str]:
    """Rakam içeren ya da tamamı büyük harf olan sözcükler: kod, sayı, beden."""
    tokens = _MARKED_TOKEN_RE.findall(_RANGE_DASH_RE.sub("-", text))
    return {_marked(token) for token in tokens}


def is_grounded(rewritten: str, inputs: Iterable[str]) -> bool:
    if not rewritten.strip() or len(rewritten) > MAX_QUESTION_CHARS:
        return False
    sources = list(inputs)
    # Kullanıcının işaretli sözcükleri de bilinir ("-5"; normalize "sıcaklık -5"i birleştirir).
    known_words = set().union(*(_words(source) | marked_tokens(source) for source in sources))
    known_identifiers = set().union(*(identifiers_in(source) for source in sources))
    return (
        identifiers_in(rewritten) <= known_identifiers and marked_tokens(rewritten) <= known_words
    )

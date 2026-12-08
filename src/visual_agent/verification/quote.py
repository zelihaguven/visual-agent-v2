"""Alıntının kaynakla birebir eşleşmesi; yalnız biçim farkı yok sayılır.

İki yol denenir, ikisinde de alıntıya ve parçaya aynı biçim uygulanır:
1. Birebir yol: yalnız tırnak türü ve boşluk tek biçime iner (quote_form).
2. Sade yol: markdown vurgusu, satır içi kod işareti ve kaçış standart ayrıştırıcıyla kalkar
   (markdown_plain_form). Kaynak biçimi (markdown, PDF, Word) denetimde bilinmez.
İkisi de tutmazsa alıntı reddedilir.
"""

import html
import re
from collections.abc import Callable, Sequence

from visual_agent.verification.text import (
    CUT_CITATION_RE,
    MINUS_SIGNS,
    MIXED_RE,
    identifiers_in,
    markdown_plain_form,
    quote_form,
    turkish_lower,
    turkish_tens,
    word_numbers,
)

# Alıntının kesilebildiği iki uzunluk: düz metinde istemin sınırı, tablo satırında şemanın sınırı.
QUOTE_LIMIT = 150
ROW_QUOTE_LIMIT = 600
# Kesik alıntının denetlenmeyen kuyruğunda aranan, `word_numbers` listesinde (1-12) olmayan sayı
# sözcükleri: onlar, yüz, bin.
_LARGE_NUMBER_WORD_RE = re.compile(
    r"(?<!\w)(?:yirmi|otuz|kırk|elli|altmış|yetmiş|seksen|doksan|yüz|bin"
    r"|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|hundred|thousand)(?!\w)"
)
_CUT_MARGIN = 15
_CUT_MAX_TAIL = 20
_CELL_SEPARATOR = " | "
_LABEL_SEPARATOR = ": "
_PATH_SEPARATOR = " > "
_MAX_LABEL_LENGTH = 80
_ELLIPSIS_RE = re.compile(r"\s*(?:…|\.{3})\s*")

_CUT_MIXED_END_RE = re.compile(r"(?<![\d.,/])\d++[^\S\n]++\d{1,2}/\s*$")

Form = Callable[[str], str]
# Biçim, çizginin çevresindeki boşluğu siler: "2 -5" (eksi beş) "2-5" (aralık) olur. Sayıdan sonra
# boşlukla ayrılıp rakama bitişik yazılan çizgi işarettir; biçimden önce, rakam olmayan bir imle
# önündeki sayıdan ayrılır. Kaynağa ve alıntıya aynı uygulanır.
_SPACED_MINUS_RE = re.compile(rf"(?<=\d)\s+(?=[{MINUS_SIGNS}]\d)")
_SPACED_MINUS_MARK = " \ue000"


def _keeping_spaced_minus(form: Form) -> Form:
    return lambda text: form(_SPACED_MINUS_RE.sub(_SPACED_MINUS_MARK, text))


_FORMS: tuple[Form, ...] = (
    _keeping_spaced_minus(quote_form),
    _keeping_spaced_minus(markdown_plain_form),
)


def _in_number(text: str, position: int) -> bool:
    """Konumdaki karakter bir sayının parçası mı: rakam ya da rakamdan hemen önceki bağlayıcı.

    Bağlayıcılar: eksi işareti (önünde rakam olmayan çizgi; aralıktaki çizgi, "10-14", işaret
    değildir), ondalık ayraç ("0,5" ve baştaki ".5"; "…5" değil) ve iki rakam arasındaki kesir
    çizgisi ("1/5").
    """
    if not 0 <= position < len(text):
        return False
    character = text[position]
    if character.isdigit():
        return True
    if position + 1 >= len(text) or not text[position + 1].isdigit():
        return False
    before = text[position - 1] if position else ""
    if character in MINUS_SIGNS:
        return not before.isdigit()
    if character in ".,":
        return before not in (".", ",")
    return character == "/" and before.isdigit()


def _cuts_number(text: str, boundary: int) -> bool:
    return _in_number(text, boundary - 1) and _in_number(text, boundary)


def contains_whole(haystack: str, needle: str, cut_end: bool = False) -> bool:
    """Metinde geçer, ama bir sayının ortasından başlamaz ya da bitmez ("4", "74" içinde yok).

    Karma kesir ("14 3/4") tek sayıdır: alıntı tam kısmında bitemez, kesrinden başlayamaz.

    cut_end: alıntı uzunluk sınırında kesilmiş; sonunda kalan kesir çizgisi ("… XL: 16 1/")
    sayıyı bölmüş sayılmaz. Çizgiden önceki rakamlar kaynakta birebir yazar.
    """
    open_end = cut_end and needle.endswith("/")
    mixed = [match.span() for match in MIXED_RE.finditer(haystack)]

    def cuts(boundary: int) -> bool:
        return _cuts_number(haystack, boundary) or any(a < boundary < b for a, b in mixed)

    start = haystack.find(needle)
    while start >= 0:
        if not cuts(start) and (open_end or not cuts(start + len(needle))):
            return True
        start = haystack.find(needle, start + 1)
    return False


def labeled_cells(line: str, last: bool = False) -> list[tuple[str, str]]:
    """Tablo satırının "Başlık: değer" hücreleri. last: başlığın kendisinde ": " olabilir
    ("100: White // Venom Red: Venom Red 690"); değer son ": "den sonrasıdır."""
    cells = []
    for part in (piece.strip() for piece in line.split(_CELL_SEPARATOR)):
        split = part.rpartition if last else part.partition
        label, separator, value = split(_LABEL_SEPARATOR)
        if separator and len(label) <= _MAX_LABEL_LENGTH:
            cells.append((label.strip(), value.strip()))
    return cells


def _field_matches(quote: str, source: str, form: Form) -> bool:
    label, separator, value = quote.strip().partition(_LABEL_SEPARATOR)
    value = value.strip()
    if not separator or not value or "|" in value or "|" in label:
        return False
    wanted_label, wanted_value = form(label), form(value)
    return any(
        form(cell_label) == wanted_label and contains_whole(form(cell_value), wanted_value)
        for line in source.splitlines()
        for cell_label, cell_value in labeled_cells(line)
    )


def _carries_values(tail: str, written_tail: str, language: str) -> bool:
    """Denetlenmeyen kuyrukta sayı, yazıyla sayı ya da teknik ad olamaz; olursa kanıt sayılırdı.

    Yazıyla sayı alıntının yazıldığı hâlinden okunur: küçük harfe indirmek "İki" ve "ALTI"
    sözcüklerini tanınmaz kılar.
    """
    return (
        any(character.isdigit() for character in tail)
        or bool(identifiers_in(tail))
        or bool(word_numbers(written_tail) | turkish_tens(written_tail, language))
        or bool(_LARGE_NUMBER_WORD_RE.search(turkish_lower(written_tail)))
    )


def _written_tail(quote: str, normalized_words: list[str], head_count: int) -> str:
    """Alıntının yazıldığı hâlinden kuyruğu kapsayan son sözcükler.

    Biçim sözcük sayısını değiştirebilir (vurgu işareti, çizgi çevresi); fark kadar fazla
    sözcük alınır, kuyruk dışarıda kalmaz.
    """
    written_words = quote.split()
    tail_count = len(normalized_words) - head_count
    extra = max(0, len(written_words) - len(normalized_words))
    return " ".join(written_words[-(tail_count + extra) :])


def _at_limit(quote: str) -> bool:
    """Alıntı kesilebildiği uzunlukta mı: düz metinde istemin sınırına, hücreli alıntıda ayrıca
    şemanın sınırına dayanmışsa. İkisinin arasında alıntıyı kesen bir sınır yoktur (kararlar
    0055); orada sonu bozuk alıntı hoşgörülmez."""
    length = len(quote)
    if length > QUOTE_LIMIT:
        return _CELL_SEPARATOR in quote and length >= ROW_QUOTE_LIMIT - _CUT_MARGIN
    return length >= QUOTE_LIMIT - _CUT_MARGIN


def _cut_prefix_matches(quote: str, normalized_source: str, form: Form, language: str) -> bool:
    """Uzunluk sınırına dayanıp sonu bozulan alıntının başı kaynakla örtüşüyorsa kabul eder."""
    if not _at_limit(quote):
        return False
    normalized = form(quote)
    words = normalized.split(" ")
    for count in range(len(words) - 1, 0, -1):
        head = " ".join(words[:count])
        if contains_whole(normalized_source, head):
            tail = normalized[len(head) :]
            written_tail = _written_tail(quote, words, count)
            return len(tail) <= _CUT_MAX_TAIL and not _carries_values(tail, written_tail, language)
    return False


def _matches(quote: str, source: str, form: Form, language: str) -> bool:
    without_citation = CUT_CITATION_RE.sub("", quote)
    normalized_quote = form(without_citation)
    if not normalized_quote:
        return False
    normalized_source = form(source)
    return (
        contains_whole(normalized_source, normalized_quote, cut_end=_at_limit(quote))
        or _field_matches(without_citation, source, form)
        or _cut_prefix_matches(quote, normalized_source, form, language)
    )


def quote_matches(quote: str, source: str, language: str) -> bool:
    """language: kaynağın (belgenin) dili.

    Model JSON'da tırnağı bazen HTML varlığı yazar (`58.6&quot;`); alıntı çözülmüş hâliyle de
    denenir. Kaynakla birebir eşleşme şartı değişmez.
    """
    quotes = dict.fromkeys((quote, html.unescape(quote)))
    return any(_matches(text, source, form, language) for text in quotes for form in _FORMS)


def quote_pieces(quote: str) -> list[str]:
    """ "…" (ya da "...") ile birleştirilmiş alıntının parçaları. Sondaki "…" alıntının sınırda
    kesildiğini gösterir: parça değildir, atılır. Yalnız alıntı bütün hâliyle eşleşmezse
    kullanılır; kaynağın kendi "..." yazımı bütün hâlinde eşleşir."""
    return [piece for piece in _ELLIPSIS_RE.split(quote.strip()) if piece.strip()]


def without_cut_fraction(quote: str) -> str:
    """Alıntının dayanak olarak okunan hâli: parçanın sonunda kesir çizgisinde kesilmiş karma
    kesir ("… XL: 16 1/", ardında "…" ya da kesik atıf olsa da) atılır; tamamı okunmamış değerin
    tam kısmı ("16") dayanak olmaz."""
    pieces = _ELLIPSIS_RE.split(CUT_CITATION_RE.sub("", quote))
    return " … ".join(_CUT_MIXED_END_RE.sub("", piece) for piece in pieces)


def pieces_match(pieces: Sequence[str], source: str, language: str) -> bool:
    """Her parça kendi başına birebir eşleşir ve parçalar kaynakta yazıldıkları sırayla geçer."""
    if not pieces or not all(quote_matches(piece, source, language) for piece in pieces):
        return False
    for form in _FORMS:
        text, start = form(source), 0
        for piece in pieces:
            found = text.find(form(piece), start)
            if found < 0:
                break
            start = found + len(form(piece))
        else:
            return True
    return False


def starts_cell(piece: str, source: str) -> bool:
    """Parça bir tablo hücresinin başından başlar: değer etiketinden koparılmamıştır
    ("Beden M: 74,0" olur, "74,0" ya da "M: 74,0"ın sonu olmaz)."""
    for form in _FORMS:
        text, wanted = form(source), form(piece)
        found = text.find(wanted) if wanted else -1
        while found >= 0:
            if found == 0 or text[:found].rstrip().endswith("|"):
                return True
            found = text.find(wanted, found + 1)
    return False


def _cell_readings(cells: Sequence[str], form: Form) -> list[set[str]]:
    """Satırın her hücresinin alıntıda kabul edilen yazımları: hücrenin tamamı ya da başlık
    yolunun (" > ") baştaki katları atılmış hâli. Kat atılmış hâlde yaprak etiket ve değerin
    tamamı kalır ve kalan etiket satırda tek bir hücreye aittir: "Lot Size: 10,001-35,000"
    olur; satırda iki "Sample Pull" varsa "Sample Pull: 315" olmaz (atılan kat değeri ayırır)."""
    shortened: list[list[tuple[str, str]]] = []
    owners: dict[str, set[int]] = {}
    for index, cell in enumerate(cells):
        # Hücrenin tamamının etiketi de sayılır: satırda düz "Sample Pull: 200" varsa
        # "X > Sample Pull: 315"in "Sample Pull" okuması tek hücreye ait değildir.
        whole_label, separator, _ = cell.rpartition(_LABEL_SEPARATOR)
        if separator and whole_label.strip():
            for k, _segment in enumerate(whole_label.split(_PATH_SEPARATOR)):
                label = _PATH_SEPARATOR.join(whole_label.split(_PATH_SEPARATOR)[k:])
                owners.setdefault(form(label), set()).add(index)
        segments = cell.split(_PATH_SEPARATOR)
        rests = (_PATH_SEPARATOR.join(segments[k:]) for k in range(1, len(segments)))
        shortened.append(
            [
                (form(rest), form(label))
                for rest in rests
                for label, separator, value in [rest.rpartition(_LABEL_SEPARATOR)]
                if separator and label.strip() and value.strip()
            ]
        )
    return [
        {form(cell)} | {text for text, label in readings if owners[label] == {index}}
        for index, (cell, readings) in enumerate(zip(cells, shortened, strict=True))
    ]


def skipped_cells(quote: str, source: str) -> list[str] | None:
    """Tablo satırından hücre atlayarak " | " ile birleştirilmiş alıntı: her parça kaynağın
    AYNI satırındaki tek bir hücrenin kabul edilen yazımıyla (`_cell_readings`) birebir eşleşir
    ve parçalar hücre sırasıyla gelir. Aradaki hücrelerin atlanması "…" gibi sayılır. Döner:
    parçaların karşılığı olan hücrelerin kaynaktaki tam metni; bir parça hücrenin yarısıysa,
    başka satırdansa ya da birden çok hücreye uyuyorsa None (alıntı bugünkü gibi reddedilir)."""
    parts = [part.strip() for part in quote.split(_CELL_SEPARATOR)]
    if len(parts) < 2 or not all(parts):
        return None
    for line in source.splitlines():
        cells = [cell.strip() for cell in line.split(_CELL_SEPARATOR)]
        for form in _FORMS:
            readings = _cell_readings(cells, form)
            chosen: list[str] = []
            last = -1
            for part in parts:
                wanted = form(part)
                owners = [i for i, accepted in enumerate(readings) if wanted in accepted]
                if len(owners) != 1 or owners[0] <= last:
                    break
                last = owners[0]
                chosen.append(cells[last])
            else:
                return chosen
    return None

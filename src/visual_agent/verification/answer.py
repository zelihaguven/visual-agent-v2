"""Model cevabının kaynaklara karşı öğe öğe denetimi."""

import re
from collections import Counter
from collections.abc import Mapping

from visual_agent.domain.answer import (
    MIN_CLARIFY_OPTIONS,
    AnswerKind,
    AnswerVerification,
    ItemCheck,
    ModelAnswer,
    ModelItem,
    PromptSource,
    VerificationStatus,
)
from visual_agent.domain.messages import Message, localized
from visual_agent.verification.qualifier import (
    DocumentLabels,
    Qualifiers,
    QuotedParts,
    build_qualifiers,
    cell_bond_problems,
    quoted_parts,
)
from visual_agent.verification.quote import (
    contains_whole,
    labeled_cells,
    quote_matches,
    skipped_cells,
)
from visual_agent.verification.text import (
    FOREIGN_SCRIPT_RE,
    TOLERANCE_RE,
    canon_chars,
    canonical_number,
    compact_identifier,
    contains_token,
    header_units,
    identifiers_in,
    list_marks,
    measures_in,
    model_numbers,
    normalize,
    numbers_in,
    numbers_with_next_word,
    prefixed_codes_in,
    turkish_lower,
    turkish_tens,
    word_numbers,
)

Sources = Mapping[int, PromptSource]
_NAME_JOINERS = re.compile(r"[-_]")
_CELL_SPLIT = re.compile(r"\s*\|\s*")  # alıntıda ayraç boşluksuz da yazılabilir
ABSENCE_CLAIM = "cümle belgede olmayan bir bilgiyi iddia ediyor"
_NEGATED = r"(?:m[ae][mdy]\w*|m[ıiuü]yor\w*)"
"""Türkçe olumsuzluk eki ve ardından gelen ek: -memiş, -medi, -meyen, -miyor. Olumlu
"belirtilmiş", "belirtilmekte", ad olan "belirtilmesi" ve genel yasak bildiren geniş zaman
("izin verilmez", "yapılamaz") bu kalıba girmez."""
_ABSENCE_RE = re.compile(
    rf"\b(?:belirtil|yer\s+al|bulun|geç|tanımlan|açıklan){_NEGATED}"
    r"|\bbulunam[aı]\w*"
    r"|\bmevcut\s+değil\w*"
    r"|\b(?:bilgi|kayıt|veri|değer)\w*\s+yok\w*"
    r"|\bnot\s+(?:specified|mentioned|stated|provided|given|indicated|listed|included|found"
    r"|available|defined|documented)\b"
    r"|\b(?:does|do|did)\s+not\s+(?:specify|mention|state|provide|include|contain|indicate|list)\b"
    r"|\bno\s+(?:information|mention|data|record)\b"
    r"|\bunspecified\b"
)
"""Belgenin bir şeyi içermediğini söyleyen kalıplar (dil düzeyi, Türkçe ve İngilizce)."""
_SOURCE_TALK_RE = re.compile(
    r"\b(?:kaynak(?:lar)?[dt]a|belge(?:ler)?de|dok[uü]man(?:lar)?da)\b"
    r"|\b(?:the|this|these)\s+(?:documents?|sources?)\b"
)
"""Cümlenin belgenin içeriğini değil, belgenin kendisini anlattığını gösteren sözler."""
# "bir" ve "one" çoğu zaman sayı değil, belirsiz tanımlıktır; cümlede sayı sayılmaz.
_ARTICLE_NUMBERS = {"1"}


def _quote_problems(parts: QuotedParts, unmatched: list[int]) -> list[str]:
    """Alıntı kaynakta birebir eşleşir (`quoted_parts`). Cümle birden çok parçaya dayanıyorsa
    parçaların hepsi aynı kaynaktan olmalı (kararlar, "Ayrık alıntı"); hücre başı hücre bağında."""
    problems = [f"alıntı [{number}] kaynakta birebir değil" for number in unmatched]
    if len({source.number for source, _ in parts}) > 1:
        problems.append("alıntılar farklı kaynaklardan birleştirilmiş")
    return problems


def _single_source_items(item: ModelItem, sources: Sources) -> list[ModelItem]:
    """Aynı alıntı metni aynı belgenin birden çok parçasında geçiyorsa (tekrarlanan cümle), öğenin
    yalnız bir kaynağa dayanan hâlleri; değilse boş. Cümle her kaynakla tek başına doğrulanır:
    kaynaklar arasında ad ve değer birleştirilemez, alıntı kaynakların hepsinde birebirdir."""
    quoted = {
        number: frozenset(normalize(q.text) for q in item.quotes if q.source_no == number)
        for number in sorted({q.source_no for q in item.quotes})
    }
    titles = {sources[number].title if number in sources else "" for number in quoted}
    if len(quoted) < 2 or len(set(quoted.values())) > 1 or len(titles) > 1 or "" in titles:
        return []
    return [
        item.model_copy(update={"quotes": tuple(q for q in item.quotes if q.source_no == number)})
        for number in quoted
    ]


def _code_source(item: ModelItem, sources: Sources) -> PromptSource | None:
    source = None if item.code_source_no is None else sources.get(item.code_source_no)
    return source if source is not None and source.is_code else None


def code_source_number(item: ModelItem, sources: Sources) -> int | None:
    """Komutun gösterileceği kaynak: açık referans ya da komutun tamamını kapsayan alıntı."""
    if item.code_source_no is not None:
        return item.code_source_no
    for quote in item.quotes:
        source = sources.get(quote.source_no)
        if (
            source is not None
            and source.is_code
            and normalize(quote.text) == normalize(source.text)
        ):
            return quote.source_no
    return None


def _ocr_problems(item: ModelItem, sources: Sources, asked: str = "") -> list[str]:
    """Belirsiz okunan değer ne alıntıda ne cümlede geçebilir: satırın bağlamından ya da
    başlıktan gelen kod alıntılanmadan cümleye yazılabiliyor (satır bağlamı ve bölüm adı
    cümlenin teknik adlarına izin verir). Tek istisna: işaretin hücresi okumada biliniyorsa ve
    yalnız alıntıda geçiyorsa (`_certain_cells_carry`)."""
    numbers = [quote.source_no for quote in item.quotes]
    if item.code_source_no is not None:
        numbers.append(item.code_source_no)
    texts = [normalize(text) for text in (item.text, *(quote.text for quote in item.quotes))]
    uncertain: set[str] = set()
    for number in dict.fromkeys(numbers):
        source = sources.get(number)
        if source is None:
            continue
        found = {
            token
            for token in source.ocr_uncertain
            if any(contains_token(text, normalize(token)) for text in texts)
        }
        if found and not _certain_cells_carry(item, source, asked):
            uncertain |= found
    return [f"OCR değeri belirsiz: {sorted(uncertain)}"] if uncertain else []


_VALUE_RE = re.compile(r"\d+(?:[.,]\d+)*(?:\s+\d+/\d+|/\d+)?")
_STANDALONE_VALUE_RE = re.compile(rf"(?<![^\W\d_]){_VALUE_RE.pattern}(?![^\W\d_])")
_NUMERIC_CELL_RE = re.compile(r"[\d\s.,/%+±<>≤≥-]*\d[\d\s.,/%+±<>≤≥-]*")
_NUMBER_STEMS = re.findall(
    r"\S+",
    "sıfır bir iki üç dört beş altı yedi sekiz dokuz on yirmi otuz kırk elli altmış yetmiş seksen"
    " doksan yüz bin milyon buçuk çeyrek yarım eksi artı negatif zero one two three four five six"
    " seven eight nine ten eleven twelve twenty thirty forty fifty sixty seventy eighty ninety"
    " hundred thousand million half quarter minus plus negative",
)
"""Sayının ya da işaretin yazıyla söylenişinin başları: muafiyet bunları içeren cümlede
uygulanmaz (yazıyla söylenen değer sayı denetimine girmez; "eksi bir çeyrek")."""
_PLAIN_WORDS = frozenset(
    re.findall(
        r"\S+",
        "değer değeri değerdir ölçü ölçüsü ölçüsüdür olarak ve ile için bu dir dır dur dür tir tır"
        " tur tür the is of for in at and value size it its",
    )
)
"""Cümlenin kaynakta ya da soruda geçmesi gerekmeyen sözcükleri (beyaz liste, sayı ya da işaret
anlatmaz). Muafiyet cümlenin bütün sözcüklerini bilinen bir yere bağlar: kara liste ("sıfır",
"below", "ters yönde") kapanmıyordu (0054 ve bu kararın ilk incelemesi)."""
_PLAIN_FOLDED = frozenset(turkish_lower(word, merge_dotless_i=True) for word in _PLAIN_WORDS)
_SUFFIX_PREFIX = 5
"""Türkçe ekli yazım: iki sözcük en az bu kadar harfle aynı başlıyorsa aynı sayılır
("bedeninde" ~ "bedende")."""
_NAME_WORD_MIN = 3


def _values(text: str, pattern: re.Pattern[str] = _VALUE_RE) -> list[str]:
    """Metindeki sayısal değerler, işaretsiz: "-1 1/4" → "1 1/4", "3,201-10,000" → iki değer."""
    found = []
    for match in pattern.finditer(canon_chars(text)):
        whole, _, fraction = match.group(0).partition(" ")
        number = canonical_number(whole) if "/" not in whole else whole
        found.append(f"{number} {fraction.strip()}".strip())
    return found


def _magnitudes(value: str) -> set[str]:
    """Belirsiz hücre değerinin bütünü ve parçaları ("1 1/4" → "1 1/4", "1", "1/4")."""
    found = _values(value)
    digits = {canonical_number(n) for v in found for n in re.findall(r"\d+", v)}
    return {*found, *(part for v in found for part in v.split()), *digits}


def _starts_with_stem(text: str, stems: list[str]) -> bool:
    """Sözcük köklerden biriyle başlıyor mu; ikisi de ı/i katlanır (doğrulayıcının soru metni
    katlanmış gelir: "sıfır" → "sifir")."""
    folded = [_fold(stem) for stem in stems]
    return any(word.startswith(stem) for word in _words(text) for stem in folded)


def _fold(text: str) -> str:
    return turkish_lower(text, merge_dotless_i=True)


def _certain_cells_carry(item: ModelItem, source: PromptSource, asked: str) -> bool:
    """Belirsiz işaret yalnız alıntıda, komşu bir hücrede (0054'ün okuma yolu; günlük 2704:
    satırın tolerans hücresi belirsiz, sorulan beden hücresi kesin). Hepsi tutmalı, yoksa
    bugünkü gibi gizlenir:
    - işaretin hücreleri okumada biliniyor ve satırın her işareti bu hücrelerde;
    - işaretli her hücre sayısal bir değer hücresi ("Başlık: sayı"), satırın ilk hücresi değil
      (satır adı ve etiket belirsizse gizler);
    - hiçbir belirsiz sözcük cümlede yok; cümle ve soru sayıyı yazıyla söylemiyor, cümle işaretli
      hücrenin başlığını anmıyor;
    - cümlenin her sayısı ya belgenin adında ya da bu kaynağın alıntılanmış kesin hücrelerinde, o
      hücrenin başlığı cümlede anılarak geçiyor; kaç kez söylendiyse en az o kadar hücrede;
    - cümledeki ve sorudaki hiçbir sayı işaretli hücrenin değeri ya da onun bir parçası değil;
      sorunun her sayısı kaynağın kesin hücrelerinde ya da belgenin adında (satırı belirsiz bir
      hücreyle seçen soru; "5000 adetlik lot", aralık belirsiz);
    - cümlenin her sözcüğü bilinen bir yerde (`_words_grounded`), soru satırı kesin harfli bir
      hücresiyle anıyor (`_row_named`), sorunun rakamlı sözcükleri kaynakta
      (`_question_codes_known`)."""
    cells = source.ocr_uncertain_cells
    if not (cells and source.is_table_row) or item.code_source_no == source.number:
        return False
    marked_cells = {normalize(cell) for cell in cells}
    sentence = normalize(item.text)
    if any(
        contains_token(sentence, normalize(token))
        or not any(contains_token(cell, normalize(token)) for cell in marked_cells)
        for token in source.ocr_uncertain
    ):
        return False
    rows = [_CELL_SPLIT.split(line) for line in source.text.splitlines() if line.strip()]
    headers = _value_cell_headers(cells, {normalize(parts[0]) for parts in rows})
    if headers is None or _starts_with_stem(f"{item.text} {asked}", _NUMBER_STEMS):
        return False
    words = [w for header in headers for w in _words(header) if len(w) >= 2]
    if _starts_with_stem(item.text, words):
        return False
    marked = {value for cell in cells for value in _magnitudes(cell.rpartition(": ")[2])}
    certain = [part for parts in rows for part in parts if normalize(part) not in marked_cells]
    named = f"{source.title} {source.context}"
    known = set(_values(" ".join([*certain, named])))
    return (
        not marked.intersection(_values(item.text))
        and all(value not in marked and value in known for value in _values(asked))
        and _said_values_backed(item, source.number, certain, set(_values(named)))
        and _words_grounded(item.text, [*certain, named, asked])
        and _row_named(asked, certain)
        and _question_codes_known(asked, " ".join([*certain, named]))
    )


def _words(text: str) -> list[str]:
    return re.findall(r"[^\W\d_]+", _fold(text))


def _same_word(word: str, other: str) -> bool:
    if word == other:
        return True
    shared = len(word) >= _SUFFIX_PREFIX and len(other) >= _SUFFIX_PREFIX
    return shared and word[:_SUFFIX_PREFIX] == other[:_SUFFIX_PREFIX]


def _words_grounded(sentence: str, places: list[str]) -> bool:
    """Cümlenin her sözcüğü kaynağın kesin hücrelerinde, belgenin adında, bölümde ya da soruda
    geçer ya da sayı ve işaret anlatmayan genel sözcüktür."""
    known = {word for place in places for word in _words(place)}
    return all(
        word in _PLAIN_FOLDED or any(_same_word(word, other) for other in known)
        for word in _words(sentence)
    )


def _row_named(asked: str, certain: list[str]) -> bool:
    """Soru satırı kesin, harfli bir değer hücresiyle anar (en az iki sözcüğüyle; tek sözcüklü
    hücrede o sözcükle). Anmıyorsa satır sıralamayla ya da belirsiz hücrenin değeriyle seçilmiş
    olabilir ("en küçük beden", "alt sapması en geniş ölçü")."""
    said = _words(asked)
    for part in certain:
        words = [w for w in _words(part.rpartition(": ")[2]) if len(w) >= _NAME_WORD_MIN]
        found = sum(any(_same_word(word, other) for other in said) for word in words)
        if words and found >= min(2, len(words)):
            return True
    return False


def _question_codes_known(asked: str, certain: str) -> bool:
    """Sorudaki rakamlı her sözcük ("6026417", "3XL", "6K") kaynağın kesin metninde ya da
    belgenin adında bütün sözcük olarak geçer (tire sözcük sınırıdır: "6026417-SS28")."""
    text = normalize(certain)
    return all(
        re.search(rf"(?<![^\W_]){re.escape(normalize(token))}(?![^\W_])", text)
        for token in re.findall(r"\w*\d\w*", asked)
    )


def _value_cell_headers(cells: tuple[str, ...], firsts: set[str]) -> list[str] | None:
    """İşaretli hücrelerin başlıkları; hücre sayısal değer hücresi değilse ("Başlık: sayı") ya
    da satırın ilk hücresiyse (satır adı) None."""
    headers = []
    for cell in cells:
        header, _, value = cell.rpartition(": ")
        if not header.strip() or not _NUMERIC_CELL_RE.fullmatch(value.strip()):
            return None
        if normalize(cell) in firsts:
            return None
        headers.append(header.rpartition(" > ")[2])
    return headers


def _said_values_backed(
    item: ModelItem, number: int, certain: list[str], in_name: set[str]
) -> bool:
    """Cümlenin belgenin adında olmayan her sayısı, bu kaynağın alıntılanmış kesin hücrelerinde
    başlığı cümlede anılarak ve söylendiği kadar kez geçer; böyle en az bir sayı vardır (cümlede
    sayı yoksa değeri taşıyan hücre belirlenemez)."""
    sentence = normalize(item.text)
    quoted = [normalize(quote.text) for quote in item.quotes if quote.source_no == number]
    available: Counter[str] = Counter()
    labels: dict[str, set[str]] = {}
    for part in certain:
        if not any(normalize(part) in quote for quote in quoted):
            continue
        header, _, value = part.rpartition(": ")
        for found in _values(value):
            available[found] += 1
            labels.setdefault(found, set()).add(header.rpartition(" > ")[2])
    said = Counter(
        value for value in _values(item.text, _STANDALONE_VALUE_RE) if value not in in_name
    )
    return bool(said) and all(
        available[value] >= times
        and any(label and contains_token(sentence, normalize(label)) for label in labels[value])
        for value, times in said.items()
    )


def _absence_problems(item: ModelItem, language: str) -> list[str]:
    """Cümle belgede bir şeyin olmadığını söylüyorsa doğrulanamaz: alıntı bir şeyin var olduğunu
    gösterebilir, olmadığını gösteremez. Bu iddia yalnız "bulunamadı" olarak verilebilir.
    Kaynaklardan söz eden ve denetlenecek sayı ya da kod taşımayan cümle de aynı sınıftandır
    ("Kaynaklarda sadece kalça için bilgi var"): kaynakların neyi kapsadığını alıntı gösteremez.
    İfade kaynağın kendi sözüyse (aynı tür ifade alıntıda geçiyorsa) cümle geçer."""
    text = turkish_lower(item.text)
    quotes = [turkish_lower(quote.text) for quote in item.quotes]
    patterns = [_ABSENCE_RE] + ([] if _values_in(item.text, language) else [_SOURCE_TALK_RE])
    for pattern in patterns:
        if pattern.search(text) and not any(pattern.search(quote) for quote in quotes):
            return [ABSENCE_CLAIM]
    return []


def _tolerance_problems(text: str, evidence: str) -> list[str]:
    problems = []
    flat = re.sub(r"\s+", "", text).replace(",", ".").lower()
    for match in TOLERANCE_RE.finditer(evidence):
        value, tolerance = canonical_number(match.group(1)), canonical_number(match.group(2))
        if value in numbers_in(text) and f"±{tolerance}" not in flat:
            problems.append(f"tolerans düşmüş: {match.group(0)}")
    return problems


# Dayanak parçaları: (metin, belgenin dili). Yazıyla sayı ve birim, parçanın kendi diliyle okunur.
Evidence = list[tuple[str, str]]


def _evidence(item: ModelItem, sources: Sources, code_source: PromptSource | None) -> Evidence:
    parts = [(q.text, sources[q.source_no].language) for q in item.quotes if q.source_no in sources]
    return parts + ([(code_source.text, code_source.language)] if code_source else [])


def _row_measures(line: str, language: str, spreads: bool = True) -> set[tuple[str, str]]:
    """Hücrenin sütun başlığındaki birim o hücreye sayılır; başka sütunun başlığı sayılmaz.
    Satırın ilk hücresindeki birim o hücrenin değerine, satırın bütün değerlerine ise yalnız ilk
    hücre rakamsız bir satır adıysa sayılır (devrik tablo: "Tork (Nm) | A-100: 12",
    "Değer: Tork (Nm) | A-100: 12"). İlk hücrenin başlığındaki ("Boy (cm): 170",
    "Pinch (mm):") ya da sayılı değerindeki ("Torque: 25 (Nm)") birim satıra yayılmaz.
    spreads=False: ilk hücre gerçekten satırın ilk hücresi değil (alıntı satırın ortasından
    başlıyor), birim yayılmaz. Ayraç boşluksuz da yazılabilir ("170|Ağırlık"); tam genişlikli
    parantez ve iki nokta ASCII gibi okunur."""
    cells = _CELL_SPLIT.split(line.strip())
    row_label = canon_chars(cells[0]).rpartition(":")[2]
    in_row = len(cells) > 1
    spread = (
        header_units(row_label, language)
        if spreads and in_row and not numbers_in(row_label)
        else set()
    )
    own = header_units(cells[0], language) if in_row else set()
    return {
        (number, unit)
        for index, cell in enumerate(cells)
        for label, value in labeled_cells(cell)
        for number in numbers_in(value)
        for unit in header_units(label, language) | (own | spread if index == 0 else spread)
    }


def _starts_a_row(quote: str, source: str) -> bool:
    """Alıntının ilk hücresi kaynakta bir satırın ilk hücresi mi (hücre atlanmış alıntıda da)?"""
    cells = skipped_cells(quote, source) or [_CELL_SPLIT.split(quote.strip())[0]]
    first = normalize(cells[0])
    return any(
        normalize(_CELL_SPLIT.split(line.strip())[0]) == first for line in source.splitlines()
    )


def _header_measures(item: ModelItem, sources: Sources) -> set[tuple[str, str]]:
    """Alıntıda ya da alıntıyı içeren kaynak satırında başlığından birim alan değerler. Satır adının
    birimi alıntıdan yalnız alıntı satırın başından başlıyorsa yayılır: hücrenin ortasından
    ("(Nm) | Speed: 1500") ya da başka hücreden başlayan alıntıda ilk hücreyi model seçer."""
    found: set[tuple[str, str]] = set()
    for quote in item.quotes:
        source, wanted = sources.get(quote.source_no), normalize(quote.text)
        if source is None:
            continue
        lines = [line for line in source.text.splitlines() if wanted in normalize(line)]
        spreads = _starts_a_row(quote.text, source.text)
        found |= _row_measures(quote.text, source.language, spreads)
        for line in lines:
            found |= _row_measures(line, source.language)
    return found


def _unit_problems(item: ModelItem, evidence: Evidence, sources: Sources) -> list[str]:
    """Cümlede sayının birimi alıntıda o sayıyla ya da sayının sütun başlığında yazılı olmalı."""
    allowed = {m for text, lang in evidence for m in measures_in(text, lang)}
    allowed |= _header_measures(item, sources)
    values = numbers_in(item.text)  # kodun içindeki rakam ("PNT-1126 S") değer değildir
    missing = sorted(
        f"{number} {unit}"
        for number, unit in measures_in(item.text, "")  # cümlede birim yazıldığı gibi
        if number in values and (number, unit) not in allowed
    )
    return [f"cümlede kaynakta yazmayan birim: {missing}"] if missing else []


def _stray_tens(text: str, language: str, backed: set[str], evidence: Evidence) -> set[str]:
    """Cümledeki Türkçe "on", dayanakta aynı sözcüğün önündeki "on" ya da 10 ile karşılanır
    ("on dakika" <-> "10 dakika"). "click on", "ON konumu", "10 mm" kanıt olamaz; "on beş"
    "10 adet ... beş" ile karşılanmaz. Ardında sözcük yoksa ("Süre on.") yalnız 10 aranır."""
    phrases = {phrase for part, lang in evidence for phrase in turkish_tens(part, lang)}
    phrases |= {phrase for part, _ in evidence for phrase in numbers_with_next_word(part)}
    return {
        value
        for value, following in turkish_tens(text, language)
        if ((value, following) not in phrases if following else value not in backed)
    }


def _asked_model_numbers(item: ModelItem, sources: Sources, user: str) -> set[str]:
    """Alıntılanan kaynağın belge adındaki model numarası ("6029322"), kullanıcı da söylediyse
    cümlede alıntısız geçebilir: değer değil, hangi belgeden söz edildiğidir.

    Yalnız adın tire ya da alt çizgiyle ayrılmış ilk parçası numaranın kendisiyse sayılır
    ("6029322-SS27-..."). Adın başka yerindeki sayı ("Klima-12000-BTU", "Sipariş-45000",
    "Klima 12000 BTU") bir değer olabilir. Başka belgenin numarası ya da kullanıcının
    söylemediği numara yine reddedilir."""
    titles = (sources[q.source_no].title for q in item.quotes if q.source_no in sources)
    heads = {_first_name_part(title) for title in titles}
    return {head for head in heads if head and model_numbers(head) == {head}} & numbers_in(user)


def _asked_cell_labels(item: ModelItem, sources: Sources, user: str) -> set[str]:
    """Alıntılanan tablo hücresinin başlığındaki sayı (varyant adı: renk yolu "001", sayısal beden
    "38"), kullanıcı da söylediyse cümlede alıntısız geçebilir: değer değil, hangi sütundan söz
    edildiğidir. Tutucu: her alıntı kaynağın tablo satırlarında tek bir hücrenin değerinde bütün
    sayı olarak geçmeli, bütün alıntılar aynı hücreye çıkmalı ve alıntılanan değer cümlede de
    yazılı olmalı (başlık sayısı değerin yerine yazılamaz). Aksi hâlde muafiyet yoktur."""
    sentence = normalize(item.text)
    cells: set[str] = set()
    for quote in item.quotes:
        source, wanted = sources.get(quote.source_no), normalize(quote.text)
        if source is None or not wanted or not contains_whole(sentence, wanted):
            return set()
        labels = [
            label
            for line in source.text.splitlines()
            if source.is_table_row or "|" in line
            for label, value in labeled_cells(line, last=True)
            if contains_whole(normalize(value), wanted)
        ]
        if len(labels) != 1:
            return set()
        cells.add(labels[0])
    return numbers_in(cells.pop()) & numbers_in(user) if len(cells) == 1 else set()


_LABELED_NUMBER_RE = re.compile(r"([^\W\d_]+)\s+(\d+(?:[.,]\d+)?)(?!\w)")


def _labeled_numbers(text: str) -> set[tuple[str, str]]:
    """Bir sözcük ve hemen ardındaki sayı: "Level 4" → ("level", "4")."""
    return {
        (turkish_lower(word, merge_dotless_i=True), canonical_number(number))
        for word, number in _LABELED_NUMBER_RE.findall(text)
    }


def _asked_labeled_numbers(item: ModelItem, sources: Sources, user: str) -> set[str]:
    """Kullanıcının bir sözcükle birlikte söylediği sayı ("Level 4"), cümlede ve alıntılanan
    parçanın bölüm yolunda aynı sözcükle geçiyorsa cümlede alıntısız geçebilir: değer değil,
    parçanın ait olduğu şeyin adıdır. Kanıt yalnız bölüm yoludur. Parça metni
    sayılmaz: aynı parçadaki başka satırın değeri ("Hat A: hız 120. Hat B: hız 90") kullanıcının
    önerdiği yanlış değeri ("Hat B hız 120 mi?") doğrulardı. Belge adı da sayılmaz."""
    wanted = _labeled_numbers(user) & _labeled_numbers(item.text)
    found: set[tuple[str, str]] = set()
    for quote in item.quotes:
        source = sources.get(quote.source_no)
        if source is not None and wanted:
            found |= _labeled_numbers(source.context.removeprefix(source.title))
    return {number for _, number in wanted & found}


def _first_name_part(title: str) -> str:
    """Adın ilk tire ya da alt çizgisinden önceki parçası; ayraç yoksa boş."""
    joiner = _NAME_JOINERS.search(title)
    return title[: joiner.start()].strip() if joiner else ""


def _token_problems(
    item: ModelItem, evidence: Evidence, sources: Sources, language: str, user: str = ""
) -> list[str]:
    """user: kullanıcının kendi metni (bu turun sorusu ve önceki turun denetlenmiş sözcükleri)."""
    problems = []
    joined = " ".join(text for text, _ in evidence)
    backed = numbers_in(joined) | word_numbers(joined)
    backed |= _asked_model_numbers(item, sources, user) | _asked_cell_labels(item, sources, user)
    backed |= _asked_labeled_numbers(item, sources, user)
    # Cümle başındaki "30. Gün" de değerdir; kaynağın liste numarası yalnız aynı numarayı aynı
    # sözcükle karşılar ("2. Bekleyin" adımı "2. Gün"ü karşılamaz).
    source_marks = list_marks(joined)
    listed = {n for n, w in list_marks(item.text) if n not in backed and (n, w) not in source_marks}
    stray_numbers = (
        (numbers_in(item.text) - backed)
        | listed
        | (word_numbers(item.text) - _ARTICLE_NUMBERS - backed)
        | _stray_tens(item.text, language, backed, evidence)
    )
    if stray_numbers:
        problems.append(f"cümlede kendi alıntısında olmayan sayı: {sorted(stray_numbers)}")
    # Alıntılanan tablo satırının kodu cümlede geçebilir: model değeri ("LG: 25") alıntılayıp
    # satırın kodunu (BW005) yazar. Başka satırın ya da kaynağın kodu yine reddedilir.
    cited = [
        f"{source.context} {source.text}" if source.is_table_row else source.context
        for source in (sources[q.source_no] for q in item.quotes if q.source_no in sources)
    ]
    allowed = {compact_identifier(value) for value in identifiers_in(" ".join([joined, *cited]))}
    stray_identifiers = {
        value for value in identifiers_in(item.text) if compact_identifier(value) not in allowed
    }
    if stray_identifiers:
        problems.append(f"cümlede kaynakta olmayan teknik ad: {sorted(stray_identifiers)}")
    stray_codes = prefixed_codes_in(item.text) - prefixed_codes_in(" ".join([joined, *cited]))
    if stray_codes:
        problems.append(f"cümlede kaynakta olmayan kod: {sorted(stray_codes)}")
    return problems


def _rests_on_ocr(item: ModelItem, sources: Sources) -> bool:
    """OCR ile okunan kaynaklar birebir teyit edilemez; cevap kısmi doğrulanmış sayılır."""
    numbers = [quote.source_no for quote in item.quotes]
    if item.code_source_no is not None:
        numbers.append(item.code_source_no)
    return any(number in sources and sources[number].from_ocr for number in numbers)


def verify_item(
    item: ModelItem, sources: Sources, language: str, qualifiers: Qualifiers | None = None
) -> ItemCheck:
    """Her sayı ve teknik ad, cümlenin kendi dayanağında bulunmalıdır; language cevabın dili.

    qualifiers cevap başına bir kez hesaplanır (kullanıcının sorusuyla); verilmezse soru
    bilinmiyor sayılır ve varyant adı yalnız cümlede aranır."""
    if qualifiers is None:
        qualifiers = build_qualifiers(sources, asked="")
    checks = [
        verify_item(single, sources, language, qualifiers)
        for single in _single_source_items(item, sources)
    ]
    if checks and all(check.ok for check in checks):
        return checks[0].model_copy(update={"from_ocr": any(c.from_ocr for c in checks)})
    parts, unmatched = quoted_parts(item, sources)
    problems = _quote_problems(parts, unmatched)
    code_source = _code_source(item, sources)
    if item.code_source_no is not None and code_source is None:
        problems.append(f"kod kaynağı [{item.code_source_no}] geçersiz")
    evidence = _evidence(item, sources, code_source)
    user = f"{qualifiers.asked} {qualifiers.previous}"
    problems += _ocr_problems(item, sources, user)
    problems += _token_problems(item, evidence, sources, language, user)
    problems += _tolerance_problems(item.text, " ".join(text for text, _ in evidence))
    problems += _absence_problems(item, language)
    problems += cell_bond_problems(item, sources, qualifiers, parts)
    units = _unit_problems(item, evidence, sources)
    problems += units
    if FOREIGN_SCRIPT_RE.search(item.text):
        problems.append("cümlede başka alfabeden karakter")
    numbers = tuple(quote.source_no for quote in item.quotes)
    return ItemCheck(
        ok=not problems and bool(item.text.strip()),
        from_ocr=_rests_on_ocr(item, sources),
        problems=tuple(problems),
        source_numbers=numbers
        + ((item.code_source_no,) if item.code_source_no is not None else ()),
        quote=_unit_only_quote(item, sources) if units and problems == units else None,
    )


def _unit_only_quote(item: ModelItem, sources: Sources) -> str | None:
    """Tek sorun kaynakta yazmayan birimse cümle yerine gösterilecek doğrulanmış alıntı.
    Hücre atlanmış alıntının parçaları " … " ile gösterilir: kullanıcı yan yana sanmasın.

    Başka sorunu olan cümleyi çağıran eler; alıntısı olmayan cümle için None. İkisinde de cümle
    eskisi gibi gizlenir.
    """
    if not item.quotes:
        return None
    return " … ".join(_shown(quote.text, sources.get(quote.source_no)) for quote in item.quotes)


def _shown(quote: str, source: PromptSource | None) -> str:
    if (
        source is None
        or not source.is_table_row
        or quote_matches(quote, source.text, source.language)
    ):
        return quote
    cells = skipped_cells(quote, source.text)
    return " … ".join(part.strip() for part in quote.split(" | ")) if cells else quote


def _values_in(text: str, language: str) -> set[str]:
    codes = {compact_identifier(value) for value in identifiers_in(text)} | prefixed_codes_in(text)
    words = word_numbers(text) | {value for value, _ in turkish_tens(text, language)}
    numbers = numbers_in(text) | (words - _ARTICLE_NUMBERS)
    return codes | numbers


def safe_clarify_question(question: str, user_question: str, language: str) -> str:
    """Netleştirme sorusu kaynağa karşı denetlenmez; kullanıcının söylemediği sayı ya da kod
    taşıyorsa ya da boşsa yerine sabit soru gelir."""
    said = _values_in(user_question, language) | {n for n, _ in list_marks(user_question)}
    values = _values_in(question, language) | {n for n, _ in list_marks(question)}
    if question.strip() and values <= said:
        return question
    return localized(Message.SAFE_CLARIFY, language)


def _verify_clarification(answer: ModelAnswer, sources: Sources) -> AnswerVerification:
    options = answer.clarify.options if answer.clarify else ()
    valid = tuple(dict.fromkeys(o.source_no for o in options if o.source_no in sources))
    if len(valid) < MIN_CLARIFY_OPTIONS or any(o.source_no not in sources for o in options):
        return AnswerVerification(
            status=VerificationStatus.FAILED, problems=("netleştirme seçenekleri geçersiz",)
        )
    return AnswerVerification(status=VerificationStatus.CLARIFY, clarify_options=valid)


def _final_status(checks: tuple[ItemCheck, ...]) -> VerificationStatus:
    if not checks or not all(check.ok for check in checks):
        return VerificationStatus.FAILED
    if any(check.from_ocr for check in checks):
        return VerificationStatus.PARTIAL
    return VerificationStatus.VERIFIED


def verify_answer(
    answer: ModelAnswer,
    sources: Sources,
    language: str,
    asked: str = "",
    previous: str = "",
    document_labels: DocumentLabels | None = None,
) -> AnswerVerification:
    """asked: kullanıcının bu turdaki sorusu; previous: önceki turun doğrulanmış sözcükleri;
    document_labels: kaynakların belgelerindeki bütün tablo satırı etiketleri (Kural E)."""
    if answer.kind is AnswerKind.NOT_FOUND:
        return AnswerVerification(status=VerificationStatus.NOT_FOUND)
    if answer.kind is AnswerKind.CLARIFY:
        return _verify_clarification(answer, sources)
    qualifiers = build_qualifiers(sources, asked, previous, document_labels)
    checks = tuple(verify_item(item, sources, language, qualifiers) for item in answer.items)
    problems = [problem for check in checks for problem in check.problems]
    if not checks:
        problems.append("cevap listesi boş")
    return AnswerVerification(
        status=_final_status(checks),
        items=checks,
        problems=tuple(dict.fromkeys(problems)),
    )

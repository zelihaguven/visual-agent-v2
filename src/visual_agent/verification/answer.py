"""Model cevabının kaynaklara karşı öğe öğe denetimi."""

import re
from collections import Counter
from collections.abc import Iterable, Mapping

from visual_agent.domain.answer import (
    MIN_CLARIFY_OPTIONS,
    OCR_UNCERTAIN,
    AnswerKind,
    AnswerVerification,
    ItemCheck,
    ModelAnswer,
    ModelItem,
    PromptSource,
    VerificationStatus,
)
from visual_agent.domain.messages import Message, assumption_notice, localized
from visual_agent.verification.qualifier import (
    DocumentLabels,
    Qualifiers,
    QuotedParts,
    assumed_codes,
    build_qualifiers,
    cell_bond_problems,
    quoted_parts,
    rival_codes,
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
    plus_minus_numbers,
    prefixed_codes_in,
    turkish_lower,
    turkish_tens,
    whole_values,
    word_numbers,
)

Sources = Mapping[int, PromptSource]
_NAME_JOINERS = re.compile(r"[-_]")
_CELL_SPLIT = re.compile(r"\s*\|\s*")  # alıntıda ayraç boşluksuz da yazılabilir
ABSENCE_CLAIM = "cümle belgede olmayan bir bilgiyi iddia ediyor"
ASSUMPTION_RIVAL = "varsayım: sorudaki kod cümlenin kaynağında yok, kaynaklarda başka sürümü var"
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


def _ocr_problems(item: ModelItem, sources: Sources) -> list[str]:
    """Belirsiz okunan değer ne alıntıda ne cümlede geçebilir: satırın bağlamından ya da
    başlıktan gelen kod alıntılanmadan cümleye yazılabiliyor (satır bağlamı ve bölüm adı
    cümlenin teknik adlarına izin verir)."""
    numbers = [quote.source_no for quote in item.quotes]
    if item.code_source_no is not None:
        numbers.append(item.code_source_no)
    tokens = {
        token for number in numbers if number in sources for token in sources[number].ocr_uncertain
    }
    texts = [normalize(text) for text in (item.text, *(quote.text for quote in item.quotes))]
    uncertain = sorted(
        token for token in tokens if any(contains_token(text, normalize(token)) for text in texts)
    )
    return [f"{OCR_UNCERTAIN}: {uncertain}"] if uncertain else []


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


def _whole_value_problems(text: str, evidence: Evidence) -> list[str]:
    """Kaynakta yazmayan değer: cümledeki değer dayanakta yalnız bir kesrin parçasıysa ("12" ile
    "12 1/4", "1/4" ile "1 1/4"; bütün olarak geçtiğinden çok söylenmişse de) ya da cümledeki
    ± dayanakta o sayıyla yazmıyorsa ("±2" ile "-2") eşleşme sayılmaz."""
    whole: Counter[str] = Counter()
    pieces: set[str] = set()
    for part, _ in evidence:
        part_whole, part_pieces = whole_values(part)
        whole += part_whole
        pieces |= part_pieces
    partial = sorted(v for v, n in whole_values(text)[0].items() if v in pieces and n > whole[v])
    problems = [f"cümledeki değer kaynakta daha uzun değerin parçası: {partial}"] if partial else []
    backed = {number for part, _ in evidence for number in plus_minus_numbers(part)}
    unsigned = sorted(plus_minus_numbers(text) - backed)
    return problems + ([f"cümledeki ± kaynakta yok: {unsigned}"] if unsigned else [])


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


def answer_assumption(model_term: str, assumed: Iterable[str], asked: str, language: str) -> str:
    """Cevabın varsayım uyarısı; varsayım yoksa boş. assumed: gösterilen cümlelerin kaynağında
    yazmayan sorudaki kodlar. Modelin yazdığı niteleyici yalnız soruda geçiyorsa adıyla anılır:
    sorunun dışından gelen sözcük ekrana çıkmaz, uyarı genel metinle verilir."""
    terms = list(dict.fromkeys(assumed))
    term = model_term.strip()
    if not terms and not term:
        return ""
    known = {turkish_lower(t) for t in terms}
    if term and turkish_lower(term) in turkish_lower(asked) and turkish_lower(term) not in known:
        terms.append(term)
    elif term and turkish_lower(term) not in known:
        terms = []
    return assumption_notice(language, terms)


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
        assumed = tuple(dict.fromkeys(code for check in checks for code in check.assumed))
        return checks[0].model_copy(
            update={"from_ocr": any(c.from_ocr for c in checks), "assumed": assumed}
        )
    parts, unmatched = quoted_parts(item, sources)
    problems = _quote_problems(parts, unmatched)
    code_source = _code_source(item, sources)
    if item.code_source_no is not None and code_source is None:
        problems.append(f"kod kaynağı [{item.code_source_no}] geçersiz")
    evidence = _evidence(item, sources, code_source)
    problems += _ocr_problems(item, sources)
    user = f"{qualifiers.asked} {qualifiers.previous}"
    problems += _token_problems(item, evidence, sources, language, user)
    problems += _tolerance_problems(item.text, " ".join(text for text, _ in evidence))
    problems += _whole_value_problems(item.text, evidence)
    problems += _absence_problems(item, language)
    problems += cell_bond_problems(item, sources, qualifiers, parts)
    assumed = assumed_codes(item, sources, qualifiers)
    rivals = rival_codes(assumed, qualifiers)
    if rivals:
        problems.append(f"{ASSUMPTION_RIVAL}: {list(assumed)} yerine kaynaklarda {rivals}")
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
        assumed=assumed,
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

"""Niteleyici denetimi: başka kaynağın adı ve düşen varyant (karar: doğrulayıcının son kuralı).

Kaynak metinleri yüklü belgelerin bugünkü parçalarından birebir (6013448, 6029322, CKT-7308).
"""

import json

import pytest

from visual_agent.ask.deps import AskRequest
from visual_agent.ask.steps import AskState, user_text
from visual_agent.ask.streaming import StreamAssembler
from visual_agent.domain.answer import AnswerKind, ItemCheck, ModelAnswer, ModelItem, PromptSource
from visual_agent.domain.result import ConversationContext
from visual_agent.verification.answer import verify_answer, verify_item
from visual_agent.verification.qualifier import (
    DocumentLabels,
    Qualifiers,
    build_qualifiers,
    table_labels,
)

SIZE_RANGE = "Sub Category | Sportstyle | Size Range | XS-4XL, SMT-4XLT"
CHART_SIZE_RANGE = (
    "Measurement Chart | 6013448-FW27-MMC-US | Chart Size Range | Apparel (XS-5XL) | "
    "Fit Type Regular"
)
LOGO_RED = (
    "Material Details: GR-SS27-9211/Left Chest Logo/High Solids Waterbase/ | Qty: 1.0000 | "
    "Usage: SEE UA GRAPHIC STANDARD PLACEMENT GUIDE - MEDIUM HEATHER | "
    "100: White // Venom Red: Venom Red 690"
)
LOGO_BLUE_HEADERLESS = (
    "GR-SS27-9211/Left Chest Logo/High Solids Waterbase/ | (boş) | 1.0000 | "
    "SEE UA GRAPHIC STANDARD PLACEMENT GUIDE - SOILD | (boş) | (boş) | Blue Haze 425"
)
BOM_HEADER = (
    "Material Details | Location | Qty | Usage | Only for Product Alternatives | "
    "100: White / / Venom Red | 001: Black / / Blue Haze"
)
THREAD = (
    "Material Details: TT-100156/ECO100 Recycled Thread or Gramax EcoVerde or Eco Flexo or Epic"
    " - Continuous Texturized Filament - Note Tex 21 and Tex 24 are interchangeable (Recycled "
    "version of TT-100107)/COATS or A&E or GUNZETAL-Tex 24//Approved/m | Qty: 130.0000 | Usage: "
    "BOTTOM FOR ALL SEWING UNLESS OTHERWISE NOTED. | 100: White // Venom Red: White 100 | "
    "001: Black // Blue Haze: Black 001"
)
WAIST = "Ebat: Bel | S: 38,0 | M: 40,0 | L: 42,0 | Tolerans (cm): 1,0"
INSEAM = "Ebat: İç paça | S: 73,5 | M: 75,5 | L: 77,5 | Tolerans (cm): 1,0"
OUTSEAM = "Ebat: Dış paça | S: 100,0 | M: 102,0 | L: 104,0 | Tolerans (cm): 1,0"


def _sources(*texts: str, language: str = "en", context: str = "") -> dict[int, PromptSource]:
    return {
        number: PromptSource(
            number=number, text=text, context=context, is_table_row=True, language=language
        )
        for number, text in enumerate(texts, start=1)
    }


def _item(text: str, quote: str, source_no: int = 1) -> ModelItem:
    return ModelItem.model_validate(
        {"metin": text, "alintilar": [{"kaynak_no": source_no, "metin": quote}]}
    )


def _check(
    text: str,
    quote: str,
    sources: dict[int, PromptSource],
    source_no: int = 1,
    asked: str = "",
    previous: str = "",
) -> ItemCheck:
    qualifiers = build_qualifiers(sources, asked, previous)
    return verify_item(_item(text, quote, source_no), sources, "tr", qualifiers)


D6 = _sources(SIZE_RANGE, CHART_SIZE_RANGE)
LOGO = _sources(LOGO_RED, LOGO_BLUE_HEADERLESS, BOM_HEADER)
LOGO_QUESTION = "6029322'de göğüs logosunun rengi ne?"


# --- 19 Kasım teşhisindeki dört cümle ---


def test_wrong_field_name_on_another_fields_value_is_hidden() -> None:
    check = _check("Chart Size Range değeri XS-4XL, SMT-4XLT.", "XS-4XL, SMT-4XLT", D6)
    assert not check.ok
    assert any("chart size range" in problem for problem in check.problems)


def test_wrong_colorway_name_is_hidden() -> None:
    text = "Black / Blue Haze renk yolunda göğüs logosu Venom Red 690."
    assert not _check(text, "Venom Red 690", LOGO, asked=LOGO_QUESTION).ok


def test_dropped_colorway_is_hidden() -> None:
    check = _check(
        "Göğüs logosunun rengi Venom Red 690.", "Venom Red 690", LOGO, asked=LOGO_QUESTION
    )
    assert not check.ok
    assert any("varyantı yok" in problem for problem in check.problems)


def test_cell_bond_reports_every_failed_condition_as_one_problem() -> None:
    """K2: Kural A, B ve D tek "hücre bağı" denetimidir; tutmayan koşulların hepsi yazılır."""
    text = "Black / Blue Haze renk yolunda göğüs logosu Venom Red 690."
    check = _check(text, "Venom Red 690", LOGO, asked=LOGO_QUESTION)
    (problem,) = check.problems
    assert problem.startswith("hücre bağı: ")
    assert "kaynağında olmayan ad" in problem
    assert "varyantı yok" in problem
    assert "varyant hücresi alıntıda değil" in problem


def test_numbered_wrong_colorway_stays_hidden() -> None:
    text = "001 Black / Blue Haze renk yolunda göğüs logosu Venom Red 690."
    assert not _check(text, "Venom Red 690", LOGO, asked=LOGO_QUESTION).ok


# --- Doğru cümleler geçer ---


@pytest.mark.parametrize(
    ("text", "quote", "source_no"),
    [
        ("Chart Size Range değeri Apparel (XS-5XL).", "Chart Size Range | Apparel (XS-5XL)", 2),
        ("Size Range değeri XS-4XL, SMT-4XLT.", "Size Range | XS-4XL, SMT-4XLT", 1),
    ],
)
def test_field_named_from_its_own_source_passes(text: str, quote: str, source_no: int) -> None:
    assert _check(text, quote, D6, source_no).ok


def test_colorway_named_from_its_own_row_passes() -> None:
    text = "100: White // Venom Red renk yolunda göğüs logosu Venom Red 690."
    quote = "100: White // Venom Red: Venom Red 690"
    assert _check(text, quote, LOGO, asked=LOGO_QUESTION).ok


@pytest.mark.parametrize(
    "colorway", ["Black / Blue Haze", "Black // Blue Haze", "Black / / Blue Haze"]
)
def test_colorway_spellings_match(colorway: str) -> None:
    sources = _sources(THREAD, BOM_HEADER)
    text = f"{colorway} renk yolunda TT-100156 ipliğinin rengi Black 001."
    assert _check(text, "001: Black // Blue Haze: Black 001", sources).ok


# --- Beden ---

SIZES = _sources(WAIST, INSEAM, OUTSEAM, language="tr")


def test_size_in_sentence_passes() -> None:
    assert _check("S beden bel 38,0.", "S: 38,0", SIZES).ok


def test_size_only_in_users_question_passes() -> None:
    assert _check("38,0", "S: 38,0", SIZES, asked="CKT-7308 S beden bel kaç?").ok


def test_dropped_size_is_hidden() -> None:
    check = _check("Bel 38,0.", "S: 38,0", SIZES, asked="CKT-7308 bel kaç?")
    assert not check.ok
    assert any("varyantı yok" in problem for problem in check.problems)


def test_size_in_question_must_be_the_values_own_column() -> None:
    sources = _sources("Ebat: Kalça | S: 40,0 | M: 42,0 | L: 44,0", language="tr")
    assert not _check("42,0", "M: 42,0", sources, asked="L beden kalça kaç?").ok


@pytest.mark.parametrize("asked", ["M.CODE alanında kalça kaç?", "SMT-4XLT kalça kaç?"])
def test_short_codes_match_whole_words_only(asked: str) -> None:
    sources = _sources("Ebat: Kalça | S: 40,0 | M: 42,0 | L: 44,0", language="tr")
    assert not _check("42,0", "M: 42,0", sources, asked=asked).ok


def test_value_equal_in_every_size_needs_no_size() -> None:
    sources = _sources("Dim: AB005 | XS: 1 3/4 | SM: 1 3/4 | MD: 1 3/4")
    assert _check("AB005 ölçüsü 1 3/4.", "SM: 1 3/4", sources).ok


def test_short_attribute_headers_are_not_variants() -> None:
    sources = _sources("Tip: Vida | Adet: 4 | Kod: VD-12", language="tr")
    assert _check("Vida için kod VD-12.", "Kod: VD-12", sources).ok
    assert _check("Vidadan 4 tane kullanılır.", "Adet: 4", sources).ok


# --- Türkçe büyük/küçük harf ---


@pytest.mark.parametrize(
    "text", ["S beden İÇ PAÇA 73,5.", "S beden IÇ PAÇA 73,5.", "S beden iç paça 73,5."]
)
def test_turkish_case_is_ignored(text: str) -> None:
    assert _check(text, "S: 73,5", SIZES, source_no=2).ok


@pytest.mark.parametrize("text", ["S beden DIŞ PAÇA 73,5.", "S beden dış paça 73,5."])
def test_measure_name_from_another_row_is_hidden(text: str) -> None:
    assert not _check(text, "S: 73,5", SIZES, source_no=2).ok


# --- Kural A'da bölüm yolu sayılmaz ---


def test_section_path_does_not_vouch_for_a_name() -> None:
    sources = _sources(SIZE_RANGE, CHART_SIZE_RANGE, context="6013448 · Chart Size Range")
    assert not _check("Chart Size Range değeri XS-4XL, SMT-4XLT.", "XS-4XL, SMT-4XLT", sources).ok


# --- Etiket kümesi cevap başına bir kez; soru yalnız kullanıcının metni ---


def test_qualifiers_built_once_per_answer(monkeypatch: pytest.MonkeyPatch) -> None:
    calls: list[str] = []

    def counted(
        sources: dict[int, PromptSource],
        asked: str,
        previous: str = "",
        document_labels: DocumentLabels | None = None,
    ) -> Qualifiers:
        calls.append(asked)
        return build_qualifiers(sources, asked, previous, document_labels)

    monkeypatch.setattr("visual_agent.verification.answer.build_qualifiers", counted)
    answer = ModelAnswer(
        kind=AnswerKind.ANSWER,
        items=(_item("S beden bel 38,0.", "S: 38,0"), _item("M beden bel 40,0.", "M: 40,0")),
    )
    verification = verify_answer(answer, SIZES, "tr", "bel kaç?")
    assert all(check.ok for check in verification.items)
    assert calls == ["bel kaç?"]


def test_stream_assembler_uses_the_users_question() -> None:
    # Sorudaki kod kaynağın bölüm adında: cümle varsayım değildir, rozetle açılır.
    sources = _sources(WAIST, INSEAM, OUTSEAM, language="tr", context="CKT-7308 ölçü föyü")
    assembler = StreamAssembler(sources, "tr", lambda event: None, "CKT-7308 S beden bel kaç?")
    item = '{"metin": "38,0", "alintilar": [{"kaynak_no": 1, "metin": "S: 38,0"}]}'
    content = f'{{"tur": "cevap", "cevap": [{item}]}}'
    assembler.feed(content, 0.1)
    assert [check.ok for _, check in assembler.verified] == [True]


def test_stream_assembler_uses_document_labels() -> None:
    """Arayüzün akış yolu da Kural E için belgenin bütün tablo satırlarını görür (#2598)."""
    sources = {1: PromptSource(number=1, text=CHART_SIZE_RANGE, is_table_row=True, title="Föy")}
    labels = {"Föy": table_labels([SIZE_RANGE])}
    quote = {"kaynak_no": 1, "metin": "Apparel (XS-5XL)"}
    content = json.dumps(
        {"tur": "cevap", "cevap": [{"metin": "Beden aralığı XS-5XL.", "alintilar": [quote]}]}
    )
    checks = []
    for given in (None, labels):
        assembler = StreamAssembler(sources, "tr", lambda event: None, "beden aralığı", "", given)
        assembler.feed(content, 0.1)
        checks.append([check.ok for _, check in assembler.verified])
    assert checks == [[True], []]  # gizlenen öğe açılmaz


def test_user_text_takes_only_grounded_words_from_the_previous_turn() -> None:
    request = AskRequest(
        "peki kalça?", context=ConversationContext(question="CKT-7308 L beden bel kaç?")
    )
    state = AskState(request=request, resolved_question="CKT-7308 M beden kalça kaç?")
    question, previous = user_text(state)
    assert question == "peki kalça?" and "l" in previous.split()
    assert "m" not in previous.split()  # modelin tamamladığı soru girmez
    assert "bel" not in previous.split()  # önceki turdan yalnız kod, sayı, beden


SIZES_WITH_PREFIX = _sources(
    "Ölçü noktası: İç paça | Beden S: 72,0 | Beden M: 74,0 | Beden L: 76,0 | Tolerans (cm): 0,5",
    language="tr",
)


def test_size_labels_with_shared_prefix_are_variants() -> None:
    asked = "PNT-1126 modelinde iç paça kaç?"
    assert not _check("İç paça 74,0.", "Beden M: 74,0", SIZES_WITH_PREFIX, asked=asked).ok
    assert _check("M beden iç paça 74,0.", "Beden M: 74,0", SIZES_WITH_PREFIX, asked=asked).ok


# --- İnceleme bulguları: doğru cümle gizlenmez, renk yolu numarası ad sayılmaz ---


@pytest.mark.parametrize(
    ("row", "text", "quote"),
    [
        ("Min: 10 | Max: 20", "Minimum basınç 10 bar.", "Min: 10"),
        ("Adet: 4 | Kod: 12", "Vidadan 4 tane kullanılır.", "Adet: 4"),
        ("Volt: 220 | Amp: 16", "Gerilim 220 V.", "Volt: 220"),
        ("Ön: 3 | Arka: 4", "Arkada 4 vida var.", "Arka: 4"),
        ("Karışım: 1:4 | Süre: 10:30", "Karışım oranı 1:4, süre 10:30.", "Karışım: 1:4"),
    ],
)
def test_attribute_columns_are_not_variants(row: str, text: str, quote: str) -> None:
    check = _check(text, quote, _sources(row, language="tr"))
    assert not any("varyant" in problem for problem in check.problems)


def test_prose_lines_are_not_names() -> None:
    sources = {
        1: PromptSource(number=1, text="Cihazı kapatın ve fişi çekin; bekleme süresi 5 dakika."),
        2: PromptSource(number=2, text="Cihazı kapatın"),
        3: PromptSource(number=3, text="Çalışma sıcaklığı"),
    }
    text = "Cihazı kapatın ve fişi çekin; bekleme süresi 5 dakika."
    assert _check(text, text, sources).ok


def test_colorway_number_inside_the_value_does_not_name_the_colorway() -> None:
    sources = _sources(THREAD, BOM_HEADER)
    check = _check(
        "TT-100156 ipliğinin rengi Black 001.", "001: Black // Blue Haze: Black 001", sources
    )
    assert not check.ok
    assert any("varyantı yok" in problem for problem in check.problems)


# --- Önceki turun bedeni: bu tur gruptan ad söylüyorsa önceki turun adı sayılmaz ---

PREVIOUS = "ckt-7308 l"  # önceki tur "CKT-7308 L beden bel kaç?" (is_grounded sözcükleri)


def test_previous_size_does_not_vouch_when_this_turn_names_another_size() -> None:
    check = _check("Bel 42,0.", "L: 42,0", SIZES, asked="peki M?", previous=PREVIOUS)
    assert not check.ok
    assert any("varyantı yok" in problem for problem in check.problems)


def test_this_turns_size_vouches_for_its_own_value() -> None:
    assert _check("Bel 40,0.", "M: 40,0", SIZES, asked="peki M?", previous=PREVIOUS).ok


def test_previous_size_still_counts_when_this_turn_names_no_size() -> None:
    assert _check(
        "Kalça 52,5.",
        "L: 52,5",
        _sources("Ebat: Kalça | S: 48,5 | M: 50,5 | L: 52,5 | Tolerans (cm): 1,0", language="tr"),
        asked="peki kalça?",
        previous=PREVIOUS,
    ).ok


def test_previous_colorway_does_not_vouch_when_this_turn_names_a_header_sibling() -> None:
    quote = "100: White // Venom Red: Venom Red 690"
    for asked in ("peki 001?", "peki Black / Blue Haze?"):
        check = _check("Göğüs logosu Venom Red 690.", quote, LOGO, asked=asked, previous="100")
        assert not check.ok, asked
    assert _check("Göğüs logosu Venom Red 690.", quote, LOGO, asked="peki?", previous="100").ok


# --- Kural C: çok hücreli alıntıda adı anılan hücrenin değeri ---

CELL_PROBLEM = "cümlede adı geçen hücrenin değeri değil"


@pytest.mark.parametrize(
    ("row", "text", "quote", "ok"),
    [
        # Sayısal ve tek sözcüklü etiketler (Kural B görmez): yanlış hücrenin değeri gizlenir.
        (
            "Ebat: İç paça | 38: 72,0 | 40: 74,0 | 42: 76,0",
            "40 beden iç paça 72,0.",
            "38: 72,0 | 40: 74,0",
            False,
        ),
        (
            "Ebat: İç paça | Small: 72,0 | Medium: 74,0",
            "Medium iç paça 72,0.",
            "Small: 72,0 | Medium: 74,0",
            False,
        ),
        ("Ebat: İç paça | S: 72,0 | M: 74,0", "M beden iç paça 72,0.", "S: 72,0 | M: 74,0", False),
        # Tek hücre alıntısı ve kendi hücresinin değeri geçer.
        ("Ebat: İç paça | 38: 72,0 | 40: 74,0", "40 beden iç paça 74,0.", "40: 74,0", True),
        (
            "Ebat: İç paça | 38: 72,0 | 40: 74,0",
            "40 beden iç paça 74,0.",
            "Ebat: İç paça | 38: 72,0 | 40: 74,0",
            True,
        ),
        # Öznitelik karışması da yakalanır; doğru eşleşme geçer.
        ("Min: 5 | Max: 10", "Max 5.", "Min: 5 | Max: 10", False),
        # İki adın değerleri yer değiştirmiş: ikisi de cümlede, ama her biri öbür adın yanında.
        (
            "Ebat: Bel | S: 38,0 | M: 40,0",
            "Bel ölçüsü S beden için 40,0, M beden için 38,0.",
            "S: 38,0 | M: 40,0",
            False,
        ),
        ("Ebat: Bel | S: 38,0 | M: 40,0", "Bel 40,0 S, 38,0 M.", "S: 38,0 | M: 40,0", False),
        ("Min: 5 | Max: 10", "Max 10.", "Min: 5 | Max: 10", True),
    ],
)
def test_value_must_sit_in_the_cell_the_sentence_names(
    row: str, text: str, quote: str, ok: bool
) -> None:
    check = _check(text, quote, _sources(row, language="tr"), asked="iç paça kaç?")
    assert check.ok is ok, check.problems


def test_sentence_naming_no_cell_is_left_to_the_other_rules() -> None:
    """Ad anılmayan çok hücreli alıntı bu kurala girmez; sayısal etiketlerde Kural B bakar."""
    sources = _sources("Ebat: İç paça | 38: 72,0 | 40: 74,0", language="tr")
    check = _check("İç paça 72,0.", "38: 72,0 | 40: 74,0", sources, asked="38 beden iç paça?")
    assert not any(CELL_PROBLEM in problem for problem in check.problems)


def test_short_code_inside_another_word_does_not_name_a_cell() -> None:
    sources = _sources("Kod: X | S: 72,0 | M: 74,0", language="tr")
    check = _check("M.CODE alanı 72,0.", "S: 72,0 | M: 74,0", sources)
    assert not any(CELL_PROBLEM in problem for problem in check.problems)


def test_non_numeric_attribute_cells_do_not_trigger_the_cell_rule() -> None:
    sources = _sources("Renk: Siyah | Malzeme: Pamuk | Gramaj: 180", language="tr")
    assert _check("Malzemesi pamuk.", "Renk: Siyah | Malzeme: Pamuk", sources).ok
    assert _check("Gramaj 180.", "Malzeme: Pamuk | Gramaj: 180", sources).ok


def test_year_columns_with_a_single_cell_sentence_pass() -> None:
    sources = _sources("Satış: Toplam | 2024: 120 | 2025: 140", language="tr")
    assert _check("2025 satışı 140.", "2025: 140", sources).ok
    assert _check("2025 satışı 140.", "2024: 120 | 2025: 140", sources).ok
    assert not _check("2025 satışı 120.", "2024: 120 | 2025: 140", sources).ok


@pytest.mark.parametrize(
    ("row", "text", "quote", "ok"),
    [
        # Satırın anahtarı (rakamsız) adı anılan hücre sayılmaz (n25'te gizlenen doğru cümleler).
        (
            "Beden: S | Etiket kodu: ETK-6154",
            "PNT-1126 S beden için ETK-6154 etiket kodu.",
            "Beden: S | Etiket kodu: ETK-6154",
            True,
        ),
        (
            "Beden: L | Etiket kodu: ETK-7827",
            "L beden etiketi ETK-7827'dir.",
            "Beden: L | Etiket kodu: ETK-7827",
            True,
        ),
        # Adı anılan hücrenin değeri de söylenince yan bilgi geçer.
        (WAIST, "M beden bel 40,0, tolerans 1,0.", WAIST, True),
        ("Volt: 220 | Amp: 5", "Volt 220, akım 5.", "Volt: 220 | Amp: 5", True),
        # İki hücreyi kendi değerleriyle anan cümle geçer.
        (
            "Ebat: İç paça | S: 72,0 | M: 74,0",
            "S beden 72,0, M beden 74,0.",
            "S: 72,0 | M: 74,0",
            True,
        ),
        (
            "Ebat: İç paça | 38: 72,0 | 40: 74,0",
            "38 beden 72,0, 40 beden 74,0.",
            "38: 72,0 | 40: 74,0",
            True,
        ),
        # Değer adından önce de yazılabilir.
        ("Ebat: Bel | S: 38,0 | M: 40,0", "Bel 38,0 (S) ve 40,0 (M).", "S: 38,0 | M: 40,0", True),
        # Bir değer başka hücrenin değerinin içinde de geçer ("24", "24 1/2"in başı): her konum
        # birden çok hücreye ait olabilir (6026411 s.14, günlük 2718).
        (
            "Dim: BL005 | XS: 24 | SM: 24 1/2",
            "SM beden 24 1/2, XS beden 24.",
            "XS: 24 | SM: 24 1/2",
            True,
        ),
        # Aralıkların ortak ucu ve aynı değerli iki hücre.
        ("Ebat: Bel | S: 38-40 | M: 40-42", "S 38-40, M 40-42.", "S: 38-40 | M: 40-42", True),
        ("Ebat: Bel | S: 40,0 | M: 40,0", "S beden 40,0, M beden 40,0.", "S: 40,0 | M: 40,0", True),
        # Renk yolu: etiket numarası değerin içinde de geçer.
        (THREAD, "100 renk yolunda iplik White 100.", THREAD, True),
        (THREAD, "100 renk yolunda iplik Black 001.", THREAD, False),
        # Rakamsız ad hücresi ("Ebat: Bel") tek başına kuralı tetiklemez.
        (WAIST, "Ebat bel, M beden 40,0.", WAIST, True),
    ],
)
def test_correct_sentences_pass_the_cell_rule(row: str, text: str, quote: str, ok: bool) -> None:
    check = _check(text, quote, _sources(row, language="tr"))
    assert (not any(CELL_PROBLEM in problem for problem in check.problems)) is ok, check.problems


# --- Kural B: salt sayısal kardeş etiketler varyanttır (Kural C'nin 1. sınırı, sayısal) ---

VARIANT_PROBLEM = "cümlede değerin varyantı yok"
NUMERIC_SIZES = "Ebat: İç paça | 38: 72,0 | 40: 74,0"
YEARS = "Satış: Toplam | 2024: 120 | 2025: 140"


@pytest.mark.parametrize(
    ("row", "text", "quote", "asked", "ok"),
    [
        # Etiketsiz değer: hangi bedenin değeri olduğu ne cümlede ne soruda.
        (NUMERIC_SIZES, "İç paça 72,0.", "38: 72,0 | 40: 74,0", "iç paça kaç?", False),
        (NUMERIC_SIZES, "İç paça 72,0.", "38: 72,0", "iç paça kaç?", False),
        # Kullanıcı başka bedeni sorduysa öbür bedenin etiketsiz değeri yine gizlenir.
        (NUMERIC_SIZES, "İç paça 72,0.", "38: 72,0 | 40: 74,0", "40 beden iç paça kaç?", False),
        # Etiket soruda ya da cümlede geçiyorsa geçer.
        (NUMERIC_SIZES, "İç paça 72,0.", "38: 72,0 | 40: 74,0", "38 beden iç paça kaç?", True),
        (NUMERIC_SIZES, "38 beden iç paça 72,0.", "38: 72,0 | 40: 74,0", "iç paça kaç?", True),
        # Başka bir sayının parçası etiketi söylemez.
        (NUMERIC_SIZES, "İç paça 72,0.", "38: 72,0 | 40: 74,0", "138 numaralı iç paça?", False),
        (NUMERIC_SIZES, "İç paça 72,0.", "38: 72,0 | 40: 74,0", "38,5 mi iç paça?", False),
        # Değer bütün bedenlerde aynıysa etiket gerekmez.
        ("Ebat: Tolerans | 38: 1,0 | 40: 1,0", "Tolerans 1,0.", "38: 1,0 | 40: 1,0", "", True),
        # Tek sayısal etiket varyant grubu değildir.
        ("Ebat: İç paça | Adet: 3 | 38: 72,0", "İç paça 72,0.", "38: 72,0", "", True),
        # Yıl sütunları da salt sayısal kardeştir: yıl söylenmeden değer verilemez.
        (YEARS, "Toplam satış 120.", "2024: 120 | 2025: 140", "toplam satış kaç?", False),
        (YEARS, "2024 toplam satışı 120.", "2024: 120 | 2025: 140", "toplam satış kaç?", True),
        (YEARS, "Toplam satış 120.", "2024: 120 | 2025: 140", "2024 satışı kaç?", True),
        (YEARS, "Toplam satış 120.", "2024: 120 | 2025: 140", "2025 satışı kaç?", False),
    ],
)
def test_numeric_sibling_labels_are_variants(
    row: str, text: str, quote: str, asked: str, ok: bool
) -> None:
    check = _check(text, quote, _sources(row, language="tr"), asked=asked)
    assert check.ok is ok, check.problems
    assert ok or any(VARIANT_PROBLEM in problem for problem in check.problems)


def test_unlabelled_value_under_single_word_labels_is_a_known_gap() -> None:
    """Tek sözcüklü etiketler ("Small", "Medium") varyant sayılmaz: öznitelik sütunlarından
    ("Min", "Max") ayırt edilemez. Etiketsiz değer burada hâlâ doğrulanır (karar 0019)."""
    sources = _sources("Ebat: İç paça | Small: 72,0 | Medium: 74,0", language="tr")
    assert _check("İç paça 72,0.", "Small: 72,0 | Medium: 74,0", sources, asked="iç paça?").ok


def test_previous_turns_numeric_size_is_replaced_by_this_turns() -> None:
    sources = _sources(NUMERIC_SIZES, language="tr")
    quote = "38: 72,0 | 40: 74,0"
    assert _check("İç paça 72,0.", quote, sources, asked="peki iç paça?", previous="38").ok
    assert not _check("İç paça 72,0.", quote, sources, asked="peki 40?", previous="38").ok


OVERLAPPING = "Ebat: Bel | 36: 38 | 38: 40 | 40: 42"


@pytest.mark.parametrize(
    ("row", "text", "quote", "asked"),
    [
        # Bir bedenin etiketi komşu hücrenin değerine eşit: etiket, değer sanılmamalı.
        (OVERLAPPING, "40 beden bel 42.", "40: 42", "40 beden bel kaç?"),
        (OVERLAPPING, "40 beden bel 42.", "40: 42", "bel kaç?"),
        ("Adet: Fiyat | 10: 12 | 12: 14", "12 adette fiyat 14.", "12: 14", "12 adet fiyat?"),
        ("Ebat: Bel | 36: 38,0 | 38: 40,0", "38 beden bel 40,0.", "38: 40,0", "38 beden bel?"),
        (
            "Ebat: Bel | 36: 38,0 | 38: 40,0",
            "38 beden bel 40,0.",
            "36: 38,0 | 38: 40,0",
            "38 beden bel?",
        ),
        # Baştaki sıfırlı kardeşler; "38,0" 38'i söyler (aynı sayı).
        ("Renk: İplik | 001: Black | 002: White", "001 kodunda iplik Black.", "001: Black", ""),
        (NUMERIC_SIZES, "İç paça 72,0.", "38: 72,0", "38,0 beden iç paça?"),
    ],
)
def test_labelled_sentences_on_numeric_columns_are_not_hidden(
    row: str, text: str, quote: str, asked: str
) -> None:
    check = _check(text, quote, _sources(row, language="tr"), asked=asked)
    assert not any(VARIANT_PROBLEM in problem for problem in check.problems), check.problems


def test_unlabelled_value_stays_hidden_when_labels_and_values_overlap() -> None:
    sources = _sources(OVERLAPPING, language="tr")
    assert not _check("Bel 40.", "38: 40", sources, asked="bel kaç?").ok
    assert not _check("Bel 42.", "40: 42", sources, asked="38 beden bel kaç?").ok


def test_numbered_names_keep_word_boundary_matching() -> None:
    """Renk yolu numarası ("100") eskisi gibi sözcük sınırıyla aranır: "100x200" onu söylemez."""
    text = "Göğüs logosu Venom Red 690, ölçü 100x200."
    assert not _check(text, "Venom Red 690", LOGO, asked=LOGO_QUESTION).ok


# --- Ürün sahibi kararıyla ek düzeltme: sayısal etiket yalnız sayısal değerli hücrede varyant ---

COLORWAY_HEADER = (
    "Material Details | Location | Qty | Usage | Only for Product Alternatives | "
    "001: Black // White | 997: Blackout Navy // White"
)


@pytest.mark.parametrize("asked", ["hangi renk yolları var?", ""])
def test_colorway_header_row_is_not_a_numeric_variant_group(asked: str) -> None:
    """Yüklü 9 föyün malzeme tablosu başlık satırı: renk yolu numarası cümlede ve soruda yokken
    de renk yolunun adı gizlenmez (ilk sürüm gizliyordu; main'de geçiyordu)."""
    sources = _sources(COLORWAY_HEADER)
    check = _check("Renk yolu Black // White.", "001: Black // White", sources, asked=asked)
    assert check.ok, check.problems


def test_numeric_sizes_and_years_are_still_variants_after_the_narrowing() -> None:
    sizes = _sources(NUMERIC_SIZES, language="tr")
    assert not _check("İç paça 72,0.", "38: 72,0 | 40: 74,0", sizes, asked="iç paça kaç?").ok
    years = _sources(YEARS, language="tr")
    assert not _check("Toplam satış 120.", "2024: 120 | 2025: 140", years, asked="satış?").ok
    assert _check("2024 toplam satışı 120.", "2024: 120 | 2025: 140", years, asked="satış?").ok


def test_numeric_sizes_with_code_values_are_a_known_gap() -> None:
    """Değeri kod olan sayısal beden sütununda bedensiz cümle geçer (karar 0019, bilinen sınır)."""
    sources = _sources("Kalem: Etiket kodu | 38: ETK-6154 | 40: ETK-6155", language="tr")
    check = _check("Etiket kodu ETK-6154.", "38: ETK-6154", sources, asked="etiket kodu ne?")
    assert not any(VARIANT_PROBLEM in problem for problem in check.problems)


# --- Mutasyon denetimi (tur 4): hücre bağının gizlediği ve gösterdiği cümleler birebir ---

NAME_PROBLEM = "cümlede alıntısının kaynağında olmayan ad"
UNQUOTED_PROBLEM = "satır tek bir varyanta ait, varyant hücresi alıntıda değil"
PREFIX_PROBLEM = "önekli etiketin değeri öneksiz etiket diye sunulmuş"
DETACHED_PROBLEM = "alıntı parçası hücre başında değil"
MIXED_SOURCES = "alıntılar farklı kaynaklardan birleştirilmiş"
WIDE_SIZES = "Ölçü: Bel | Erkek Beden S: 72,0 | Erkek Beden M: 74,0"
TWO_LINES = "Ebat: Bel | S: 38,0 | M: 40,0\nEbat: Kalça | S: 40,0 | M: 42,0"
SHAFT = "Parça: Mil | Çap: 12,0 | Boy: 30,0"
MAX_PRESSURE = "Azami Çalışma Basıncı: 9,0 bar | Süre: 2 dk"
PRESSURE = "Çalışma Basıncı: 6,0 bar | Süre: 5 dk"
SWATCH = "Parça: Logo | 100: Venom Red: Venom Red 690"
SWATCH_HEADER = "Parça | 100: Venom Red | 200: Blue Haze"
KIDS_CHART = "Measurement Chart | FW27 | Kids Apparel Chart Size Range | Apparel (XS-5XL)"
BIG_KIDS_CHART = "Measurement Chart | FW27 | Big Kids Apparel Chart Size Range | Apparel (XS-5XL)"
PLAIN_SIZE_RANGE = "Sub Category | Sportstyle | Size Range | XS-4XL"
MAX_PRESSURE_HIDDEN = f"hücre bağı: {PREFIX_PROBLEM}: ['azami çalişma basinci']"


def _bond(reason: str, values: str) -> tuple[str, ...]:
    return (f"hücre bağı: {reason}: {values}",)


@pytest.mark.parametrize(
    ("rows", "text", "quote", "problems"),
    [
        # Etiketsiz değer: aynı değeri taşıyan iki beden de, iki ayrı değer de etiket ister.
        (
            ("Ebat: Bel | 36: 38 | 38: 38 | 40: 42",),
            "Bel 38.",
            "36: 38",
            _bond(VARIANT_PROBLEM, "['36', '38']"),
        ),
        (
            (NUMERIC_SIZES,),
            "İç paça 72,0 ve 74,0.",
            "38: 72,0 | 40: 74,0",
            _bond(VARIANT_PROBLEM, "['38', '40']"),
        ),
        (
            ("Ebat: Kol boyu | 38: 12,0 | 40: 14,0",),
            "Kol boyu 12,0 ve 14,0.",
            "38: 12,0 | 40: 14,0",
            _bond(VARIANT_PROBLEM, "['38', '40']"),
        ),
        (
            ("Ebat: Bel | S: 38,0 | M: 38,0 | L: 42,0",),
            "Bel 38,0.",
            "M: 38,0",
            _bond(VARIANT_PROBLEM, "['m', 's']"),
        ),
        # Etiket sanılan değerler atlanır, kalan etiketsiz değerlerin hepsi yine yazılır.
        (
            ("Ebat: Bel | 30: 32 | 32: 34 | 34: 36 | 50: 61 | 52: 63 | 54: 65",),
            "32 beden 34, 34 beden 36; ayrıca 61, 63 ve 65.",
            "30: 32 | 32: 34 | 34: 36 | 50: 61 | 52: 63 | 54: 65",
            _bond(VARIANT_PROBLEM, "['50', '52', '54']"),
        ),
        # Üç sözcüklü ortak başlı etiket: beden kodu son sözcüktür, aradaki sözcük ad değildir.
        (
            (WIDE_SIZES,),
            "Bel 74,0.",
            "Erkek Beden M: 74,0",
            _bond(VARIANT_PROBLEM, "['erkek beden m']"),
        ),
        (
            (WIDE_SIZES,),
            "Beden tablosunda bel 74,0.",
            "Erkek Beden M: 74,0",
            _bond(VARIANT_PROBLEM, "['erkek beden m']"),
        ),
        # Değeri bütün bedenlerde aynı olan gruptan sonraki grup da denetlenir.
        (
            ("Ölçü: Bel | Tol S: 1,0 | Tol M: 1,0 | Beden S: 38,0 | Beden M: 40,0",),
            "Bel 38,0.",
            "Beden S: 38,0",
            _bond(VARIANT_PROBLEM, "['beden s']"),
        ),
        # Çok satırlı kaynakta alıntı ikinci satırdaysa o satırın varyantı aranır.
        ((TWO_LINES,), "Kalça 42,0.", "M: 42,0", _bond(VARIANT_PROBLEM, "['m']")),
        # Kural D: varyant adı yalnız değerin içinde alıntılanmışsa hücre alıntılanmış sayılmaz.
        (
            (SWATCH,),
            "Renk kodu 690.",
            "Venom Red 690",
            _bond(UNQUOTED_PROBLEM, "['100: Venom Red']"),
        ),
        # Üç parçalı alıntıda da her parça hücre başından başlar.
        (
            (SHAFT,),
            "Milin çapı 12,0, boyu 30,0.",
            "Parça: Mil … 12,0 … Boy: 30,0",
            _bond(DETACHED_PROBLEM, "[1]"),
        ),
        # Kural E: değer başka yazımla ("9" / "9,0") ve yanında başka sayıyla da söylenmiş sayılır.
        (
            (MAX_PRESSURE, PRESSURE),
            "Çalışma basıncı 9 bar.",
            "Azami Çalışma Basıncı: 9,0 bar",
            (MAX_PRESSURE_HIDDEN,),
        ),
        (
            (MAX_PRESSURE, PRESSURE),
            "Çalışma basıncı 9 bar, süre 2 dk.",
            MAX_PRESSURE,
            (MAX_PRESSURE_HIDDEN,),
        ),
        # Kural E: altı sözcüklü etiket de etikettir.
        (
            (BIG_KIDS_CHART, PLAIN_SIZE_RANGE),
            "Size aralığı XS-5XL.",
            "Big Kids Apparel Chart Size Range | Apparel (XS-5XL)",
            _bond(PREFIX_PROBLEM, "['big kids apparel chart size range']"),
        ),
    ],
)
def test_cell_bond_hides_with_the_exact_reason(
    rows: tuple[str, ...], text: str, quote: str, problems: tuple[str, ...]
) -> None:
    """Gizlenen cümlenin gerekçesi ve eksik etiketleri birebir yazılır."""
    check = _check(text, quote, _sources(*rows, language="tr"), asked="kaç?")
    assert not check.ok
    assert check.problems == problems


@pytest.mark.parametrize(
    ("rows", "text", "quote"),
    [
        # Sayısal kardeşlerde etiket olarak okunan sayı, kendi değeri küçük yazılsa da etikettir.
        (("Adet: Fiyat | 10: 12 | 12: 11",), "12 adette fiyat 11.", "12: 11"),
        # Aynı değeri taşıyan bedenlerden herhangi birinin adı yeter.
        (("Ebat: Bel | S: 38,0 | M: 38,0 | L: 42,0",), "M beden bel 38,0.", "M: 38,0"),
        # Etiketi boş hücre satırı bozmaz.
        (("Ebat: Bel | : 5 | S: 38,0 | M: 40,0",), "S beden bel 38,0.", "S: 38,0"),
        # İlk sözcüğü kısa kod olan çok sözcüklü etiketler ve ortak başlı adlar varyant değildir.
        (
            ("Ürün: Kapak | KG Brüt: 12,5 | KG Net: 11,0",),
            "Kapağın brüt ağırlığı 12,5.",
            "KG Brüt: 12,5",
        ),
        (("Parça: Mil | Dış çap: 12,0 | Dış boy: 30,0",), "Milin dış çapı 12,0.", "Dış çap: 12,0"),
        # Üç sözcüklü etikette beden kodu son sözcüktür; ortak baş hangi harfle başlarsa başlasın.
        ((WIDE_SIZES,), "M için bel 74,0.", "Erkek Beden M: 74,0"),
        (("Ölçü: Bel | Size S: 38,0 | Size M: 40,0",), "M size bel 40,0.", "Size M: 40,0"),
        # Çok satırlı kaynakta yalnız alıntının geçtiği satırın varyantları aranır.
        ((TWO_LINES,), "M beden bel 40,0.", "M: 40,0"),
        (
            ("Ebat: Yaka payı | S: 1,0 | M: 1,0\nEbat: Kol payı | S: 1,0 | M: 1,5",),
            "Yaka payı 1,0.",
            "Ebat: Yaka payı | S: 1,0",
        ),
        # Harfli başlık hücreleri varyant değildir.
        (
            ("Malzeme: Etiket | Konum: Yaka | Adet: 2", "Malzeme | Konum | Adet | Kullanım"),
            "Yakada 2 etiket kullanılır.",
            "Konum: Yaka | Adet: 2",
        ),
        # Kural A: tek sözcüklü hücre ve rakamlı değer başka kaynağın adı sayılmaz.
        (
            ("Kalem: Ön panel | Adet: 4", "Kalem: Arka panel | Kumaş: Pamuk"),
            "Ön panelden 4 adet kullanılır, kumaş bilgisi ayrı satırdadır.",
            "Kalem: Ön panel | Adet: 4",
        ),
        (
            ("Kalem: Conta | Yedek: 2 adet", "Kalem: Kapak | Not: 2 adet yedek"),
            "Contadan 2 adet yedek bulunur.",
            "Yedek: 2 adet",
        ),
        # Her parçası hücre başından başlayan üç parçalı alıntı geçer.
        ((SHAFT,), "Milin çapı 12,0, boyu 30,0.", "Parça: Mil … Çap: 12,0 … Boy: 30,0"),
        # Kural E: önekli hücrenin değeri söylenmiyorsa ya da önek etiketin ilk sözcüğüyle
        # birlikte ("kids apparel chart size") geçiyorsa gizlenmez.
        ((MAX_PRESSURE, PRESSURE), "Süre 2 dk.", MAX_PRESSURE),
        (
            (KIDS_CHART, PLAIN_SIZE_RANGE),
            "Kids apparel chart size aralığı XS-5XL.",
            "Kids Apparel Chart Size Range | Apparel (XS-5XL)",
        ),
    ],
)
def test_cell_bond_keeps_correct_sentences(rows: tuple[str, ...], text: str, quote: str) -> None:
    """Değeri kendi hücresinden söyleyen cümle gizlenmez."""
    check = _check(text, quote, _sources(*rows, language="tr"), asked="kaç?")
    assert check.problems == ()
    assert check.ok


def test_dotless_i_spelling_of_another_rows_name_is_hidden() -> None:
    """Türkçe klavyesiz büyük harfle yazılmış ad ("IÇ PAÇA") da başka satırın adıdır."""
    check = _check("S beden IÇ PAÇA 100,0.", "S: 100,0", SIZES, source_no=3)
    assert not check.ok
    assert check.problems == _bond(NAME_PROBLEM, "['iç paça']")


def test_table_lines_inside_plain_sources_give_names() -> None:
    """Tablo satırı işaretli olmayan kaynağın " | " içeren satırı da ad verir; önündeki düz yazı
    satırı sonraki satırların okunmasını kesmez."""
    chart = f"Measurement chart\n{CHART_SIZE_RANGE}"
    sources = {
        number: PromptSource(number=number, text=text, language="en")
        for number, text in enumerate((SIZE_RANGE, chart), start=1)
    }
    check = _check("Chart Size Range değeri XS-4XL, SMT-4XLT.", "XS-4XL, SMT-4XLT", sources)
    assert not check.ok
    assert check.problems == _bond(NAME_PROBLEM, "['chart size range']")


@pytest.mark.parametrize(
    ("titles", "problems"),
    [
        # Aynı belge adı ayrı dizgi nesneleri olarak gelir (katalogdan); yine aynı belgedir.
        (("Kazan föyü", "Kazan föyü"), (MAX_PRESSURE_HIDDEN,)),
        # Adı alfabede önce gelen başka belgenin öneksiz etiketi sayılmaz.
        (("Kazan föyü", "Brülör föyü"), ()),
    ],
)
def test_plain_label_counts_only_within_the_same_document(
    titles: tuple[str, str], problems: tuple[str, ...]
) -> None:
    sources = {
        number: PromptSource(
            number=number, text=text, is_table_row=True, title=" ".join(title.split())
        )
        for number, (title, text) in enumerate(
            zip(titles, (MAX_PRESSURE, PRESSURE), strict=True), start=1
        )
    }
    check = _check("Çalışma basıncı 9 bar.", "Azami Çalışma Basıncı: 9,0 bar", sources)
    assert check.problems == problems
    assert check.ok is (not problems)


@pytest.mark.parametrize(
    ("sources", "text", "quotes", "problems"),
    [
        # Kural C: az hücreli ilk alıntı sonraki alıntının denetimini kesmez.
        (
            _sources("Ebat: İç paça | Small: 72,0 | Medium: 74,0", language="tr"),
            "Medium iç paça 72,0.",
            ((1, "Ebat: İç paça"), (1, "Small: 72,0 | Medium: 74,0")),
            _bond(CELL_PROBLEM, "['72,0']"),
        ),
        # Kural D: varyant hücresi başka kaynağın alıntısıyla alıntılanmış sayılmaz (iki sırada
        # da); varyantsız ya da muaf ilk kaynak sonrakinin denetimini kesmez. Farklı kaynaklı
        # parçalarda hücre başı aranmaz.
        (
            _sources(SWATCH_HEADER, SWATCH),
            "Logo kodu 690.",
            ((1, "100: Venom Red"), (2, "Venom Red 690")),
            (MIXED_SOURCES, *_bond(UNQUOTED_PROBLEM, "['100: Venom Red']")),
        ),
        (
            _sources(SWATCH, SWATCH_HEADER),
            "Logo kodu 690.",
            ((1, "Venom Red 690"), (2, "100: Venom Red")),
            (MIXED_SOURCES, *_bond(UNQUOTED_PROBLEM, "['100: Venom Red']")),
        ),
        (
            _sources(SWATCH, "Parça: Etiket | 200: Blue Haze: Blue Haze 425"),
            "Logo kodu 690, etiket kodu 425.",
            ((1, "100: Venom Red: Venom Red 690"), (2, "Blue Haze 425")),
            (MIXED_SOURCES, *_bond(UNQUOTED_PROBLEM, "['200: Blue Haze']")),
        ),
        # Kural E: düz yazı kaynağından gelen ilk alıntı sonraki tablo alıntısını kesmez.
        (
            {
                1: PromptSource(number=1, text="Kazan devreye alınmadan önce vana kapatılır."),
                2: PromptSource(number=2, text=MAX_PRESSURE, is_table_row=True),
                3: PromptSource(number=3, text=PRESSURE, is_table_row=True),
            },
            "Vana kapatılır, çalışma basıncı 9 bar.",
            ((1, "vana kapatılır"), (2, "Azami Çalışma Basıncı: 9,0 bar")),
            (MIXED_SOURCES, MAX_PRESSURE_HIDDEN),
        ),
    ],
)
def test_every_quote_of_a_sentence_is_checked(
    sources: dict[int, PromptSource],
    text: str,
    quotes: tuple[tuple[int, str], ...],
    problems: tuple[str, ...],
) -> None:
    """Birden çok alıntılı cümlede her alıntı kendi kaynağıyla denetlenir; gerekçe birebir."""
    item = ModelItem.model_validate(
        {"metin": text, "alintilar": [{"kaynak_no": no, "metin": quote} for no, quote in quotes]}
    )
    check = verify_item(item, sources, "tr", build_qualifiers(sources, ""))
    assert not check.ok
    assert check.problems == problems


@pytest.mark.parametrize(
    ("row", "labels"),
    [
        # Etiket en çok altı sözcüktür: altı sözcük etikettir, yedi sözcük değildir.
        ("Bir İki Üç Dört Beş Altı: X", {"bir iki üç dört beş alti": frozenset({"x"})}),
        ("Bir İki Üç Dört Beş Altı Yedi: X", {}),
        # Rakamlı ya da salt sayısal etiket ve boş hücreli çift etiket–değer çifti değildir.
        ("Seviye 2: 40", {}),
        ("38: 72,0", {}),
        ("Ad |  | Soyad", {}),
        ("Ad | Soyad", {"ad": frozenset({"soyad"})}),
    ],
)
def test_table_labels_are_short_digitless_and_valued(
    row: str, labels: dict[str, frozenset[str]]
) -> None:
    assert table_labels([row]) == labels


# --- Bilinen açıklar (tur 4 mutasyon incelemesi, 2026-12-04): değer bedensiz gösteriliyor.
# Kod değişmedi (kural 1 kararı ürün sahibinde); açık kapanınca testler kendiliğinden kırılır.


@pytest.mark.parametrize(
    ("row", "text", "quote"),
    [
        ("Ebat: İç paça | 38: 72,0 cm | 40: 74,0 cm", "İç paça 72,0 cm.", "38: 72,0 cm"),
        ("Ebat: Pay | 38: ±0,5 | 40: ±1,0", "Pay ±0,5.", "38: ±0,5"),
    ],
)
def test_numeric_size_column_with_a_unit_or_sign_needs_its_size(
    row: str, text: str, quote: str
) -> None:
    """ "38: 72,0" gibi "38: 72,0 cm" de bedensiz gizlenir."""
    assert _check(text, quote, _sources(row, language="tr")).problems


@pytest.mark.parametrize(
    ("row", "text", "quote"),
    [
        ("Ebat: Bel | S: 38,0 cm | M: 40,0 cm", "Bel 38,0.", "S: 38,0 cm"),
        ("Ebat: Bel | S: 38,0 cm | M: 40,0 cm", "Bel 38 cm.", "S: 38,0 cm"),
        ("Ebat: Tolerans | S: ±0,5 | M: ±1,0", "Tolerans 0,5.", "S: ±0,5"),
    ],
)
def test_size_value_said_without_its_unit_or_sign_still_needs_its_size(
    row: str, text: str, quote: str
) -> None:
    """ "Bel 38,0 cm." gibi aynı değer birimsiz ya da işaretsiz söylenince de gizlenir."""
    assert _check(text, quote, _sources(row, language="tr")).problems


@pytest.mark.xfail(
    strict=True,
    reason="açık (tur 5'te kapanmadı): iki bedenin değeri, biri öbürünün etiketine eşitse"
    " bedensiz geçiyor; kodla ayırt edilemiyor",
)
def test_two_size_values_are_not_read_as_a_size_and_its_value() -> None:
    """ "36: 38 | 38: 40 | 40: 42": "Bel 40 ve 42" 38 ve 40 bedenlerinin değerleridir; cümle
    hangi bedenler olduğunu söylemiyor. ("Bel 40." tek başına gizlenir.)

    Tur 5 denemesi: "kendi hücresi de alıntılanan değer etiket okunmaz" kuralı bu cümleyi gizledi,
    ama aynı yapıdaki doğru cümleyi de ("38 beden bel 40,0", alıntı "36: 38,0 | 38: 40,0";
    `test_labelled_sentences_on_numeric_columns_are_not_hidden`) gizledi; geri alındı."""
    sources = _sources("Ebat: Bel | 36: 38 | 38: 40 | 40: 42", language="tr")
    assert _check("Bel 40 ve 42.", "38: 40 | 40: 42", sources).problems


UNIT_SIZES = "Ebat: İç paça | 38: 72,0 cm | 40: 74,0 cm"
LETTER_UNIT_SIZES = "Ebat: Bel | S: 38,0 cm | M: 40,0 cm"


@pytest.mark.parametrize(
    ("row", "text", "quote", "asked"),
    [
        (UNIT_SIZES, "38 beden iç paça 72,0 cm.", "38: 72,0 cm", ""),
        (UNIT_SIZES, "İç paça 72,0 cm.", "38: 72,0 cm", "38 beden iç paça kaç?"),
        (LETTER_UNIT_SIZES, "S beden bel 38,0 cm.", "S: 38,0 cm", ""),
        (LETTER_UNIT_SIZES, "S beden bel 38.", "S: 38,0 cm", ""),
        (LETTER_UNIT_SIZES, "Bel 38,0.", "S: 38,0 cm", "S beden bel kaç?"),
        # Bütün bedenlerde aynı değer: beden söylenmese de olur.
        ("Ebat: Pay | S: ±0,5 | M: ±0,5", "Pay 0,5.", "S: ±0,5", ""),
        # Birim değil sözcük taşıyan değer sayısal beden sütunu değildir (numaralı ad).
        ("Renk: İplik | 001: 2 Black | 002: 3 White", "İplik 2 Black.", "001: 2 Black", ""),
    ],
)
def test_size_value_with_a_unit_is_shown_when_its_size_is_said(
    row: str, text: str, quote: str, asked: str
) -> None:
    assert not _check(text, quote, _sources(row, language="tr"), asked=asked).problems


@pytest.mark.parametrize(
    ("row", "text", "quote", "labels"),
    [
        (UNIT_SIZES, "İç paça 74,0.", "40: 74,0 cm", "['40']"),
        ("Ebat: Çap | 38: ≥ 5 mm | 40: ≥ 6 mm", "Çap 5 mm.", "38: ≥ 5 mm", "['38']"),
        ("Ebat: Oran | S: %5 | M: %7", "Oran 5.", "S: %5", "['s']"),
        ("Ebat: Pay | S: ~0,5 | M: <1,0", "Pay 1,0.", "M: <1,0", "['m']"),
        ('Ebat: Bel | S: 38" | M: 40"', "Bel 38.", 'S: 38"', "['s']"),
        ("Ebat: Bel | S: 38,0 CM | M: 40,0 cm", "Bel 40.", "M: 40,0 cm", "['m']"),
        # Birimli ve birimsiz değer aynı beden grubundadır.
        ("Ebat: Bel | S: 38 | M: 40 cm", "Bel 38.", "S: 38", "['s']"),
    ],
)
def test_size_value_with_a_unit_or_sign_is_hidden_with_the_size_it_lacks(
    row: str, text: str, quote: str, labels: str
) -> None:
    problems = _check(text, quote, _sources(row, language="tr")).problems
    assert problems == _bond(VARIANT_PROBLEM, labels)


def test_value_of_another_cell_is_still_matched_with_its_unit() -> None:
    """Kural C eskisi gibi birimiyle arar: "30 mm" hücresi "30 cm" diyen cümlede geçmiş sayılmaz;
    sayılsaydı adı anılan "En" kendi değerini söylüyor görünür ve cümle açılırdı."""
    sources = _sources("Parça: Kapak | Boy: 30 cm | En: 30 mm", language="tr")
    check = _check("En 30 cm.", "Boy: 30 cm | En: 30 mm", sources)
    assert check.problems


# --- Karma kesir tek değer (kararlar 0056): denendi, iki incelemede kural 1 açığı verdi, geri
# alındı. Hedefler xfail; incelemelerin girdileri koruma testi (taban dalda gizli, denemenin ilk
# ya da ikinci sürümü gösteriyordu). Günlük 2718, 2762, 2804: "SM 24 1/2" cümlesi, XS hücresinin
# "24"ü cümlede geçiyor sayıldığı için "varyantı yok: xs" ile gizleniyor. ---

MIXED_SIZES = (
    "Dim: BL005 | Description: Front Length from HPS | Tol (-): -3/8 | Tol (+): 3/8"
    " | XS: 24 | SM: 24 1/2 | MD: 25 1/8 | LG: 25 3/4"
)


@pytest.mark.parametrize(
    "text",
    ["BL005 Front Length from HPS SM beden ölçüsü 24 1/2.", "SM beden ölçüsü 24 ½."],
)
@pytest.mark.xfail(
    strict=True, reason="0056 geri alındı: karma kesrin tam kısmı komşu değer sayılır"
)
def test_mixed_fraction_of_the_named_size_is_not_read_as_its_neighbours_value(text: str) -> None:
    check = _check(text, MIXED_SIZES, _sources(MIXED_SIZES), asked="BL005 SM beden ölçüsü kaç?")

    assert check.ok, check.problems


@pytest.mark.parametrize(
    ("text", "quote"),
    [
        ("SM beden ölçüsü 24.", MIXED_SIZES),  # tam kısım tek başına: XS'in değeri
        ("SM beden ölçüsü 24.", "XS: 24 | SM: 24"),  # alıntı karma kesri bölüyor
        ("XS beden ölçüsü 24 1/2.", MIXED_SIZES),  # SM'in değeri XS diye
        ("LG beden ölçüsü 25 1/8.", MIXED_SIZES),  # MD'nin değeri LG diye
        ("SM beden ölçüsü 24 1/8.", MIXED_SIZES),  # iki hücreden derlenmiş değer
        ("SM beden ölçüsü 24 1/2 cm.", MIXED_SIZES),  # kaynakta yazmayan birim
        ("Ölçü 24 1/2.", MIXED_SIZES),  # beden söylenmemiş
    ],
)
def test_mixed_fraction_parts_do_not_back_a_sentence(text: str, quote: str) -> None:
    check = _check(text, quote, _sources(MIXED_SIZES), asked="BL005 beden ölçüsü kaç?")

    assert not check.ok


@pytest.mark.parametrize("text", ["MD beden ölçüsü 25.", "MD beden ölçüsü 1/8."])
def test_known_gap_part_of_a_mixed_fraction_backs_a_sentence(text: str) -> None:
    """ "25 1/8" hücresinden "25" ya da "1/8" gösterilmez (0044 açığı; 0069'da kapandı)."""
    assert not _check(text, MIXED_SIZES, _sources(MIXED_SIZES)).ok


def test_whole_part_alone_is_not_backed_by_a_mixed_fraction() -> None:
    """Kararlar 0044'teki açık: kaynak "14 3/4" iken "14" doğrulanıyordu."""
    sources = _sources("Dim: AB025 | Description: Across Shoulder | MD: 14 3/4")

    assert not _check(
        "AB025 MD 14.", "Dim: AB025 | Description: Across Shoulder | MD: 14 3/4", sources
    ).ok
    assert _check(
        "AB025 MD 14 3/4.", "Dim: AB025 | Description: Across Shoulder | MD: 14 3/4", sources
    ).ok


def test_mixed_fraction_cut_at_the_limit_backs_nothing() -> None:
    """Sınırda "… XL: 16 1/" diye kesilen alıntı kabul edilir ama 16'yı dayanak yapmaz."""
    row = "Dim: AB025 | Description: Across Shoulder" + (
        " | Tol (-): -3/8 | Tol (+): 3/8 | XXS: 13 1/4 | XS: 13 3/4 | SM: 14 1/4 | LG: 15 1/2"
        " | XL: 16 1/2 | 2XL: 17 1/2"
    )
    cut = row[: row.index("XL: 16 1/2") + len("XL: 16 1/")]
    assert 135 <= len(cut) <= 150

    assert not _check("AB025 XL 16.", cut, _sources(row)).ok
    assert _check("AB025 LG 15 1/2.", cut, _sources(row)).ok


# --- Birinci incelemenin (2026-12-08) 0056'da bulduğu açıklar: taban dalda gizli, ilk sürüm
# gösteriyordu. ---

TOL_SIZES = "Dim: BL005 | Tol (+): 1/2 | XS: 24 | SM: 24 1/2 | MD: 25"
HALF_SIZES = "Bel | 38: 24 1/2 | 40: 25 | 42: 25 1/2"
AB025 = (
    "Dim: AB025 | Description: Across Shoulder | Tol (-): -3/8 | Tol (+): 3/8 | XXS: 13 1/4"
    " | XS: 13 3/4 | SM: 14 1/4 | LG: 15 1/2 | XL: 16 1/2 | 2XL: 17 1/2"
)
AB025_CUT = AB025[: AB025.index("XL: 16 1/2") + len("XL: 16 1/")]


@pytest.mark.parametrize(
    ("row", "text"),
    [
        (MIXED_SIZES, "LG beden 99 1/"),
        (MIXED_SIZES, "LG beden 99 1/ [1]"),
        (MIXED_SIZES, "MD beden 24 1/"),
        (AB025, "XL beden 99 1/"),
    ],
)
def test_sentence_ending_in_an_open_fraction_is_still_checked(row: str, text: str) -> None:
    """Kesik kuyruk yalnız alıntıdan atılır; cümlenin sayıları her zaman denetlenir."""
    assert not _check(text, row, _sources(row)).ok


@pytest.mark.parametrize(
    "text",
    ["XS beden 24-1/2.", "XS beden 24–1/2.", "XS beden 24 - 1/2.", "XS beden 24 ve 1/2."]
    + ["XS beden 24 + 1/2.", "XS beden **24** 1/2.", "XS beden 24 (1/2).", "XS beden 24, 1/2."]
    + ["XS beden 24_1/2.", "XS beden 24 1∕2."],
)
def test_neighbours_mixed_fraction_said_in_parts_still_needs_its_size(text: str) -> None:
    """ "24" XS'ten, "1/2" tolerans hücresinden: cümle SM'in değerini XS diye söylüyor."""
    assert not _check(text, TOL_SIZES, _sources(TOL_SIZES)).ok


@pytest.mark.parametrize(
    ("row", "text", "asked"),
    [
        (TOL_SIZES, "Ölçü 24-1/2.", "XS beden kaç?"),
        ("Dim: BL005 | Rev: 1 | Sayfa: 2 | XS: 24 | SM: 24 1/2", "XS beden 24-1/2.", ""),
        (
            "Dim: BL005 | Tol (-): -3/8 | Tol (+): 3/8 | XS: 24 | SM: 24 3/8",
            "XS beden 24 -3/8.",
            "",
        ),
        ("Front Length (in) | Tol (+): 3/8 | XS: 24 | SM: 24 3/8", "XS beden 24-3/8 in.", ""),
        (HALF_SIZES + " | Tol: 1/2", "40 beden bel 25-1/2.", ""),
        (HALF_SIZES + " | Tol: 1/2", "Bel 25-1/2.", "40 beden bel?"),
    ],
)
def test_mixed_fraction_assembled_from_other_cells_stays_hidden(
    row: str, text: str, asked: str
) -> None:
    assert not _check(text, row, _sources(row), asked=asked).ok


@pytest.mark.parametrize(
    ("asked", "previous", "text"),
    [
        ("peki 38 1/2 numara?", "40", "Bel 25."),
        ("peki 38 1/2 numara?", "42", "Bel 25 1/2."),
        ("peki 40 1/2 numara?", "38", "Bel 24 1/2."),
        ("38 ½ numara?", "40", "Bel 25."),
        ("40 1/2 inç bel olan beden için değer?", "38", "Bel 24 1/2."),
    ],
)
def test_mixed_fraction_in_the_question_still_names_a_size(
    asked: str, previous: str, text: str
) -> None:
    """Soru başka bir numara söylüyor; önceki turun bedeni geçerli sayılmaz."""
    sources = _sources(HALF_SIZES)
    assert not _check(text, HALF_SIZES, sources, asked=asked, previous=previous).ok


@pytest.mark.parametrize(
    ("row", "text"),
    [
        ("Tol (in) | XS: -1 | SM: -1 1/4", "SM beden -1 1/4 cm."),
        ("Tol (in) | XS: -1 | SM: -1 1/4", "SM beden −1 1/4 mm."),
        ("Kod: K1 | Tol: -1 1/4 in | Pay: 2 mm", "Tol -1 1/4 mm."),
        ("Büzülme: -2 1/2 % | Not: x", "Büzülme -2 1/2 mm."),
        ("Ofset (mm) | A: -3 | B: -3 1/2", "B için ofset -3 1/2 cm."),
    ],
)
def test_negative_value_cannot_take_a_unit_the_source_does_not_have(row: str, text: str) -> None:
    assert not _check(text, row, _sources(row)).ok


def test_negative_value_keeps_the_unit_of_its_header() -> None:
    row = "Ofset (mm) | A: -3 | B: -3 1/2"
    assert _check("B için ofset -3 1/2 mm.", row, _sources(row)).ok
    assert _check("A için ofset -3 mm.", row, _sources(row)).ok


@pytest.mark.parametrize(
    ("row", "text"),
    [
        ("Ölçü | M: -1 1/2 (± 1) | L: -2 1/2 (± 2)", "L beden -2 1/2 (± 1)."),
        ("Ölçü | M: -1 1/2 (± 1) | L: -2 1/2 (± 2)", "L beden -2 1/2."),
        ("Ofset: -2 1/2 (±1) | Not: x", "Ofset -2 1/2."),
    ],
)
def test_negative_value_cannot_drop_its_tolerance(row: str, text: str) -> None:
    assert not _check(text, row, _sources(row)).ok


@pytest.mark.parametrize("ending", ["", "…", " …", "...", " [1"])
def test_cut_mixed_fraction_backs_nothing_however_the_cut_is_written(ending: str) -> None:
    assert 135 <= len(AB025_CUT + ending) <= 150
    assert not _check("AB025 XL beden 16.", AB025_CUT + ending, _sources(AB025)).ok


@pytest.mark.xfail(
    strict=True, reason="açık (ana dalda da var): eksi değerde birim ve tolerans atlanır"
)
@pytest.mark.parametrize(
    ("row", "text"),
    [
        ("Ofset (mm) | A: -3 | B: -3 1/2", "A için ofset -3 cm."),
        ("Ofset: -5 (±1) | Not: x", "Ofset -5."),
    ],
)
def test_known_gap_negative_value_skips_the_unit_and_tolerance_checks(row: str, text: str) -> None:
    assert not _check(text, row, _sources(row)).ok


# --- İkinci incelemenin (2026-12-08) bulduğu açıklar: taban dalda gizli, düzeltilmiş sürüm
# gösteriyordu. Bu açıklarla değişiklik geri alındı. ---

RANGE_SIZES = "Dim: BL005 | XS: 23 - 23 1/2 | SM: 24 - 24 1/2 | MD: 25 - 25 1/2"
TOLERANCE_TEXT = "Omuz genişliği 14 3/4 (±1) inç; adet 14; etek payı 3/4 inç."


@pytest.mark.parametrize(
    ("row", "text"),
    [
        ("Parça: K1 | Ofset (mm): -3 | Pay (cm): 3", "Pay 3 mm."),
        ("Parça: K1 | Ofset (mm): -3 | Pay (cm): 3", "Ofset 3 mm."),
        ("Parça: K1 | Sıcaklık (°C): -5 | Basınç (bar): 5", "Basınç 5 °C."),
        ("Parça: K1 | Ofset (mm): -3 | Pay: 3", "Pay 3 mm."),
    ],
)
def test_unit_of_a_negative_cell_does_not_cover_the_unsigned_value(row: str, text: str) -> None:
    assert not _check(text, row, _sources(row)).ok


@pytest.mark.parametrize(
    "text",
    ["Omuz genişliği 14 - 3/4 inç.", "Omuz genişliği 14 + 3/4 inç.", "Omuz genişliği 14, 3/4 inç."]
    + ["Omuz genişliği **14** 3/4 inç.", "Omuz genişliği 14 ve 3/4 inç."],
)
def test_mixed_fraction_said_in_parts_cannot_drop_its_tolerance(text: str) -> None:
    source = PromptSource(number=1, text=TOLERANCE_TEXT, language="tr")
    check = verify_item(
        _item(text, TOLERANCE_TEXT), {1: source}, "tr", build_qualifiers({1: source}, "")
    )

    assert not check.ok


@pytest.mark.parametrize(
    ("source", "text"),
    [
        ("Kutu ebadı 30x24 1/2 inç olmalıdır.", "Kutu ebadı 30x24 1/2 cm."),
        ("Cıvata M8x1 1/4 inç kullanılır.", "Cıvata M8x1 1/4 mm."),
        ("Çap ø24 1/2 inç olmalıdır.", "Çap ø24 1/2 cm."),
    ],
)
def test_mixed_fraction_glued_to_a_letter_keeps_its_unit_check(source: str, text: str) -> None:
    plain = PromptSource(number=1, text=source, language="tr")
    check = verify_item(_item(text, source), {1: plain}, "tr", build_qualifiers({1: plain}, ""))

    assert not check.ok


@pytest.mark.parametrize(
    ("row", "text", "asked"),
    [
        (RANGE_SIZES, "XS beden 24 1/2.", ""),
        (RANGE_SIZES, "Ölçü 24 1/2.", ""),
        (RANGE_SIZES, "Ölçü 24 1/2.", "XS beden kaç?"),
        ("Bel | 38: 24 - 24 1/2 | 40: 25 - 25 1/2", "38 beden bel 25 1/2.", ""),
        ("Parça: Kapak | Boy: 30 - 30 1/2 | En: 31 - 31 1/2", "En 30 1/2.", ""),
        ("Dim: BL005 | XS: 13 | SM: 13 - 13 1/2", "XS beden 13 1/2.", ""),
    ],
)
def test_mixed_fraction_inside_a_range_cell_still_belongs_to_its_cell(
    row: str, text: str, asked: str
) -> None:
    assert not _check(text, row, _sources(row), asked=asked).ok


def test_mixed_fraction_from_a_second_quote_does_not_escape_the_named_cell() -> None:
    row = "Parça: Kapak | Boy: 30 | En: 31 | Derinlik: 30 1/2"
    model_item = ModelItem.model_validate(
        {
            "metin": "En 30 1/2.",
            "alintilar": [
                {"kaynak_no": 1, "metin": "Boy: 30 | En: 31"},
                {"kaynak_no": 1, "metin": "Derinlik: 30 1/2"},
            ],
        }
    )
    sources = _sources(row)

    assert not verify_item(model_item, sources, "tr", build_qualifiers(sources, "")).ok


# --- Varsayım: sorudaki kod cümlenin kaynağında yok ---

BOLD_VALUES = "BOLD ESSENTIAL | Stripe: 14 | Space: 7"
Q27 = "SS27'den sonra Bold Essential şerit kaç?"


def test_code_missing_from_cited_source_is_an_assumption() -> None:
    check = _check("Şerit 14.", "BOLD ESSENTIAL | Stripe: 14", _sources(BOLD_VALUES), asked=Q27)

    assert check.ok
    assert check.assumed == ("SS27",)


def test_code_written_in_cited_section_is_not_an_assumption() -> None:
    sources = _sources(BOLD_VALUES, context="Bold 3 Stripes · FROM SS27 ONWARD")

    check = _check("Şerit 14.", "BOLD ESSENTIAL | Stripe: 14", sources, asked=Q27)

    assert check.ok
    assert check.assumed == ()


def test_another_version_in_the_sources_does_not_hide_the_assumption() -> None:
    sources = _sources(BOLD_VALUES, "SS25 UNTIL FW26 | Stripe: 16")

    check = _check("Şerit 14.", "BOLD ESSENTIAL | Stripe: 14", sources, asked=Q27)

    assert check.ok
    assert check.assumed == ("SS27",)

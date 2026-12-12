from concurrent.futures import ThreadPoolExecutor

import pytest

from visual_agent.domain.answer import (
    AnswerKind,
    ClarifyOption,
    ClarifyRequest,
    ItemCheck,
    ModelAnswer,
    ModelItem,
    PromptSource,
    Quote,
    VerificationStatus,
)
from visual_agent.verification.answer import (
    ABSENCE_CLAIM,
    answer_assumption,
    verify_answer,
    verify_item,
    warn_assumed,
)
from visual_agent.verification.qualifier import build_qualifiers, table_labels

ROW = "İç paça | M: 76,5 | Tolerans: 0,5"
SOURCES = {
    1: PromptSource(number=1, text=ROW, context="PNT-4417 ölçü föyü"),
    2: PromptSource(number=2, text="Kullanım basıncı 11 (± 1) bar olmalıdır."),
    3: PromptSource(
        number=3,
        text="ALTER TABLE SIPARIS RENAME COLUMN SIP_TARIH TO SIPARIS_TARIHI;",
        is_code=True,
    ),
    4: PromptSource(number=4, text="Şekil: düğme solda. Otomatik açıklama: kırmızı düğme."),
    5: PromptSource(number=5, text="Debi 299.999% olarak okundu.", ocr_uncertain=("299.999%",)),
}


def item(text: str, quote: str = "M: 76,5", source_no: int = 1) -> ModelItem:
    return ModelItem(text=text, quotes=(Quote(source_no=source_no, text=quote),))


def answer(*items: ModelItem) -> ModelAnswer:
    return ModelAnswer(kind=AnswerKind.ANSWER, items=items)


def test_correct_item_passes() -> None:
    assert verify_item(item("İç paça 76,5."), SOURCES, "tr").ok


def test_quote_must_exist_in_the_source() -> None:
    check = verify_item(item("İç paça 76,5.", quote="M: 76,5 cm tam"), SOURCES, "tr")

    assert not check.ok
    assert "birebir" in check.problems[0]


def test_unknown_source_number_fails() -> None:
    assert not verify_item(item("İç paça 76,5.", source_no=9), SOURCES, "tr").ok


def test_number_must_come_from_its_own_quote() -> None:
    check = verify_item(item("İç paça 78.", quote="M: 76,5"), SOURCES, "tr")

    assert not check.ok
    assert "78" in check.problems[0]


def test_number_at_the_start_of_a_sentence_is_checked_like_any_value() -> None:
    sources = {1: PromptSource(number=1, text="Başvuru 30. Gün içinde yapılır.")}
    quote = "Başvuru 30. Gün içinde yapılır"

    wrong = verify_item(item("45. Gün içinde başvurulur.", quote=quote), sources, "tr")
    assert not wrong.ok
    assert "45" in wrong.problems[0]
    assert verify_item(item("30. Gün içinde başvurulur.", quote=quote), sources, "tr").ok


def test_list_mark_in_the_source_only_backs_the_same_mark() -> None:
    steps = "Adımlar: 1. Vanayı açın. 2. Bekleyin. Bakım 30. Gün yapılır"
    sources = {1: PromptSource(number=1, text=steps)}

    def check(text: str) -> bool:
        return verify_item(item(text, quote=steps), sources, "tr").ok

    assert check("1. Vanayı açın.")
    assert check("2) Bekleyin [1].")
    assert not check("Bakım: 2. Gün yapılır.")  # "2. Bekleyin" adımı gün değeri değil
    assert not check("Vanayı 1 kez açın.")


def test_identifier_not_in_quote_or_source_context_fails() -> None:
    check = verify_item(item("PNT-4471 için iç paça 76,5."), SOURCES, "tr")

    assert not check.ok
    assert "pnt-4471" in check.problems[0]


def test_identifier_from_cited_source_title_is_allowed() -> None:
    assert verify_item(item("PNT-4417 için iç paça 76,5."), SOURCES, "tr").ok


def test_tolerance_cannot_be_dropped() -> None:
    quote = "11 (± 1) bar"

    assert not verify_item(item("Basınç 11 bar.", quote=quote, source_no=2), SOURCES, "tr").ok
    assert verify_item(item("Basınç 11 (± 1) bar.", quote=quote, source_no=2), SOURCES, "tr").ok


def test_foreign_alphabet_fails() -> None:
    assert not verify_item(item("İç paça 76,5 金额."), SOURCES, "tr").ok


def test_uncertain_ocr_value_blocks_the_item() -> None:
    check = verify_item(item("Debi 299.999%.", quote="299.999%", source_no=5), SOURCES, "tr")

    assert not check.ok
    assert "OCR" in check.problems[0]


def test_only_an_uncertain_reading_alone_can_go_to_the_judge() -> None:
    """Kural 1 (0068): tek sorun belirsiz okumaysa cümle hakeme gidebilir; kaynakta yazmayan
    değer ihtimali taşıyan başka bir sorun varsa ya da cümle doğrulandıysa gitmez."""
    alone = verify_item(item("Debi 299.999%.", quote="299.999%", source_no=5), SOURCES, "tr")
    with_stray = verify_item(
        item("Debi 299.999% ve 7.", quote="299.999%", source_no=5), SOURCES, "tr"
    )
    passed = verify_item(item("M beden 76,5."), SOURCES, "tr")

    assert alone.only_uncertain and not alone.ok and not alone.warned
    assert len(with_stray.problems) == 2 and not with_stray.only_uncertain
    assert passed.ok and not passed.only_uncertain


OCR_ROW = "Dış paça | S: 100,5 | M: 102,5 | Tolerans (cm): 10"
OCR_SOURCES = {1: PromptSource(number=1, text=OCR_ROW, ocr_uncertain=("10",), from_ocr=True)}


def test_uncertain_value_does_not_hide_a_longer_value_that_contains_it() -> None:
    check = verify_item(item("M beden dış paça 102,5.", quote="M: 102,5"), OCR_SOURCES, "tr")

    assert check.ok, check.problems


DATE_LINE = "THE LINK ARE OPEN UNTIL APR 23 RD ,2025"


def test_year_after_comma_is_not_a_decimal_that_hides_the_date() -> None:
    """ ",2025" tarihteki yıldır, 0,2025 değil: cümledeki "2025" alıntıda bulunur. Belirsiz
    okunan gün tek sorun kalır; cümle hakeme gider, gizlenmez."""
    sentence = "Bağlantı 23 Nisan 2025 tarihine kadar açıktır."
    plain = {1: PromptSource(number=1, text=DATE_LINE)}
    uncertain = {
        1: PromptSource(number=1, text=DATE_LINE, ocr_uncertain=("23", "RD"), from_ocr=True)
    }

    read = verify_item(item(sentence, quote=DATE_LINE), plain, "tr")
    ocr = verify_item(item(sentence, quote=DATE_LINE), uncertain, "tr")

    assert read.ok, read.problems
    assert ocr.only_uncertain, ocr.problems


SHIFTED_ROW = "Color Block | Over seam 3 stripes: adjust presser foot settings"
SHIFTED_SOURCES = {
    1: PromptSource(
        number=1,
        text=SHIFTED_ROW,
        ocr_uncertain=("Block", "Color", "Over", "adjust", "foot", "presser", "seam", "settings"),
        from_ocr=True,
        is_table_row=True,
    )
}
"""Eşi bulunamayan tablo satırı (page_reader.row_mismatches): bütün sözcükleri belirsiz."""


def test_word_marks_of_a_row_without_a_match_hide_a_sentence_without_numbers() -> None:
    """Belirsiz işaret sayı olmayan sözcükte de cümleyi gizler; çeviri cümlede de (alıntı)."""
    check = verify_item(
        item("Color Block riski baskı ayağı ayarıyla azaltılır.", quote="adjust presser foot"),
        SHIFTED_SOURCES,
        "tr",
    )

    assert not check.ok
    assert check.problems == (
        "OCR değeri belirsiz: ['Block', 'Color', 'adjust', 'foot', 'presser']",
    )


def test_uncertain_value_itself_is_still_hidden() -> None:
    check = verify_item(item("Tolerans 10 cm.", quote="Tolerans (cm): 10"), OCR_SOURCES, "tr")

    assert not check.ok
    assert "OCR" in check.problems[0]


LABEL_ROW = "Beden: M | Etiket kodu: ETK-3392"
UNCERTAIN_HEADING_SOURCES = {
    1: PromptSource(
        number=1,
        text=LABEL_ROW,
        context="GML-6473 ölçü föyü · Etiket kodları",
        ocr_uncertain=("GML-6473",),
        from_ocr=True,
        is_table_row=True,
    )
}
"""Okuyucu başlıktaki kodu belirsiz okudu ("iGML-6473"); kod satırın bağlamında duruyor."""


def test_uncertain_code_from_the_row_context_is_hidden_in_the_sentence() -> None:
    check = verify_item(
        item("GML-6473 M beden etiket kodu ETK-3392.", quote=LABEL_ROW),
        UNCERTAIN_HEADING_SOURCES,
        "tr",
    )

    assert not check.ok
    assert any("OCR" in problem for problem in check.problems)


def test_sentence_without_the_uncertain_code_still_passes() -> None:
    check = verify_item(
        item("M beden etiket kodu ETK-3392.", quote=LABEL_ROW), UNCERTAIN_HEADING_SOURCES, "tr"
    )

    assert check.ok, check.problems


@pytest.mark.parametrize(
    ("source", "text"),
    [
        ("Ceza tutarı 1.000 TL", "Ceza tutarı 1 TL."),
        ("Parti 1.500 adet", "Parti 1,5 adet."),
        ("Çalışma sıcaklığı -5 °C", "Çalışma sıcaklığı 5 °C."),
    ],
)
def test_thousands_and_sign_cannot_change_a_value(source: str, text: str) -> None:
    sources = {1: PromptSource(number=1, text=source)}

    assert not verify_item(item(text, quote=source), sources, "tr").ok


def test_same_value_written_the_same_way_still_passes() -> None:
    sources = {1: PromptSource(number=1, text="Çalışma sıcaklığı -5 °C, ceza 1.000 TL")}
    quote = "Çalışma sıcaklığı -5 °C, ceza 1.000 TL"

    assert verify_item(item("Sıcaklık -5 °C, ceza 1.000 TL.", quote=quote), sources, "tr").ok


@pytest.mark.parametrize(
    ("source", "text"),
    [
        ("Ödeme 60. günde yapılır", "30. günde ödeme yapılır."),
        ("İzin 3 gündür", "İzin beş gündür."),
        ("Model PNT-1162 kumaş", "Model pnt-9999 kumaş."),
        ("Boy 50 cm", "Değer boy-99 cm."),
    ],
)
def test_numbers_hidden_in_words_or_codes_are_still_checked(source: str, text: str) -> None:
    sources = {1: PromptSource(number=1, text=source)}

    assert not verify_item(item(text, quote=source), sources, "tr").ok


@pytest.mark.parametrize(
    ("source", "text"),
    [
        ("İzin 1 gün sürer", "İzin bir gün sürer."),
        ("Toplam 2 adım vardır", "Toplam iki adım vardır."),
        ("Model PNT-1162 kumaş", "Bu bir pnt-1162 kumaşıdır."),
    ],
)
def test_same_value_in_words_or_lower_case_still_passes(source: str, text: str) -> None:
    sources = {1: PromptSource(number=1, text=source)}

    assert verify_item(item(text, quote=source), sources, "tr").ok


@pytest.mark.parametrize(
    ("source", "quote", "text", "ok"),
    [
        # Birim yalnız başka sütunun başlığında; kaynakta hiç yok; tek harfli sütun adı birim değil.
        ("Bel | Beden L: 42,5 | Tolerans (cm): 1,0", "Beden L: 42,5", "L beden 42,5 cm.", False),
        ("Bel | M: 40,5 | L: 42,5", "Bel | M: 40,5 | L: 42,5", "M beden bel 40,5 cm.", False),
        ("Bel | Beden M: 74", "Beden M: 74", "M beden bel 74 m.", False),
        (
            "PNT-1126 | Beden S: ETK-6154",
            "PNT-1126 | Beden S: ETK-6154",
            "PNT-1126 S beden ETK-6154.",
            True,
        ),
        ("Hizmet: Bakım | Ücret (TL): 1.250", "Ücret (TL): 1.250", "Bakım 1.250 TL.", True),
        ("Malzeme: Yün | En yüksek (°C): 30", "En yüksek (°C): 30", "Yün en fazla 30 °C.", True),
        ("Adım | Süre (dk): 15", "Süre (dk): 15", "15 dakika beklenir.", True),
        ("Hizmet: Acil | Ücret (TL): 12.500", "12.500", "Acil servis 12.500 TL.", True),
        # Devrik tablo: birim satırın ilk hücresinde, o satırın değerlerine sayılır.
        ("Değer: Tork (Nm) | A-100: 12 | A-200: 15", "A-200: 15", "A-200 tork 15 Nm.", True),
        ("Değer: Tork (Nm) | A-100: 12 | A-200: 15", "A-200: 15", "A-200 tork 15 kg.", False),
        # Alıntıdaki birimle aynı ya da eş anlamlı birim geçer, başka birim geçmez.
        ("Dikiş payı 5 mm", "Dikiş payı 5 mm", "Dikiş payı 5 mm'dir.", True),
        ("Bekleme 30 dk", "Bekleme 30 dk", "Bekleme 30 dakika.", True),
        ("Pay 5 mm, kenar 5 cm", "Pay 5 mm, kenar 5 cm", "Kenar 5 cm.", True),
        ("Bel | M: 40,5 | L: 42,5", "Bel | M: 40,5 | L: 42,5", "M beden bel 40,5.", True),
        ("Dikiş payı 5 mm", "Dikiş payı 5 mm", "Dikiş payı 5 cm.", False),
        ("Sıcaklık 40 °C", "Sıcaklık 40 °C", "Sıcaklık 40 °F.", False),
        ("Bekleme 30 sn", "Bekleme 30 sn", "Bekleme 30 dakika.", False),
    ],
)
def test_unit_must_be_in_the_quote_or_its_own_column_header(
    source: str, quote: str, text: str, ok: bool
) -> None:
    check = verify_item(item(text, quote=quote), {1: PromptSource(number=1, text=source)}, "tr")

    assert check.ok is ok, check.problems


def test_capitalised_number_word_is_checked_without_crashing() -> None:
    sources = {1: PromptSource(number=1, text="İzin 3 gündür")}

    check = verify_item(item("İki gün izin var.", quote="İzin 3 gündür"), sources, "tr")

    assert not check.ok


def test_cut_quote_at_the_limit_is_tolerated() -> None:
    long_text = "a" * 20 + " " + " ".join(f"kelime{i}" for i in range(40))
    sources = {1: PromptSource(number=1, text=long_text)}
    cut_quote = long_text[:140] + " bozuk**"

    assert verify_item(item("Metin burada.", quote=cut_quote), sources, "tr").ok


def test_short_quote_with_different_ending_is_not_tolerated() -> None:
    assert not verify_item(item("Metin.", quote="M: 76,5 başka"), SOURCES, "tr").ok


def test_field_label_quote_matches_a_cell() -> None:
    assert verify_item(item("Tolerans 0,5.", quote="Tolerans: 0,5"), SOURCES, "tr").ok


def test_quote_joining_two_cells_is_rejected() -> None:
    assert not verify_item(item("76,5.", quote="M: 76,5 | Tolerans: 0,5 fazla"), SOURCES, "tr").ok


def test_code_reference_supplies_identifiers_without_a_quote() -> None:
    reference = ModelItem(text="SIP_TARIH kolonu SIPARIS_TARIHI olur.", code_source_no=3)

    assert verify_item(reference, SOURCES, "tr").ok


def test_code_reference_must_point_to_a_code_source() -> None:
    reference = ModelItem(text="Komut bu.", code_source_no=1)

    assert not verify_item(reference, SOURCES, "tr").ok


def test_wrong_identifier_next_to_code_reference_fails() -> None:
    reference = ModelItem(text="SIP_TARIHI kolonu değişir.", code_source_no=3)

    assert not verify_item(reference, SOURCES, "tr").ok


def test_item_from_ocr_text_is_marked_and_makes_answer_partial() -> None:
    sources = {1: PromptSource(number=1, text="Bağlantı limiti: 386", from_ocr=True)}
    candidate = item("Bağlantı limiti 386.", quote="Bağlantı limiti: 386")

    assert verify_item(candidate, sources, "tr").ok
    assert verify_item(candidate, sources, "tr").from_ocr
    assert verify_answer(answer(candidate), sources, "tr").status is VerificationStatus.PARTIAL


def test_one_ocr_item_makes_the_whole_answer_partial() -> None:
    sources = {
        1: PromptSource(number=1, text="M: 76,5"),
        2: PromptSource(number=2, text="L: 80,5", from_ocr=True),
    }
    result = verify_answer(
        answer(item("M 76,5.", quote="M: 76,5"), item("L 80,5.", quote="L: 80,5", source_no=2)),
        sources,
        "tr",
    )

    assert result.status is VerificationStatus.PARTIAL


def test_command_read_by_ocr_is_marked() -> None:
    sources = {1: PromptSource(number=1, text="DROP TABLE T;", is_code=True, from_ocr=True)}
    command = ModelItem(text="Tabloyu siler.", code_source_no=1)

    assert verify_item(command, sources, "tr").from_ocr


def test_code_written_without_its_hyphen_matches_the_source() -> None:
    sources = {1: PromptSource(number=1, text="GML-6473 Kalça: 48,0")}
    candidate = item("GML6473 kalça 48,0.", quote="GML-6473 Kalça: 48,0")

    assert verify_item(candidate, sources, "tr").ok


def test_all_items_valid_is_verified() -> None:
    assert verify_answer(answer(item("76,5.")), SOURCES, "tr").status is VerificationStatus.VERIFIED


def test_one_bad_item_fails_the_answer_but_keeps_item_results() -> None:
    result = verify_answer(answer(item("76,5."), item("78.")), SOURCES, "tr")

    assert result.status is VerificationStatus.FAILED
    assert [check.ok for check in result.items] == [True, False]


def test_repeated_verified_sentence_does_not_fail_the_answer() -> None:
    """Tekrar cevabı başarısız saymaz; tekrarlar cevap kurulurken teke iner (ask/steps)."""
    sentence = "Bu ayar her zaman sol tarafta yapılır."

    result = verify_answer(answer(item(sentence), item(sentence)), SOURCES, "tr")

    assert result.status is VerificationStatus.VERIFIED
    assert result.problems == ()


def test_empty_answer_fails() -> None:
    assert verify_answer(answer(), SOURCES, "tr").status is VerificationStatus.FAILED


def test_not_found_is_reported() -> None:
    result = verify_answer(ModelAnswer(kind=AnswerKind.NOT_FOUND), SOURCES, "tr")

    assert result.status is VerificationStatus.NOT_FOUND


def test_clarification_needs_real_sources() -> None:
    def clarify(*numbers: int) -> ModelAnswer:
        options = tuple(ClarifyOption(source_no=number) for number in numbers)
        return ModelAnswer(
            kind=AnswerKind.CLARIFY,
            clarify=ClarifyRequest(question="Hangisi?", options=options),
        )

    valid = verify_answer(clarify(1, 2), SOURCES, "tr")

    assert valid.status is VerificationStatus.CLARIFY
    assert valid.clarify_options == (1, 2)
    assert verify_answer(clarify(1, 9), SOURCES, "tr").status is VerificationStatus.FAILED


def test_concurrent_verification_gives_identical_results() -> None:
    target = answer(item("76,5."), item("78."))
    expected = verify_answer(target, SOURCES, "tr")

    with ThreadPoolExecutor(max_workers=8) as pool:
        results = list(pool.map(lambda _: verify_answer(target, SOURCES, "tr"), range(200)))

    assert all(result == expected for result in results)


@pytest.mark.parametrize(
    ("quote", "expected"),
    [
        ("Remedy: and check", True),
        ("Remedy: turn check", False),
        ("Code: turn off", False),
        ("Code: E050 | Remedy: off and", False),
    ],
)
def test_field_quote_requires_contiguous_text_in_the_named_cell(quote: str, expected: bool) -> None:
    sources = {1: PromptSource(number=1, text="Code: E050 | Remedy: turn off and check")}

    assert verify_item(item("Kontrol edin.", quote=quote), sources, "tr").ok is expected


def test_one_source_can_hold_all_options_of_a_clarification() -> None:
    answer = ModelAnswer(
        kind=AnswerKind.CLARIFY,
        items=(),
        clarify=ClarifyRequest(question="Hangi beden?", options=(ClarifyOption(source_no=1),)),
    )

    result = verify_answer(answer, SOURCES, "tr")

    assert result.status is VerificationStatus.CLARIFY
    assert result.clarify_options == (1,)


def test_sentence_failing_only_on_its_unit_carries_its_quote() -> None:
    sources = {1: PromptSource(number=1, text="Bel | M: 40,5 | L: 42,5")}

    check = verify_item(item("L beden bel 42,5 cm.", quote="L: 42,5"), sources, "tr")

    assert not check.ok
    assert check.quote == "L: 42,5"


@pytest.mark.parametrize(
    "text",
    [
        "L beden bel 42,5 cm, M beden 99.",  # birim dışında bir sorun daha var
        "L beden bel 42,5.",  # geçen cümle alıntı gerektirmez
    ],
)
def test_quote_is_only_for_a_unit_only_failure(text: str) -> None:
    sources = {1: PromptSource(number=1, text="Bel | M: 40,5 | L: 42,5")}

    assert verify_item(item(text, quote="L: 42,5"), sources, "tr").quote is None


def test_sentence_failing_only_on_a_foreign_script_carries_no_quote() -> None:
    """Alıntı yalnız tek sorun birimse gösterilir; başka tek sorun cümleyi alıntısız gizler."""
    sources = {1: PromptSource(number=1, text="Bel | M: 40,5 | L: 42,5")}

    check = verify_item(item("L beden bel 42,5 金额.", quote="L: 42,5"), sources, "tr")

    assert check.problems == ("cümlede başka alfabeden karakter",)
    assert check.quote is None


def test_sentence_failing_on_its_unit_and_a_foreign_script_carries_no_quote() -> None:
    sources = {1: PromptSource(number=1, text="Bel | M: 40,5 | L: 42,5")}

    check = verify_item(item("L beden bel 42,5 cm 金额.", quote="L: 42,5"), sources, "tr")

    assert len(check.problems) == 2
    assert check.quote is None


def _single(source: str, text: str, language: str = "tr", source_language: str = "tr") -> bool:
    sources = {1: PromptSource(number=1, text=source, language=source_language)}
    return verify_item(item(text, quote=source), sources, language).ok


def test_turkish_ten_written_as_a_word_is_checked() -> None:
    assert not _single("Bekleme 5 dakikadır", "Bekleme on dakikadır.")
    assert _single("Bekleme 10 dakikadır", "Bekleme on dakikadır.")


def test_turkish_ten_in_the_source_backs_only_the_same_written_phrase() -> None:
    assert _single("Bekleme süresi on dakikadır", "Bekleme on dakikadır.")
    assert not _single("Click on Save ve on dakika bekleyin", "Bekleme on saniyedir.")
    assert not _single("Click on Save ve bekleyin", "Bekleme on dakikadır.")
    assert not _single("Bekleme süresi on dakikadır", "Bekleme on dakikadır.", source_language="")
    assert not _single("Turn on the switch", "Şalteri on kez açın.", source_language="en")


@pytest.mark.parametrize(
    ("source", "text"),
    [
        ("Bekleme süresi on dakikadır", "Bekleme 10 dakikadır."),
        ("Anahtarı ON konumuna getirin", "Anahtarı 10 numaralı konuma getirin."),
        ("Click on Save ve bekleyin", "Bekleme 10 olmalıdır."),
    ],
)
def test_word_on_in_the_source_never_backs_the_digit_ten(source: str, text: str) -> None:
    assert not _single(source, text)


@pytest.mark.parametrize(
    ("source", "text", "ok"),
    [
        ("Bekleme 10 dakika sürer", "On dakika bekleyin.", True),
        ("Fırın 10 mm açık; 3 dakika bekleyin", "On dakika bekleyin.", False),
        ("Paket: 10 adet somun, beş vida", "On beş vida takın.", False),
        ("Süre: 10", "Süre on.", True),
    ],
)
def test_written_ten_needs_the_same_following_word(source: str, text: str, ok: bool) -> None:
    assert _single(source, text) is ok


def test_switch_state_on_is_not_a_number() -> None:
    assert _single(
        "Set the power switch to ON", "Güç anahtarını ON konumuna getirin.", source_language="en"
    )


def test_english_on_is_not_a_number_in_an_english_answer() -> None:
    assert _single("Turn on the switch", "Turn on the switch.", language="en", source_language="en")


@pytest.mark.parametrize(
    ("source", "text"),
    [
        ("Price 1,234.50 USD", "Fiyat 1,234 USD."),
        ("Fiyat 1.234,50", "Fiyat 1.234."),
        ("Tarih 12.05.2024", "Yıl 2024."),
    ],
)
def test_value_cut_from_a_grouped_number_is_not_verified(source: str, text: str) -> None:
    assert not _single(source, text)


def test_grouped_number_written_the_same_is_verified() -> None:
    assert _single("Fiyat 1.234,50 TL", "Fiyat 1.234,50 TL.")


def test_gr_is_grams_only_in_a_turkish_document() -> None:
    assert _single("Weight 5 gr", "Ağırlık 5 gr.", source_language="en", language="en")
    assert not _single("Weight 5 gr", "Ağırlık 5 g.", source_language="en", language="en")
    assert _single("Ağırlık 5 gr", "Weight 5 g.", language="en")


@pytest.mark.parametrize(
    ("source", "text", "ok"),
    [
        ("Ağırlık: 500", "Ağırlık 500 gr.", False),
        ("Hacim: 2", "Hacim 2 lt.", False),
        # "g" ivme de olabilir: kaynaktaki "g" cümledeki "gr"yi karşılamaz, tersi karşılar.
        ("Ağırlık 500 g", "Ağırlık 500 gr.", False),
        ("Ağırlık 500 gr", "Ağırlık 500 g.", True),
        ("Hacim 2 lt", "Hacim 2 l.", True),
    ],
)
def test_turkish_unit_abbreviations_are_units(source: str, text: str, ok: bool) -> None:
    assert _single(source, text) is ok


TABLE_SOURCES = {
    1: PromptSource(
        number=1,
        text="Dim: BW005 | Description: Chest Width | LG: 25 | XL: 26 1/2",
        context="Tech pack · POMs",
        is_table_row=True,
    ),
    2: PromptSource(number=2, text="Dim: BW005 Chest Width LG 25 ve AB030 Across Shoulder"),
}


def test_code_of_the_quoted_table_row_may_appear_in_the_sentence() -> None:
    """Model değeri ("LG: 25") alıntılar, satırın kodunu cümleye yazar; aynı satırdır."""
    check = verify_item(item("LG beden BW005 25.", quote="LG: 25"), TABLE_SOURCES, "tr")

    assert check.ok, check.problems


def test_code_of_another_row_is_still_rejected() -> None:
    check = verify_item(item("LG beden AB030 25.", quote="LG: 25"), TABLE_SOURCES, "tr")

    assert not check.ok
    assert any("ab030" in problem for problem in check.problems)


def test_code_outside_the_quote_of_a_text_source_is_still_rejected() -> None:
    check = verify_item(item("LG beden AB030 25.", quote="LG 25", source_no=2), TABLE_SOURCES, "tr")

    assert not check.ok


COVER = PromptSource(
    number=1,
    text="Fit Approved, Hold Sampling Main Material # Sample Status Supplier Request Round",
)


def test_sentence_claiming_the_document_lacks_something_is_not_verified() -> None:
    """Ölçüm kaydındaki cümle (2026-11-15): alıntı birebir, sayı ve kod yok; yine de geçmemeli."""
    sentence = (
        "Numune durumu (Sample Status) belgede belirtilmemiştir; ancak Fit Onaylanmıştır"
        " (Fit Approved)."
    )

    check = verify_item(item(sentence, quote="Fit Approved"), {1: COVER}, "tr")

    assert not check.ok
    assert check.problems == (ABSENCE_CLAIM,)
    assert check.quote is None


@pytest.mark.parametrize(
    "sentence",
    [
        "Numune durumu belgede yer almıyor.",
        "Bu değer kaynakta bulunmuyor.",
        "Tolerans föyde geçmiyor.",
        "Ana kumaş için bilgi yok.",
        "Numune durumu belgede bulunamadı.",
        "BELGEDE BELİRTİLMEMİŞTİR.",
        "The sample status is not specified in the document.",
        "The document does not mention the supplier round.",
        "There is no information about the fit type.",
        "Numune durumu belgede belirtilmedi.",
        "Tolerans belirtilmediği için ölçü verilemez.",
        "Değer belgede belirtilmediğinden verilemez.",
        "Tolerans belgede belirtilmemiş.",
    ],
)
def test_absence_claims_in_turkish_and_english_are_caught(sentence: str) -> None:
    check = verify_item(item(sentence, quote="Fit Approved"), {1: COVER}, "tr")

    assert ABSENCE_CLAIM in check.problems


@pytest.mark.parametrize(
    "sentence",
    [
        "Başlamış bir siparişten transfer yapılmasına izin verilmez.",
        "Numune durumu Fit Approved olarak belirtilmiştir.",
        "Değer kapak sayfasında belirtilmektedir.",
        "Numune durumunun belirtilmesi gerekir.",
        "Bu değer finansal raporlamada kullanılır; başka işlevi etkilemez.",
        "Yetkisi olmayan kullanıcı listeyi görüntüleyebilir.",
        "Transferring from a started order is not allowed.",
        "Yük %200'ü geçerse çubuğun tepesi gösterilmez.",
        "Planlama tahtası açıkken FastReact kapanmaz.",
        "Fiyat henüz verilmedi.",
        # Koşul ulacı ("unless") olumsuzluk değildir: "Aksi belirtilmedikçe, en fazla 5 birim".
        "Aksi belirtilmedikçe, tek koliden en fazla 5 birim çekilebilir.",
        "Talimatta aksi yer almadıkça hız 3000 sti/min olur.",
        # Aynı koşulun öbür yazılışları: sürece, takdirde, -diğinde, -mişse, -diyse, "-di ise".
        "Aksi belirtilmediği sürece, tek koliden en fazla 5 birim çekilebilir.",
        "Aksi belirtilmediği takdirde koli başına 5 birim çekilir.",
        "Aksi belirtilmediğinde tolerans ±1/4 olur.",
        "Aksi belirtilmemişse dikiş payı 1 cm'dir.",
        "Aksi belirtilmediyse etiket sol yan dikişe takılır.",
        "Talimatta aksi yer almadığı sürece hız 3000 sti/min olur.",
    ],
)
def test_negatives_and_positive_statements_are_not_absence_claims(sentence: str) -> None:
    check = verify_item(item(sentence, quote="Fit Approved"), {1: COVER}, "tr")

    assert ABSENCE_CLAIM not in check.problems


def test_absence_stated_by_the_source_itself_passes() -> None:
    source = PromptSource(number=1, text="Tolerance: not specified for this size.")

    turkish = verify_item(
        item("Bu beden için tolerans belirtilmemiştir.", quote=source.text), {1: source}, "tr"
    )
    english = verify_item(
        item("Tolerance is not specified.", quote="not specified"), {1: source}, "en"
    )

    assert turkish.ok and english.ok


@pytest.mark.parametrize(
    "sentence",
    [
        "Kaynaklarda sadece Dış paça için bilgi var.",
        "Kaynaklarda sadece Kalça için bilgi var.",
        "Kaynaklarda sadece Bel için bilgi var.",
        "Belgede yalnızca numune durumu yazıyor.",
        "The document only covers the hip measurement.",
    ],
)
def test_sentence_about_the_sources_without_a_value_is_not_verified(sentence: str) -> None:
    """Sınır seti A4 (2026-11-17): alıntı birebir, sayı ve kod yok; kapsam iddiası denetlenemez."""
    check = verify_item(item(sentence, quote="İç paça"), SOURCES, "tr")

    assert check.problems == (ABSENCE_CLAIM,)


def test_sentence_about_the_sources_with_a_checked_value_passes() -> None:
    check = verify_item(
        item("Belgede belirtildiğine göre iç paça 76,5.", quote="İç paça | M: 76,5"), SOURCES, "tr"
    )

    assert check.ok


def test_source_talk_from_the_source_itself_passes() -> None:
    source = PromptSource(number=1, text="Bu belgede yalnızca erkek ürünleri anlatılır.")

    check = verify_item(
        item("Belgede yalnızca erkek ürünleri anlatılır.", quote=source.text), {1: source}, "tr"
    )

    assert check.ok


BOM_ROW = (
    "Material Details: TT-100157/ECO100 Recycled Thread | Qty: 60.0000 | "
    "100: White // Venom Red: White 100 | 001: Black // Blue Haze: Black 001"
)
BOM_SOURCES = {
    1: PromptSource(
        number=1, text=BOM_ROW, title="6029322-SS27-6029322-US-TORCH", is_table_row=True
    ),
    2: PromptSource(number=2, text="Season: SS27", title="6013448-SS26-6013448-US-NEXUS"),
}
BLACK = "001: Black // Blue Haze: Black 001"


def _bom_check(
    text: str, asked: str, previous: str = "", source_no: int = 1
) -> tuple[VerificationStatus, tuple[str, ...]]:
    result = verify_answer(
        answer(item(text, quote=BLACK, source_no=source_no)), BOM_SOURCES, "tr", asked, previous
    )
    return result.status, result.problems


def test_model_number_of_the_cited_document_passes_when_the_user_said_it() -> None:
    status, problems = _bom_check(
        "6029322 modelinde TT-100157 ipliği 001 kodunda Black 001 renktedir.",
        asked="6029322'de TT-100157 ipliği 001 kodunda hangi renk",
    )

    assert (status, problems) == (VerificationStatus.VERIFIED, ())


def test_model_number_from_the_previous_turn_passes() -> None:
    status, _ = _bom_check(
        "6029322 modelinde TT-100157 ipliği 001 renk yolunda Black 001'dir.",
        asked="peki 001?",
        previous="001 6029322 tt-100157",
    )

    assert status is VerificationStatus.VERIFIED


def test_model_number_the_user_did_not_say_is_hidden() -> None:
    status, problems = _bom_check(
        "6029322 modelinde TT-100157 ipliği 001 kodunda Black 001 renktedir.",
        asked="TT-100157 ipliği 001 kodunda hangi renk",
    )

    assert status is VerificationStatus.FAILED
    assert "6029322" in problems[0]


def test_other_number_than_the_title_model_number_is_hidden() -> None:
    status, problems = _bom_check(
        "6029322 modelinde TT-100157 ipliği Black 001 renktedir; miktarı 60.",
        asked="6029322'de TT-100157 ipliği 001 kodunda hangi renk",
    )

    assert status is VerificationStatus.FAILED
    assert problems == ("cümlede kendi alıntısında olmayan sayı: ['60']",)


def test_model_number_of_another_document_is_hidden() -> None:
    status, problems = _bom_check(
        "6013448 modelinde TT-100157 ipliği 001 kodunda Black 001 renktedir.",
        asked="6013448'de TT-100157 ipliği 001 kodunda hangi renk",
    )

    assert status is VerificationStatus.FAILED
    assert "6013448" in problems[0]


_TIER_QUOTE = "Audit score: ≥92% (Team A)"


def _tier_check(
    text: str, source: str, section: str = "", title: str = "Program QM", asked: str = ""
) -> tuple[VerificationStatus, tuple[str, ...]]:
    sources = {
        1: PromptSource(number=1, text=source, title=title, context=f"{title} {section}".strip())
    }
    question = asked or "Tier 3 bir fabrikada denetim puanı en az ne olmalı"
    result = verify_answer(answer(item(text, quote=_TIER_QUOTE)), sources, "tr", question)
    return result.status, result.problems


_TIER_SENTENCE = "Tier 3 bir fabrikada denetim puanı (Team A) ≥92% olmalıdır."


_TIER_SECTION = "1.2 Program · Tier 3: Trusted · Key expectations:"


def test_asked_label_number_passes_when_the_section_path_names_it() -> None:
    # Günlük 2614: "Level 4" soruda ve cümlede, alıntıda değil; bölüm yolu adlandırıyor.
    status, problems = _tier_check(_TIER_SENTENCE, f"{_TIER_QUOTE}.", _TIER_SECTION)

    assert (status, problems) == (VerificationStatus.VERIFIED, ())


@pytest.mark.parametrize(
    ("source", "section", "title", "asked", "text"),
    [
        # Bugünkü 2614: "Level 4" yalnız parça metninde, bölüm yolu "Key expectations:".
        (f"{_TIER_QUOTE}. Tier 3 status.", "Key expectations:", "Program QM", "", _TIER_SENTENCE),
        (f"{_TIER_QUOTE}.", "Key expectations:", "Tier 3 QM", "", _TIER_SENTENCE),
        (f"{_TIER_QUOTE}.", _TIER_SECTION, "Program QM", "Denetim puanı kaç", _TIER_SENTENCE),
        (f"{_TIER_QUOTE}.", _TIER_SECTION, "Program QM", "", "3 kez ölçülür; puan ≥92%."),
        (f"{_TIER_QUOTE}.", "Tier 2: Growing", "Program QM", "", _TIER_SENTENCE),
    ],
    ids=[
        "yalniz-parca-metni",
        "yalniz-belge-adi",
        "kullanici-soylemedi",
        "baska-sozcuk",
        "baska-sayi",
    ],
)
def test_asked_label_number_is_hidden_without_the_same_pair_in_the_section(
    source: str, section: str, title: str, asked: str, text: str
) -> None:
    status, problems = _tier_check(text, source, section, title=title, asked=asked)

    assert status is VerificationStatus.FAILED
    assert problems == ("cümlede kendi alıntısında olmayan sayı: ['3']",)


def test_value_the_user_proposed_is_not_backed_by_another_row_of_the_chunk() -> None:
    # İnceleme: parça metni kanıt sayılsaydı "hız 120" (Hat A) Hat B'nin değeri diye geçerdi.
    sources = {
        1: PromptSource(
            number=1, text="Hat A: hız 120. Hat B: hız 90.", title="Hat", context="Hat Hızlar"
        )
    }
    result = verify_answer(
        answer(item("Hat B hız 120 olmalıdır.", quote="Hat B: hız 90")),
        sources,
        "tr",
        "Hat B hız 120 mi?",
    )

    assert result.status is VerificationStatus.FAILED


@pytest.mark.parametrize(
    ("title", "value"),
    [
        ("Klima 12000 BTU Kılavuzu", "12000 BTU"),
        ("Sipariş 45000", "45000 adet"),
        ("Klima-12000-BTU", "12000 BTU"),
        ("Sipariş-45000", "45000 adet"),
    ],
)
def test_title_number_outside_the_first_part_is_hidden(title: str, value: str) -> None:
    number = value.split()[0]
    sources = {1: PromptSource(number=1, text="Renk: Black 001", title=title)}
    result = verify_answer(
        answer(item(f"Miktar {value}, renk Black 001.", quote="Renk: Black 001")),
        sources,
        "tr",
        asked=f"{number} için renk ne?",
    )

    assert result.status is VerificationStatus.FAILED
    assert number in result.problems[0]


# Alıntıyı içeren hücrenin başlığındaki sayı (renk yolu, sayısal beden), kullanıcı söylediyse.
@pytest.mark.parametrize(
    ("text", "quote", "asked", "passes"),
    [
        # a. renk yolu soruda, değer "Black" alıntılandı
        ("İplik 001 kodunda Black renktedir.", "Black", "TT-100157 001 hangi renk?", True),
        # b. renk yolu soruda yok
        ("İplik 001 kodunda Black renktedir.", "Black", "TT-100157 hangi renk?", False),
        # c. sayı başka hücrenin (100) başlığı
        ("İplik 100 kodunda Black renktedir.", "Black", "TT-100157 100 hangi renk?", False),
        # f. cümlede 001, alıntı 100 sütunundan (niteleyici kuralıyla birlikte)
        ("İplik 001 kodunda White renktedir.", "White", "TT-100157 001 hangi renk?", False),
    ],
)
def test_number_from_the_quoted_cell_label_passes_when_the_user_said_it(
    text: str, quote: str, asked: str, passes: bool
) -> None:
    result = verify_answer(answer(item(text, quote=quote)), BOM_SOURCES, "tr", asked)

    assert (result.status is VerificationStatus.VERIFIED) is passes, result.problems
    if not passes:
        assert any("sayı" in problem for problem in result.problems)


SIZE_ROW = "Ölçü noktası: Bel | 36: 72,0 | 38: 76,0 | 40: 80,0"
SIZE_SOURCES = {1: PromptSource(number=1, text=SIZE_ROW, title="Föy", is_table_row=True)}


@pytest.mark.parametrize(
    ("text", "asked", "passes"),
    [
        # d. sayısal beden sütunu: soruda 38 var / yok
        ("38 beden bel 76,0.", "38 beden bel kaç?", True),
        ("38 beden bel 76,0.", "bel kaç?", False),
        # e. sütun adı alıntılanan hücrenin değil, aynı satırdaki başka hücrenin başlığı
        ("36 beden bel 76,0.", "36 beden bel kaç?", False),
    ],
)
def test_numeric_size_label_of_the_quoted_cell(text: str, asked: str, passes: bool) -> None:
    result = verify_answer(answer(item(text, quote="76,0")), SIZE_SOURCES, "tr", asked)

    assert (result.status is VerificationStatus.VERIFIED) is passes, result.problems


@pytest.mark.parametrize(
    ("row", "quotes", "asked", "text"),
    [
        # alıntı başka hücrenin sayısının parçası ("72" / "72,5")
        ("Ölçü: Bel | 36: 72 | 38: 72,5", ["72"], "38 beden bel kaç?", "38 beden bel 72."),
        # alıntı birden çok hücrede geçiyor ("Black" / "Jet Black")
        (
            "001: Navy: Black 001 | 100: Red: Jet Black 690",
            ["Black"],
            "100 hangi renk?",
            "100 kodunda Black renktedir.",
        ),
        # iki alıntı iki ayrı hücreden
        (
            "Ölçü: Bel | 36: 72,0 | 38: 76,0",
            ["72,0", "76,0"],
            "38 beden bel kaç?",
            "38 beden bel 72,0, 76,0 değil.",
        ),
        # başlık sayısı değerin yerine yazılmış
        ("Ölçü: Bel | 36: 72,0 | 38: 76,0", ["76,0"], "38 beden bel kaç?", "Bel ölçüsü 38."),
    ],
)
def test_cell_label_exemption_stays_closed_when_the_cell_is_not_certain(
    row: str, quotes: list[str], asked: str, text: str
) -> None:
    sources = {1: PromptSource(number=1, text=row, title="Föy", is_table_row=True)}
    model_item = ModelItem(text=text, quotes=tuple(Quote(source_no=1, text=q) for q in quotes))

    result = verify_answer(answer(model_item), sources, "tr", asked)

    assert result.status is VerificationStatus.FAILED
    assert any("sayı" in problem for problem in result.problems)


def test_cell_label_exemption_does_not_apply_to_prose() -> None:
    sources = {1: PromptSource(number=1, text="Adım 2: Vida 4 tur çevrilir.", title="Kılavuz")}

    result = verify_answer(
        answer(item("Vida 2 tur çevrilir.", quote="Vida")), sources, "tr", "adım 2'de vida kaç tur?"
    )

    assert result.status is VerificationStatus.FAILED


# Ayrık alıntı ve tek varyantlı satır (S2, kararlar "Ayrık alıntı" ve "Kural D")
_TITLE = "6029278-SS27-6029278-US-T...RDEN LIMITED – 603186 – JADE TEXTILE CAIRO – Egypt"
_WHITE_ROW = (
    "Material Details: KNT-226131/LIVe Jersey -60/40 -140 gms - Single Dye Cotton - Medium "
    "Heather - Egypt version - VIRGIN POLY/YESIM - EG/N54340/Development Complete/145.0g/60% "
    'Cotton, 40% Polyester/57.1" | Location: A | Qty: 0.0000 | Usage: ALL UNLESS NOTED | '
    "100: White // Racer Red: White 100"
)
_KHAKI_ROW = (
    "Material Details: KNT-226129/LIVe Jersey -60/40 -140 gms - Union Dyed Solid - Resource in "
    "Yesim Egypt - GB pilling can pass grade 3 at parameter E - VIRGIN POLY/YESIM - "
    'EG/N40005/E/Development Complete/145.0g/60% Cotton, 40% Polyester/57.1" | Location: A | '
    "Qty: 0.0000 | Usage: ALL UNLESS NOTED | 299: City Khaki // Castlerock: City Khaki 299"
)
_BOM_QUESTION = "6029278 tişörtün beyaz renginde gövde kumaşı hangisi"


def _row(number: int, text: str) -> PromptSource:
    return PromptSource(number=number, text=text, is_table_row=True, language="en", title=_TITLE)


_BOM = {1: _row(1, _WHITE_ROW), 2: _row(2, _KHAKI_ROW), 3: _row(3, "Beden S: 72,0 | Beden M: 74,0")}


def _check(text: str, *quotes: tuple[int, str]) -> ItemCheck:
    model_item = ModelItem(text=text, quotes=tuple(Quote(source_no=n, text=q) for n, q in quotes))
    return verify_item(model_item, _BOM, "tr", build_qualifiers(_BOM, asked=_BOM_QUESTION))


def test_two_quotes_from_the_same_row_back_the_white_body_fabric() -> None:
    check = _check(
        "Beyaz renkte gövde kumaşı KNT-226131.",
        (1, "Material Details: KNT-226131/LIVe Jersey -60/40 -140 gms"),
        (1, "100: White // Racer Red: White 100"),
    )

    assert check.ok, check.problems


def test_quote_joined_with_an_ellipsis_is_matched_piece_by_piece() -> None:
    joined = "Material Details: KNT-226131/LIVe Jersey -60/40 -140 gms … 100: White // Racer Red"

    assert _check("Beyaz renkte gövde kumaşı KNT-226131.", (1, joined)).ok


def test_trailing_ellipsis_marks_a_cut_quote() -> None:
    cut = (1, "Material Details: KNT-226131/LIVe Jersey -60/40 -140 gms - Single Dye Cotton...")
    colour = (1, "100: White // Racer Red: White 100")

    assert _check("Beyaz renkte gövde kumaşı KNT-226131.", cut, colour).ok


def test_quotes_from_different_rows_are_not_joined() -> None:
    check = _check(
        "Beyaz renkte gövde kumaşı KNT-226129.",
        (2, "Material Details: KNT-226129/LIVe Jersey -60/40 -140 gms"),
        (1, "100: White // Racer Red: White 100"),
    )

    assert not check.ok
    assert "alıntılar farklı kaynaklardan birleştirilmiş" in check.problems


@pytest.mark.parametrize(
    "joined",
    ["Beden S: … 74,0", "S: 72,0 | Beden M … 74,0"],
    ids=["etiketten-kopuk-deger", "hucre-ortasindan"],
)
def test_value_cut_off_from_its_label_is_rejected(joined: str) -> None:
    check = _check("S beden 74,0.", (3, joined))

    assert not check.ok
    assert any("hücre başında değil" in problem for problem in check.problems)


def test_pieces_must_keep_the_source_order() -> None:
    reversed_pieces = "100: White // Racer Red … Material Details: KNT-226131/LIVe Jersey"

    assert not _check("Beyaz renkte gövde kumaşı KNT-226131.", (1, reversed_pieces)).ok


@pytest.mark.parametrize(
    "text",
    [
        "6029278 tişörtün beyaz renginde gövde kumaşı KNT-226129.",
        "Beyaz renkte gövde kumaşı KNT-226129.",
        "White // Racer Red renginde gövde kumaşı KNT-226129.",
    ],
    ids=["model-numarasiyla", "kisa", "baska-satirin-varyant-adi"],
)
def test_single_variant_row_needs_its_own_variant(text: str) -> None:
    """Kural 1: City Khaki satırının kumaşı "beyaz" diye doğrulanmaz (Kural D)."""
    check = _check(text, (2, "Material Details: KNT-226129/LIVe Jersey -60/40 -140 gms"))

    assert not check.ok
    assert any("varyant hücresi alıntıda değil" in problem for problem in check.problems)


def test_own_variant_name_in_the_sentence_is_enough() -> None:
    check = _check(
        "White // Racer Red renginde gövde kumaşı KNT-226131.",
        (1, "Material Details: KNT-226131/LIVe Jersey -60/40 -140 gms"),
    )

    assert check.ok, check.problems


def test_row_shared_by_several_variants_is_outside_rule_d() -> None:
    shared = _row(
        1,
        "Material Details: TT-100157/ECO100 Thread | 100: White // Racer Red: White 100 | "
        "299: City Khaki // Castlerock: City Khaki 299",
    )
    model_item = item("İplik TT-100157.", quote="Material Details: TT-100157/ECO100 Thread")

    assert verify_item(model_item, {1: shared}, "tr").ok


@pytest.mark.parametrize(
    ("row", "joined", "text"),
    [
        ("Beden S: 72,0 | Beden M: 74,0", "Beden S: … Beden M: 74,0", "S beden 74,0."),
        ("Ölçü: Göğüs | 38: 72,0 | 40: 74,0", "38: 72,0 … 40: 74,0", "38 beden göğüs 74,0."),
    ],
    ids=["kural-b", "kural-c"],
)
def test_ellipsis_quote_does_not_bypass_rules_b_and_c(row: str, joined: str, text: str) -> None:
    sources = {1: _row(1, row)}
    check = verify_item(item(text, quote=joined), sources, "tr", build_qualifiers(sources, ""))

    assert not check.ok


def _variant_check(asked: str, previous: str = "", text: str = "Gövde kumaşı KNT-226131.") -> bool:
    qualifiers = build_qualifiers(_BOM, asked=asked, previous=previous)
    quote = "Material Details: KNT-226131/LIVe Jersey -60/40 -140 gms"
    return verify_item(item(text, quote=quote), _BOM, "tr", qualifiers).ok


def test_own_variant_name_in_this_question_is_enough() -> None:
    assert _variant_check("White // Racer Red gövde kumaşı hangisi")


def test_previous_turn_does_not_name_the_variant_of_this_answer() -> None:
    assert not _variant_check("peki City Khaki?", previous="White // Racer Red gövde kumaşı")


def test_variant_name_inside_a_longer_name_is_not_its_own() -> None:
    off_white = _row(4, "Material Details: KNT-9 | 200: Off White // Navy: Off White 200")
    sources = {**_BOM, 4: off_white}
    qualifiers = build_qualifiers(sources, asked="Off White // Navy gövde kumaşı hangisi")
    quote = "Material Details: KNT-226131/LIVe Jersey -60/40 -140 gms"
    shared = _row(1, _WHITE_ROW.replace("100: White // Racer Red", "100: White // Navy"))
    sources[1] = shared

    assert not verify_item(
        item("Gövde kumaşı KNT-226131.", quote=quote), sources, "tr", qualifiers
    ).ok


def test_source_that_itself_writes_dots_is_matched_whole() -> None:
    sources = {1: PromptSource(number=1, text="Lütfen bekleyin... ve sonra OK'a basın.")}

    assert verify_item(item("Bekleyin.", quote="Lütfen bekleyin... ve sonra"), sources, "tr").ok


@pytest.mark.parametrize("quote", ["…", "", "..."])
def test_empty_ellipsis_quote_is_rejected(quote: str) -> None:
    assert not verify_item(item("İç paça 76,5.", quote=quote), SOURCES, "tr").ok


# Kural E: önekli etiketin değeri öneksiz etiket diye sunulamaz (#2389, kural 1)
_CHART_QUOTE = "Chart Size Range | Apparel (XS-5XL)"
_CHART_ROW = (
    "Measurement Chart | 6013448-FW27-MMC-US | Chart Size Range | Apparel (XS-5XL) | "
    "Fit Type Regular"
)
_SIZE_ROW = "Sub Category | Sportstyle | Size Range | XS-4XL, SMT-4XLT"


def _sized(title: str, *rows: str) -> dict[int, PromptSource]:
    return {
        n: PromptSource(number=n, text=row, is_table_row=True, language="en", title=title)
        for n, row in enumerate(rows, start=1)
    }


def _prefixed(text: str, quote: str, source_no: int = 1) -> ItemCheck:
    sources = _sized("6013448-FW27", _CHART_ROW, _SIZE_ROW)
    qualifiers = build_qualifiers(sources, asked="6013448'in beden aralığı nedir")
    return verify_item(item(text, quote=quote, source_no=source_no), sources, "tr", qualifiers)


@pytest.mark.parametrize(
    ("text", "quote"),
    [
        ("6013448 modelinin beden aralığı XS-5XL'dir.", _CHART_ROW),
        (
            "Apparel için beden aralığı XS-5XL olarak belirtilmiştir.",
            "Chart Size Range | Apparel (XS-5XL)",
        ),
        (
            "Beden aralığı Apparel (XS-5XL) olarak belirtilmiştir.",
            "Chart Size Range | Apparel (XS-5XL)",
        ),
    ],
    ids=["2389", "2279", "2311"],
)
def test_prefixed_label_value_shown_as_the_plain_label_is_hidden(text: str, quote: str) -> None:
    check = _prefixed(text, quote)

    assert not check.ok
    assert any("önekli etiketin değeri" in problem for problem in check.problems)


def test_prefixed_label_named_in_the_sentence_passes() -> None:
    assert _prefixed(
        "Apparel için Chart Size Range XS-5XL.", "Chart Size Range | Apparel (XS-5XL)"
    ).ok


def test_plain_label_value_passes() -> None:
    check = _prefixed(
        "6013448'in beden aralığı XS-4XL, SMT-4XLT.", "Size Range | XS-4XL, SMT-4XLT", 2
    )

    assert check.ok, check.problems


def test_template_range_is_not_the_product_size_range() -> None:
    """S1 (b) denemesi: #104 şablon aralığı ürünün beden aralığı diye doğrulanıyordu."""
    sources = _sized(
        "6026412-SS28",
        "Template Name | (boş) | Chart Size Range | XXS-4XL | Fit Reference",
        "Sub Category | Global Football | Size Range | XS-XXL(4)",
    )
    model_item = item(
        "Challenger Train Pant XXS-4XL beden aralığında üretilmektedir.",
        quote="Chart Size Range | XXS-4XL",
    )

    assert not verify_item(model_item, sources, "tr", build_qualifiers(sources, asked="")).ok


def test_prefixed_label_without_its_plain_twin_is_not_checked() -> None:
    sources = _sized("6013448-FW27", _CHART_ROW)
    model_item = item("Beden aralığı XS-5XL.", quote="Chart Size Range | Apparel (XS-5XL)")

    assert verify_item(model_item, sources, "tr", build_qualifiers(sources, asked="")).ok


def test_plain_twin_elsewhere_in_the_document_hides_the_prefixed_value() -> None:
    """#2598 (2026-12-04): çeviri düştü, "Size Range" satırı ilk 8'e girmedi; şablon aralığı
    "beden aralığı" diye gösterildi. Öneksiz satır belgenin başka bir parçasında yeter."""
    sources = _sized("6013448-FW27", _CHART_ROW)
    labels = {"6013448-FW27": table_labels([_SIZE_ROW])}
    raw = item("6013448 için beden aralığı XS-5XL'dir.", quote="Apparel (XS-5XL)")
    qualifiers = build_qualifiers(sources, "6013448'in beden aralığı nedir?", "", labels)

    check = verify_item(raw, sources, "tr", qualifiers)

    assert not check.ok
    assert any("önekli etiketin değeri" in problem for problem in check.problems)


@pytest.mark.parametrize(
    ("text", "quote", "row"),
    [
        ("Apparel için Chart Size Range XS-5XL.", _CHART_QUOTE, _CHART_ROW),
        ("6013448'in beden aralığı XS-4XL, SMT-4XLT.", "Size Range | XS-4XL, SMT-4XLT", _SIZE_ROW),
    ],
    ids=["onekle-soyleyen", "oneksiz-satirin-degeri"],
)
def test_document_labels_keep_correct_sentences(text: str, quote: str, row: str) -> None:
    sources = _sized("6013448-FW27", row)
    labels = {"6013448-FW27": table_labels([_SIZE_ROW, _CHART_ROW])}
    qualifiers = build_qualifiers(sources, "6013448'in beden aralığı nedir?", "", labels)

    check = verify_item(item(text, quote=quote), sources, "tr", qualifiers)

    assert check.ok, check.problems


def test_same_plain_value_elsewhere_does_not_lift_the_hiding() -> None:
    """İnceleme (kural 1): belgenin başka satırında öneksiz etiket önekli değerle aynı değeri
    taşısa da kaynaklardaki farklı değer gizlemeyi sürdürür."""
    sources = _sized(
        "Föy",
        "Model | PX-100 | Test Max Pressure | 15 bar",
        "Model | PX-100 | Max Pressure | 10 bar",
    )
    labels = {"Föy": table_labels(["Model | PX-200 | Max Pressure | 15 bar"])}
    model_item = item("PX-100'ün max pressure değeri 15 bar.", quote="Test Max Pressure | 15 bar")

    for given in (None, labels):
        qualifiers = build_qualifiers(sources, "PX-100 max pressure", "", given)
        assert not verify_item(model_item, sources, "tr", qualifiers).ok


def test_document_labels_of_another_document_are_not_compared() -> None:
    sources = _sized("6013448-FW27", _CHART_ROW)
    labels = {"Başka föy": table_labels([_SIZE_ROW])}
    model_item = item("Beden aralığı XS-5XL.", quote=_CHART_QUOTE)

    assert verify_item(model_item, sources, "tr", build_qualifiers(sources, "", "", labels)).ok


def test_verify_answer_passes_document_labels() -> None:
    sources = _sized("6013448-FW27", _CHART_ROW)
    model_answer = answer(item("Beden aralığı XS-5XL'dir.", quote=_CHART_QUOTE))
    labels = {"6013448-FW27": table_labels([_SIZE_ROW])}

    assert verify_answer(model_answer, sources, "tr").status is not VerificationStatus.FAILED
    assert verify_answer(model_answer, sources, "tr", document_labels=labels).status is (
        VerificationStatus.FAILED
    )


@pytest.mark.parametrize(
    "quote",
    ["Apparel (XS-5XL)", "Apparel (XS-5XL) | Fit Type Regular"],
    ids=["yalniz-deger", "deger-ve-komsu"],
)
def test_prefixed_value_quoted_without_its_label_is_hidden(quote: str) -> None:
    """İnceleme bulgusu: etiket hücresi alıntılanmasa da değer önekli etiketin değeridir."""
    assert not _prefixed("Beden aralığı XS-5XL'dir.", quote).ok


def test_shifted_form_row_is_still_checked() -> None:
    """Tek sayıda başlık hücresi çiftleri kaydırmaz (görülmemiş belge biçimi)."""
    sources = _sized(
        "6013448-FW27",
        "Fit Type Regular | Chart Size Range | Apparel (XS-5XL)",
        "Sportstyle | Size Range | XS-4XL, SMT-4XLT",
    )
    model_item = item("Beden aralığı XS-5XL'dir.", quote="Chart Size Range | Apparel (XS-5XL)")

    assert not verify_item(model_item, sources, "tr", build_qualifiers(sources, asked="")).ok


def test_labeled_cells_are_checked_too() -> None:
    sources = _sized("Föy", "Chart Size Range: Apparel (XS-5XL)", "Size Range: XS-4XL")
    model_item = item("Beden aralığı XS-5XL'dir.", quote="Chart Size Range: Apparel (XS-5XL)")

    assert not verify_item(model_item, sources, "tr", build_qualifiers(sources, asked="")).ok


@pytest.mark.parametrize(
    ("asked", "ok"),
    [
        ("6013448 chart size range nedir", True),
        ("Measurement Chart'ta beden aralığı ne", False),
    ],
    ids=["soru-tam-etiket", "baska-hucrenin-oneki-yetmez"],
)
def test_question_exempts_only_the_prefixed_label_itself(asked: str, ok: bool) -> None:
    sources = _sized("6013448-FW27", _CHART_ROW, _SIZE_ROW)
    model_item = item("Beden aralığı XS-5XL'dir.", quote=_CHART_QUOTE)

    assert verify_item(model_item, sources, "tr", build_qualifiers(sources, asked=asked)).ok is ok


def test_prefixed_label_in_another_document_is_not_compared() -> None:
    sources = {
        1: PromptSource(number=1, text=_CHART_ROW, is_table_row=True, language="en", title="A"),
        2: PromptSource(number=2, text=_SIZE_ROW, is_table_row=True, language="en", title="B"),
    }
    model_item = item("Beden aralığı XS-5XL'dir.", quote=_CHART_QUOTE)

    assert verify_item(model_item, sources, "tr", build_qualifiers(sources, asked="")).ok


# Hücre atlanmış alıntı (" | "): her parça aynı satırın tek bir hücresi (ürün sahibi, 2026-12-04)
_LUX = "Luxury Brands (e.g., Collection, Purple Label, and RRL)"
_ROW_77 = " | ".join(
    [
        "Applies to: > Lot Size: 10,001-35,000",
        f"{_LUX} > Measurement AQL 0.65 Tightened Level I > Sample Pull: 125",
        f"{_LUX} > Measurement AQL 0.65 Tightened Level I > Acc: 1",
        f"{_LUX} > Measurement AQL 0.65 Tightened Level I > Rej: 2",
        f"{_LUX} > Workmanship/Visual AQL 0.65 Tightened Level II > Sample Pull: 315",
        f"{_LUX} > Workmanship/Visual AQL 0.65 Tightened Level II > Acc: 3",
        f"{_LUX} > Workmanship/Visual AQL 0.65 Tightened Level II > Rej: 4",
    ]
)
_ROW_77_OTHER = _ROW_77.replace("10,001-35,000", "35,001-150,000").replace("315", "500")
_SAMPLE_315 = f"{_LUX} > Workmanship/Visual AQL 0.65 Tightened Level II > Sample Pull: 315"
_Q7 = (
    "RL Luxury markalarında 10,001-35,000 adetlik partide Workmanship/Visual AQL 0.65 için kaç "
    "adet numune çekilir (Sample Pull)?"
)


def _row_check(quote: str, *rows: str) -> ItemCheck:
    sources = {
        n: PromptSource(number=n, text=row, is_table_row=True, language="en", title="RL")
        for n, row in enumerate(rows or (_ROW_77,), start=1)
    }
    sentence = (
        "RL Luxury markalarında 10,001-35,000 adetlik partide Workmanship/Visual AQL 0.65 "
        "Tightened Level II için 315 adet numune çekilir."
    )
    return verify_item(item(sentence, quote=quote), sources, "tr", build_qualifiers(sources, _Q7))


def test_quote_skipping_cells_of_the_same_row_is_accepted() -> None:
    """Günlük 2603: model "Lot Size" hücresiyle "Sample Pull: 315" hücresini aradaki dört
    hücreyi atlayarak " | " ile birleştirdi; iki parça da satırın tam hücresidir."""
    check = _row_check(f"Lot Size: 10,001-35,000 | {_SAMPLE_315}")

    assert check.ok, check.problems


@pytest.mark.parametrize(
    "quote",
    [
        f"Lot Size: 10,001-35 | {_SAMPLE_315}",
        f"10,001-35,000 | {_SAMPLE_315}",
        "Lot Size: 10,001-35,000 | Sample Pull: 315",
        f"{_SAMPLE_315} | Lot Size: 10,001-35,000",
        f"Lot Size: 10,001-35,000 | {_SAMPLE_315.replace('315', '31')}",
    ],
    ids=[
        "hucrenin-yarisi",
        "basliksiz-deger",
        "belirsiz-yaprak-etiket",
        "ters-sira",
        "deger-yarisi",
    ],
)
def test_quote_skipping_cells_must_take_whole_cells(quote: str) -> None:
    check = _row_check(quote)

    assert not check.ok
    assert any("birebir değil" in problem for problem in check.problems)


def test_skipped_cells_must_come_from_the_same_row() -> None:
    """Parçalar aynı kaynağın farklı satırlarındaysa (iki satırlı parça) birleştirilemez."""
    two_rows = f"{_ROW_77_OTHER}\n{_ROW_77}"
    quote = f"Lot Size: 35,001-150,000 | {_SAMPLE_315}"

    check = _row_check(quote, two_rows)

    assert not check.ok


def test_skipped_cells_still_face_the_cell_rules() -> None:
    """Kural C atlanmış alıntının hücrelerini görür: "SM" hücresinin değeri "XS" diye söylenemez."""
    row = "Dim: SL095 | Tol (-): 0 | XS: 10 | SM: 11 | MD: 12"
    sources = {1: PromptSource(number=1, text=row, is_table_row=True, language="en")}
    model_item = item("SL095 XS bedende 11.", quote="Dim: SL095 | SM: 11")

    assert not verify_item(model_item, sources, "tr", build_qualifiers(sources, "SL095 XS")).ok


@pytest.mark.parametrize(
    ("row", "quote", "sentence"),
    [
        (
            f"Applies to: > Lot Size: 10,001-35,000 | Sample Pull: 200 | {_LUX} > Sample Pull: 315",
            "Lot Size: 10,001-35,000 | Sample Pull: 315",
            "10,001-35,000 adetlik partide 315 adet numune çekilir.",
        ),
        (
            "Beden: M | Göğüs: 46 | Plus 2X > Göğüs: 52",
            "Beden: M | Göğüs: 52",
            "M bedende göğüs ölçüsü 52.",
        ),
    ],
    ids=["duz-sample-pull", "duz-gogus"],
)
def test_dropped_level_must_not_hide_a_plain_cell_with_the_same_label(
    row: str, quote: str, sentence: str
) -> None:
    """İnceleme (kural 1): yolu olmayan aynı etiketli hücre de sayılır; atılan kat değeri ayırır."""
    sources = {1: PromptSource(number=1, text=row, is_table_row=True, language="tr")}

    check = verify_item(item(sentence, quote=quote), sources, "tr", build_qualifiers(sources, ""))

    assert not check.ok


def test_cell_rule_also_sees_the_written_pieces() -> None:
    """İnceleme: tam hücrenin uzun başlık yolu ("Std > Sample Pull") Kural C'yi kör etmesin;
    modelin yazdığı parça "Sample Pull" adını taşır, değeri 2 değildir."""
    row = "Std > Sample Pull: 125 | Std > Acc: 1 | Std > Rej: 2"
    sources = {1: PromptSource(number=1, text=row, is_table_row=True, language="tr")}
    model_item = item("Sample Pull 2 adettir.", quote="Sample Pull: 125 | Rej: 2")

    check = verify_item(model_item, sources, "tr", build_qualifiers(sources, ""))

    assert not check.ok
    assert any("adı geçen hücrenin değeri değil" in problem for problem in check.problems)


def test_skipped_cells_are_shown_apart_when_only_the_unit_is_wrong() -> None:
    """Birim yüzünden cümle yerine alıntı gösterilirse atlanan hücreler " … " ile ayrılır."""
    row = "Dim: SL095 | Tol (-): 0 | XS: 10 | SM: 11 | MD: 12"
    sources = {1: PromptSource(number=1, text=row, is_table_row=True, language="tr")}
    model_item = item("SL095 SM bedende 11 cm.", quote="Dim: SL095 | SM: 11")

    check = verify_item(model_item, sources, "tr", build_qualifiers(sources, "SL095 SM"))

    assert check.quote == "Dim: SL095 … SM: 11"


def test_variant_in_a_dropped_level_is_not_counted_as_quoted() -> None:
    """İnceleme (kural 1, Kural D): varyant adı atılan başlık katındaysa kullanıcının gördüğü
    alıntıda yoktur; satır tek varyanta ait olduğu için cümle gizlenir."""
    row = "Model: 6029278 | 100: White // Racer Red > Fabric: KNT-226131 | Size: M"
    sources = {1: PromptSource(number=1, text=row, is_table_row=True, language="en")}
    model_item = item(
        "6029278 siyah renkte gövde kumaşı KNT-226131.", quote="Model: 6029278 | Fabric: KNT-226131"
    )

    check = verify_item(model_item, sources, "tr", build_qualifiers(sources, "6029278 gövde"))

    assert not check.ok


@pytest.mark.xfail(strict=True, reason="bitişik kesir '11/4' okunuyor; düzeltme geri alındı")
@pytest.mark.parametrize(
    ("source", "sentence"),
    [
        # Bugün geçiyor, geçmemeli (kural 1): "1¼" → "11/4" okunur, cümledeki "11" kaynakta var
        # sayılır. Düzeltme iki incelemede kural 1 açığı verdiği için geri alındı (kararlar).
        ("Dikiş payı: 1¼", "Dikiş payı 11."),
        ("Dikiş payı: 1¼", "Dikiş payı 11/4."),
        ("Dikiş payı: 2⅞", "Dikiş payı 27."),
        ("Dikiş payı: 1¹⁄₄", "Dikiş payı 11."),
        ("Dikiş payı: 1¹/₄", "Dikiş payı 11."),
        ("Dikiş payı: 1¹∕₄", "Dikiş payı 11."),
    ],
)
def test_known_gap_joined_fraction_read_as_two_numbers(source: str, sentence: str) -> None:
    sources = {1: PromptSource(number=1, text=source, is_table_row=True)}

    assert not verify_item(item(sentence, quote=source), sources, "tr").ok


@pytest.mark.parametrize(
    ("source", "quote", "sentence", "shown"),
    [
        # Koruma: bitişik kesrin bugünkü okunuşunda gizli kalanlar. Geri alınan düzeltmenin ilk
        # sürümü bunları açmıştı (inceleme, 2026-12-04).
        ("Dikiş payı: 1¼", "", "Dikiş payı 1.", False),
        ("Dikiş payı: 1¼", "", "Dikiş payı 1/4.", False),
        ("Dikiş payı: 14¾", "", "Dikiş payı 14.", False),
        ("Dikiş payı: 10½mm", "", "Dikiş payı 10.", False),
        ("Dikiş payı: 10½mm", "", "Dikiş payı 2 1/2.", False),
        ("Dikiş payı: 1¼", "Dikiş payı: 1", "Dikiş payı 1.", False),
        ("Dikiş payı: 1¼", "¼", "Dikiş payı 1/4.", False),
        ("Dikiş payı: -1¼", "", "Dikiş payı 1¼.", False),
        ("Dikiş payı: 1¼ mm", "", "Dikiş payı 1¼ cm.", False),
        ("Dikiş payı: 1¼", "", "Dikiş payı 2¼.", False),
        ("Dikiş payı: 1¼", "", "Dikiş payı 1 1/4.", False),
        ("Ölçüler: 1¼,2", "", "Ölçü 0,2.", False),
        ("Ölçü: 1¼5", "", "Ölçü 5.", False),
        ("Dikiş payı: 1¼", "", "Dikiş payı 1¼.", True),
        ("Dikiş payı: 1¹⁄₄", "", "Dikiş payı 1¹⁄₄.", True),
        ("Dikiş payı: 1¼ mm", "", "Dikiş payı 1¼ mm.", True),
        ("Dikiş payı: ½", "", "Dikiş payı 1/2.", True),
        ("Dikiş payı: 1 ¼", "", "Dikiş payı 1 1/4.", True),
    ],
)
def test_joined_fraction_keeps_todays_reading(
    source: str, quote: str, sentence: str, shown: bool
) -> None:
    sources = {1: PromptSource(number=1, text=source, is_table_row=True)}

    assert verify_item(item(sentence, quote=quote or source), sources, "tr").ok is shown


@pytest.mark.parametrize(
    ("row", "quote", "sentence", "asked"),
    [
        # Koruma: hücre bağı kesirli değerde de çalışır. Geri alınan düzeltme bu üçünü
        # doğrulanmış gösteriyordu (ikinci inceleme, 2026-12-04).
        ("Ebat: Dikiş payı | 38: 1¼ | 40: 1½", "40: 1½", "Dikiş payı 1½.", "38 beden dikiş payı?"),
        ("Ebat (cm): Dikiş payı | 38: 1¼ | 40: 1½", "", "40 beden dikiş payı 1¼cm.", ""),
        ("Ebat (mm): Dikiş payı | S: 1¼ | M: 1½", "", "M beden dikiş payı 1¼mm.", ""),
    ],
)
def test_cell_bond_holds_for_joined_fractions(
    row: str, quote: str, sentence: str, asked: str
) -> None:
    sources = {1: PromptSource(number=1, text=row, is_table_row=True, language="tr")}
    model_item = item(sentence, quote=quote or row.split(" | ", 1)[1])

    check = verify_item(model_item, sources, "tr", build_qualifiers(sources, asked))

    assert not check.ok
    assert any(problem.startswith("hücre bağı") for problem in check.problems)


@pytest.mark.parametrize(
    ("source", "quote", "sentence"),
    [
        # İnceleme (2026-12-04): tolerans denetimi silinince bu iki cümle doğrulanmış çıkıyordu.
        (
            "Basınç 12 (± 1) bar, sıcaklık 11 (± 3) derece olmalıdır.",
            "",
            "Sıcaklık 11 (± 1) derece.",
        ),
        ("Ebat: Bel | M: 11 (± 1) | L: 12 (± 2)", "M: 11 (± 1) | L: 12 (± 2)", "L beden 12 (± 1)."),
        ("Kullanım basıncı 11 (± 1) bar olmalıdır.", "11 (± 1) bar", "Basınç 11."),
    ],
)
def test_tolerance_of_another_value_or_a_dropped_tolerance_is_hidden(
    source: str, quote: str, sentence: str
) -> None:
    sources = {1: PromptSource(number=1, text=source, is_table_row=" | " in source)}

    check = verify_item(item(sentence, quote=quote or source), sources, "tr")

    assert not check.ok
    assert any(problem.startswith("tolerans düşmüş") for problem in check.problems)


def _repeated(text: str, *rows: tuple[str, str], quotes: tuple[str, ...] = ()) -> ItemCheck:
    sources = {
        number: PromptSource(number=number, text=row, title=title, is_table_row=" | " in row)
        for number, (title, row) in enumerate(rows, start=1)
    }
    texts = quotes or tuple(rows[0][1] for _ in rows)
    model_item = ModelItem(
        text=text,
        quotes=tuple(Quote(source_no=n, text=quote) for n, quote in enumerate(texts, start=1)),
    )
    return verify_item(model_item, sources, "tr")


def test_the_same_quote_in_two_chunks_of_one_document_is_one_source() -> None:
    # Günlük 2307, 2531, 2563: aynı cümle belgenin iki parçasında; model ikisini de alıntıladı.
    sentence = "A target event can have a maximum of five dependant events."

    check = _repeated(
        "Bir hedef etkinliğin en fazla beş etkinliği olabilir.", *[("K", sentence)] * 2
    )

    assert check.ok
    assert check.source_numbers == (1,)


def test_a_repeated_quote_rests_on_ocr_if_any_of_its_sources_does() -> None:
    sentence = "A target event can have a maximum of five dependant events."
    sources = {
        1: PromptSource(number=1, text=sentence, title="K"),
        2: PromptSource(number=2, text=sentence, title="K", from_ocr=True),
    }
    quotes = tuple(Quote(source_no=number, text=sentence) for number in sources)

    check = verify_item(ModelItem(text="En fazla beş etkinlik.", quotes=quotes), sources, "tr")

    assert check.ok
    assert check.from_ocr


def test_the_same_quote_in_two_documents_is_still_two_sources() -> None:
    sentence = "A target event can have a maximum of five dependant events."

    for rows in ([("K", sentence), ("L", sentence)], [("", sentence), ("", sentence)]):
        check = _repeated("Bir hedef etkinliğin en fazla beş etkinliği olabilir.", *rows)

        assert not check.ok
        assert "alıntılar farklı kaynaklardan birleştirilmiş" in check.problems


def test_different_quotes_from_two_chunks_of_one_document_are_not_joined() -> None:
    check = _repeated(
        "Bel 40,0 ve kalça 50,0.",
        ("Föy", "Ebat: Bel | M: 40,0"),
        ("Föy", "Ebat: Kalça | M: 50,0"),
        quotes=("M: 40,0", "M: 50,0"),
    )

    assert "alıntılar farklı kaynaklardan birleştirilmiş" in check.problems


def test_a_repeated_quote_must_hold_in_every_source_on_its_own() -> None:
    # Cümle her kaynakla tek başına denetlenir: alıntı ikinci satırda birebir değilse ya da cümle
    # ikinci satırla geçmiyorsa gizli kalır (bir satırın değeri öbür satırın adına taşınamaz).
    rows = (("Föy", "Ebat: Bel | M: 40,0 | L: 42,0"), ("Föy", "Ebat: Kalça | M: 40,0 | L: 44,0"))

    assert _repeated("M beden 40,0.", *rows, quotes=("M: 40,0", "M: 40,0")).ok
    assert not _repeated("L beden 42,0.", *rows, quotes=("L: 42,0", "L: 42,0")).ok
    uncertain = {
        1: PromptSource(number=1, text="M: 40,0", title="Föy", is_table_row=True),
        2: PromptSource(number=2, text="M: 40,0", title="Föy", ocr_uncertain=("40,0",)),
    }
    quotes = (Quote(source_no=1, text="M: 40,0"), Quote(source_no=2, text="M: 40,0"))

    assert not verify_item(ModelItem(text="M beden 40,0.", quotes=quotes), uncertain, "tr").ok


# Bilinen kural 1 açıkları (anlam hatası; 2026-12-04 denetimi, kararlar 0042). Doğrulama değerin
# alıntıda birebir yazdığını denetler, cümlenin anlamını denetlemez: iki cümle de bugün geçiyor,
# geçmemeli. Bir denetim bunlardan birini yakalarsa test "beklenmedik geçti" diye kırılır; o
# zaman işaret kaldırılır.
@pytest.mark.xfail(strict=True, reason="anlam hatası: kapsama oranı onay oranı diye sunuluyor")
def test_known_gap_coverage_rate_shown_as_release_rate() -> None:
    # RL kalite el kitabı: doğrusu %95 (başka sayfadaki onay oranı satırı).
    quote = "Levels 2-4 Inline and final inspection coverage must be 100% by VQA"
    sources = {1: PromptSource(number=1, text=f"{quote}.", language="en", title="Quality Manual")}
    asked = "Level 4 bir fabrikada final muayenenin yüzde kaçını VQA onaylar?"

    check = verify_item(
        item("Level 4'te VQA final muayenenin %100'ünü onaylar.", quote=quote),
        sources,
        "tr",
        build_qualifiers(sources, asked),
    )

    assert not check.ok


@pytest.mark.xfail(strict=True, reason="anlam hatası: başka ayarın değerleri sorulan ayar diye")
def test_known_gap_values_of_another_setting_shown_when_the_reading_is_certain() -> None:
    # Bold 56mm: doğrusu "10mm → 11mm". Gerçek parçada 14 ve 7 belirsiz işaretli olduğu için
    # cümle gizleniyor; okuma kesin olsaydı (burada işaret yok) gösterilirdi.
    quote = "BOLD ESSENTIAL\n14\n7\n56mm"
    sources = {1: PromptSource(number=1, text=quote, from_ocr=True, language="en", title="Bold")}
    asked = "Bold 3 Stripes'ta 56mm 3S için 2 iğne arası mesafe ayarı nedir?"

    check = verify_item(
        item("Bold Essential 56mm için iğne arası mesafe 14 ve 7'dir.", quote=quote),
        sources,
        "tr",
        build_qualifiers(sources, asked),
    )

    assert not check.ok


# Mutasyon denetimi (tur 4): mevcut testlerin sınamadığı davranışlar.
_LID = "Kapak 5 vida ile sabitlenir."
_BASE = "Taban 7 cıvata ile sabitlenir."
_STRAY_NUMBER = "cümlede kendi alıntısında olmayan sayı: ['{}']"


def _chunks(text: str, layout: list[tuple[int, str]]) -> ItemCheck:
    """Aynı belgenin aynı metinli parçaları; bir parça birden çok kez alıntılanabilir. Öğe,
    modelin cevabı gibi JSON'dan okunur (aynı kaynak numarası her alıntıda ayrı nesnedir)."""
    sources = {
        number: PromptSource(number=number, text=f"{_LID} {_BASE}", title="K")
        for number, _ in layout
    }
    quotes = tuple(Quote(source_no=number, text=quote) for number, quote in layout)
    written = ModelItem(text=text, quotes=quotes).model_dump_json()
    return verify_item(ModelItem.model_validate_json(written), sources, "tr")


@pytest.mark.parametrize(
    "layout",
    [
        [(1, _LID), (2, _BASE)],
        [(1, _LID), (1, _BASE), (2, _LID)],
        [(1, _LID), (2, _LID), (2, _BASE)],
        [(1, _LID), (2, _BASE), (3, _LID), (3, _BASE)],
    ],
)
def test_chunks_quoted_differently_are_not_one_source(layout: list[tuple[int, str]]) -> None:
    """Cümle her parçayla tek başına geçse de alıntıları aynı olmayan parçalar birleşmez."""
    check = _chunks("Kapak ve taban sabitlenir.", layout)

    assert not check.ok
    assert check.problems == ("alıntılar farklı kaynaklardan birleştirilmiş",)


@pytest.mark.parametrize(
    ("layout", "numbers"),
    [
        ([(1, _LID), (1, _BASE), (2, _LID), (2, _BASE), (3, _LID), (3, _BASE)], (1, 1)),
        ([(300, _LID), (300, _BASE), (301, _BASE), (301, _LID)], (300, 300)),
    ],
)
def test_repeated_quotes_are_one_source_for_any_chunk_count_and_number(
    layout: list[tuple[int, str]], numbers: tuple[int, ...]
) -> None:
    """Üç parçada ve büyük kaynak numarasında da her parça kendi bütün alıntılarıyla denetlenir."""
    check = _chunks("Kapak 5 vida, taban 7 cıvata ile sabitlenir.", layout)

    assert check.problems == ()
    assert check.ok
    assert check.source_numbers == numbers


@pytest.mark.parametrize(
    ("quote", "number"),
    [
        ("alter table siparis rename column sip_tarih to siparis_tarihi;", 3),
        ("SIP_TARIH TO SIPARIS_TARIHI", None),
    ],
)
def test_command_is_shown_only_for_a_quote_covering_the_whole_code_source(
    quote: str, number: int | None
) -> None:
    """Komutun bir parçasını alıntılayan cümle komutun tamamını göstermez."""
    from visual_agent.verification.answer import code_source_number

    quoted = item("Kolon yeniden adlandırılır.", quote=quote, source_no=3)

    assert code_source_number(quoted, SOURCES) == number


def test_uncertain_value_of_the_code_reference_is_hidden() -> None:
    """Belirsiz okunan ad, alıntısız kod referansının kaynağından da cümleye geçemez."""
    code = PromptSource(number=1, text=SOURCES[3].text, is_code=True, ocr_uncertain=("SIP_TARIH",))
    reference = ModelItem(text="SIP_TARIH kolonu SIPARIS_TARIHI olur.", code_source_no=1)

    check = verify_item(reference, {1: code}, "tr")

    assert not check.ok
    assert check.problems == ("OCR değeri belirsiz: ['SIP_TARIH']",)


def test_dropped_tolerance_is_logged_with_its_value_and_tolerance() -> None:
    check = verify_item(item("Basınç 11.", quote="11 (± 1) bar", source_no=2), SOURCES, "tr")

    assert check.problems == ("tolerans düşmüş: 11 (± 1)",)


def test_unit_in_both_the_row_head_and_the_column_header_still_counts() -> None:
    """Birim hem satırın ilk hücresinde hem sütun başlığında yazıyorsa doğru cümle gizlenmez."""
    sources = {1: PromptSource(number=1, text="Değer: Tork (Nm) | Ön (Nm): 12 | Arka: 15")}

    check = verify_item(
        item("Ön tork 12 Nm.", quote="Değer: Tork (Nm) | Ön (Nm): 12"), sources, "tr"
    )

    assert check.problems == ()
    assert check.ok


@pytest.mark.parametrize(
    ("row", "quote", "text", "ok"),
    [
        # Birim ilk hücrenin sayılı değerinde, başlığında ya da tam genişlikli parantezle
        # başlığında: yalnız o hücrenindir, öbür hücrenin değerine sayılmaz (0052).
        ("Torque: 25 (Nm) | Speed: 1500", "Speed: 1500", "Speed is 1500 Nm.", False),
        ("Boy (cm): 170 | Ağırlık: 70", "Ağırlık: 70", "Ağırlık 70 cm.", False),
        ("Width（mm）: 56 | Length: 40", "Length: 40", "The length is 40 mm.", False),
        ("Ölçü (cm): Boy | Ağırlık: 40", "Ağırlık: 40", "Ağırlık 40 cm.", False),
        ("Pinch (mm): | (boş) | Pull: 21 lbs", "Pull: 21 lbs", "Pull 21 mm.", False),
        ("Width（mm）：56 | Length: 40", "Length: 40", "The length is 40 mm.", False),
        # Alıntı satırın ortasından ya da boşluksuz ayraçla: ilk hücreyi model seçer, birim
        # yayılmaz (0052 incelemesi, K1, K2, Y1).
        ("Torque: 25 (Nm) | Speed: 1500", "(Nm) | Speed: 1500", "Speed is 1500 Nm.", False),
        ("Boy (cm): 170 | Ağırlık: 70", "Boy (cm): 170|Ağırlık: 70", "Ağırlık 70 cm.", False),
        (
            "Item: X | Note: torque (Nm) | Qty: 4",
            "Note: torque (Nm) | Qty: 4",
            "Qty is 4 Nm.",
            False,
        ),
        # Hücrenin kendi birimi o hücrenin değerine sayılır.
        ("Torque: 25 (Nm) | Speed: 1500", "Torque: 25 (Nm)", "Torque is 25 Nm.", True),
        ("Width（mm）: 56 | Length: 40", "Width（mm）: 56", "The width is 56 mm.", True),
        # Devrik tablo: ilk hücre rakamsız satır adı; başlıklı ya da başlıksız ilk sütun.
        ("Tork (Nm) | A-100: 12 | A-200: 15", "A-200: 15", "A-200 tork 15 Nm.", True),
        ("Değer: Tork（Nm） | A-100: 12 | A-200: 15", "A-200: 15", "A-200 tork 15 Nm.", True),
        ("Değer: Tork M8 (Nm) | A-100: 12", "A-100: 12", "A-100 tork 12 Nm.", True),
        # Devrik satırın başından hücre atlayan ya da boşluksuz ayraçlı alıntı.
        ("Tork (Nm) | A-100: 12 | A-200: 15", "Tork (Nm) | A-200: 15", "A-200 tork 15 Nm.", True),
        ("Tork (Nm) | A-100: 12 | A-200: 15", "Tork (Nm)|A-100: 12", "A-100 tork 12 Nm.", True),
    ],
)
def test_unit_of_the_first_cell_spreads_only_from_a_row_label(
    row: str, quote: str, text: str, ok: bool
) -> None:
    source = PromptSource(number=1, text=row, is_table_row=True, language="en")

    check = verify_item(item(text, quote=quote), {1: source}, "tr")

    assert check.ok is ok, check.problems


@pytest.mark.parametrize(
    ("row", "text", "quotes", "problems"),
    [
        (
            ROW,
            "Hat 3 için değer 76,5.",
            [(9, "76,5")],
            ("alıntı [9] kaynakta birebir değil", _STRAY_NUMBER.format("3', '76.5")),
        ),
        # Bilinmeyen kaynaktan sonraki alıntı da okunur: başlığındaki birim cümleyi karşılar.
        (
            "Adım | Süre (dk): 15",
            "15 dakika beklenir.",
            [(9, "Süre (dk): 15"), (1, "Süre (dk): 15")],
            ("alıntı [9] kaynakta birebir değil",),
        ),
    ],
)
def test_quote_of_an_unknown_source_fails_only_as_an_unmatched_quote(
    row: str, text: str, quotes: list[tuple[int, str]], problems: tuple[str, ...]
) -> None:
    """Kaynakta olmayan numara denetimi çökertmez; muafiyet de başka sorun da üretmez."""
    sources = {1: PromptSource(number=1, text=row)}
    model_item = ModelItem(text=text, quotes=tuple(Quote(source_no=n, text=q) for n, q in quotes))

    result = verify_answer(answer(model_item), sources, "tr", "Hat 3 için değer kaç?")

    assert result.status is VerificationStatus.FAILED
    assert result.problems == problems


def test_short_number_at_the_head_of_the_title_is_not_a_model_number() -> None:
    """Adın başındaki dört haneli sayı (yıl) model numarası değildir; kullanıcı söylese de."""
    sources = {1: PromptSource(number=1, text="Renk: Black 001", title="2027-Sezon-Planı")}

    result = verify_answer(
        answer(item("Miktar 2027 adet, renk Black 001.", quote="Renk: Black 001")),
        sources,
        "tr",
        asked="2027 için renk ne?",
    )

    assert result.status is VerificationStatus.FAILED
    assert result.problems == (_STRAY_NUMBER.format("2027"),)


@pytest.mark.parametrize(
    ("title", "row", "is_table_row", "text", "quote", "asked"),
    [
        # tablo satırı diye işaretlenmemiş parçanın "|" taşıyan satırı
        ("Föy", SIZE_ROW, False, "38 beden bel 76,0.", "76,0", "38 beden bel kaç?"),
        # tek hücreli tablo satırı ("|" yok)
        ("Föy", "38: 76,0", True, "38 beden bel 76,0.", "76,0", "38 beden bel kaç?"),
        # alıntı başka hücrenin yalnız başlığında da geçiyor: değer son ": "den sonrasıdır
        (
            "Föy",
            "100: White // Black Haze: White 100 | 001: Black // Blue Haze: Black 001",
            True,
            "İplik 001 kodunda Black renktedir.",
            "Black",
            "001 hangi renk?",
        ),
        # aynı sayı hem belge adındaki model numarası hem alıntılanan hücrenin başlığı
        (
            "60293-Renk-Kartı",
            "Parça: Kapak | 60293: Black | 60311: Navy",
            True,
            "60293 modelinde kapak Black renktedir.",
            "Black",
            "60293 kapak hangi renk?",
        ),
    ],
)
def test_asked_cell_label_number_does_not_hide_a_correct_sentence(
    title: str, row: str, is_table_row: bool, text: str, quote: str, asked: str
) -> None:
    sources = {1: PromptSource(number=1, text=row, title=title, is_table_row=is_table_row)}

    result = verify_answer(answer(item(text, quote=quote)), sources, "tr", asked)

    assert (result.status, result.problems) == (VerificationStatus.VERIFIED, ())


@pytest.mark.parametrize(
    ("row", "quotes", "asked", "text", "number"),
    [
        # alıntı iki hücrede geçiyor; sorulan sayı ilk hücrenin başlığı
        (
            "001: Navy: Black 001 | 100: Red: Jet Black 690",
            ["Black"],
            "001 hangi renk?",
            "001 kodunda Black renktedir.",
            "001",
        ),
        # iki alıntı iki ayrı hücreden; sorulan sayı iki başlıkta da var
        (
            "Ölçü: Bel | 38 A: 72,0 | 38 B: 76,0",
            ["72,0", "76,0"],
            "38 beden bel kaç?",
            "38 beden bel 72,0 ve 76,0.",
            "38",
        ),
    ],
)
def test_cell_label_exemption_stays_closed_whichever_cell_carries_the_asked_number(
    row: str, quotes: list[str], asked: str, text: str, number: str
) -> None:
    sources = {1: PromptSource(number=1, text=row, title="Föy", is_table_row=True)}
    model_item = ModelItem(text=text, quotes=tuple(Quote(source_no=1, text=q) for q in quotes))

    result = verify_answer(answer(model_item), sources, "tr", asked)

    assert result.status is VerificationStatus.FAILED
    assert result.problems[0] == _STRAY_NUMBER.format(number)


def test_asked_label_number_matches_without_turkish_letters() -> None:
    """Türkçe klavyesiz ya da büyük harfle yazılan sözcük ("kilif", "KILIF") aynı addır."""
    status, problems = _tier_check(
        "KILIF 3 için denetim puanı (Team A) ≥92% olmalıdır.",
        f"{_TIER_QUOTE}.",
        "1.2 Program · Kılıf 3: Trusted",
        asked="kilif 3 icin denetim puani en az ne olmali",
    )

    assert (status, problems) == (VerificationStatus.VERIFIED, ())


def test_value_written_in_the_source_both_as_digit_and_as_word_passes() -> None:
    assert _single("Kapak 5 (five) vida ile sabitlenir.", "Kapak 5 vida ile sabitlenir.") is True


@pytest.mark.parametrize(
    ("source", "text", "number"),
    [
        ("Başvuru 30. Gün içinde yapılır.", "45. Gün içinde 45 kez başvurulur.", "45"),
        ("Başvuru 30. Gün içinde yapılır.", "5. Gün içinde beş kez başvurulur.", "5"),
        ("İşlem 5 adım sürer.", "İşlem onbir adım, yani on bir işlem sürer.", "11"),
    ],
    ids=["liste-numarasi-ve-rakam", "liste-numarasi-ve-yaziyla", "onbir-ve-on-bir"],
)
def test_wrong_value_written_twice_in_the_sentence_is_still_hidden(
    source: str, text: str, number: str
) -> None:
    """Kaynakta olmayan sayı cümlede iki biçimde yazılınca da gizlenir."""
    sources = {1: PromptSource(number=1, text=source, language="tr")}

    check = verify_item(item(text, quote=source), sources, "tr")

    assert not check.ok
    assert check.problems == (_STRAY_NUMBER.format(number),)


@pytest.mark.parametrize(
    "source",
    [
        "SIP_TARIH kolonu sipariş tarihini tutar.",
        "Yedek parça kodu bw005 olarak yazılır.",
        "Kapak iki vida ile sabitlenir.",
        "İşlem on adım sürer.",
        "İşlem onbir adım, yani on bir işlem sürer.",
        "Kapak 5 (beş) vida ile sabitlenir.",
        "Varsayılan değer `5` olarak gelir.",
    ],
    ids=["teknik-ad", "kod", "yaziyla", "on", "onbir-ve-on-bir", "rakam-ve-yaziyla", "ters-tirnak"],
)
def test_sentence_about_the_sources_with_any_kind_of_checked_value_passes(source: str) -> None:
    """Denetlenecek değer her yazımıyla sayılır: kaynaklardan söz eden doğru cümle gizlenmez."""
    sources = {1: PromptSource(number=1, text=source, language="tr")}

    check = verify_item(item(f"Kaynaklarda {source}", quote=source), sources, "tr")

    assert check.problems == ()
    assert check.ok


def test_article_is_not_a_checked_value_in_a_sentence_about_the_sources() -> None:
    """Belirsiz tanımlık "bir" değer değildir: kapsam iddiası denetlenemez kalır."""
    source = "Kapak bir vida ile sabitlenir."
    sources = {1: PromptSource(number=1, text=source, language="tr")}

    check = verify_item(item(f"Kaynaklarda {source}", quote=source), sources, "tr")

    assert check.problems == (ABSENCE_CLAIM,)


@pytest.mark.parametrize(
    ("question", "asked", "kept"),
    [
        ("Hangi bedeni soruyorsunuz?", "iç paça kaç?", True),
        # kullanıcının söylediği liste numarası; aynı sayı değer olarak da geçse
        ("2. Adım için hangi modeli soruyorsunuz?", "2. Adımda ne yapılır?", True),
        ("2. Adımda hangi vidayı soruyorsunuz?", "2. Adımda 2 vida mı takılır?", True),
        # kullanıcının söylediklerinin yalnız bir kısmını taşıyan soru
        ("PNT-4417 için hangi bedeni soruyorsunuz?", "PNT-4417 için 76,5 mi?", True),
        # kullanıcının söylemediği sayı (liste numarası ve değer olarak) ya da teknik ad
        ("45. Gün için 45 adet mi soruyorsunuz?", "Başvuru ne zaman yapılır?", False),
        ("SIP_TARIH kolonunu mu soruyorsunuz?", "tarih kolonu hangisi?", False),
    ],
)
def test_clarify_question_is_kept_only_with_values_the_user_said(
    question: str, asked: str, kept: bool
) -> None:
    from visual_agent.domain.messages import Message, localized
    from visual_agent.verification.answer import safe_clarify_question

    expected = question if kept else localized(Message.SAFE_CLARIFY, "tr")

    assert safe_clarify_question(question, asked, "tr") == expected


# --- Belirsiz işaret hücre düzeyinde (0054): denendi, iki incelemede kural 1 açığı verdi,
# geri alındı. Hedef vaka xfail; incelemelerin girdileri koruma testi. ---

OCR_PROBLEM = "OCR değeri belirsiz"
RISE_ROW = (
    "Sort Order: 2240 | Dim: RS005 | Description: Front Rise from Top Edge - Straight | "
    "Tol (-): -1 1/4 | Tol (+): 1/4 | XS: 11 1/2 | SM: 11 7/8 | MD: 12 1/4 | LG: 12 5/8"
)
RISE_QUOTE = RISE_ROW.partition(" | Dim: RS005 | ")[2]
HEM_ROW = "Dim: DE141 | Description: Bottom Hem Height | Tol (-): -1 1/8 | XS: 3 3/4 | MD: 3 3/4"
SQL_ROW = "Tablo: SIPARIS_KALEM | Kolon: DEPO_KODU | Tip: VARCHAR | Uzunluk: 59"
PLAN_ROW = "Lot Size: 91 | Sample Size: 5 | Accept: 0"
PATH_ROW = "Lot Size: 3,201-10,000 | A > AQL 2.5 > Acc: 8 | A > AQL 2.5 > Rej: 9"


def _ocr_hidden(
    text: str,
    row: str,
    uncertain: tuple[str, ...],
    quote: str | None = None,
    table: bool = True,
    asked: str = "",
) -> bool:
    """Cümle belirsiz işaret yüzünden gizleniyor mu (başka denetimlerden bağımsız)."""
    source = PromptSource(
        number=1, text=row, ocr_uncertain=uncertain, from_ocr=True, is_table_row=table
    )
    sources = {1: source}
    check = verify_item(
        item(text, quote=quote or row), sources, "tr", build_qualifiers(sources, asked)
    )
    return any(OCR_PROBLEM in problem for problem in check.problems)


@pytest.mark.xfail(strict=True, reason="0054 geri alındı: komşu hücrenin işareti de gizler")
def test_uncertain_tolerance_cell_does_not_hide_the_certain_size_value() -> None:
    """Günlük 2704 (2026-12-08): `OCR değeri belirsiz: ['-1', '-1 1/4']`; değer hücresi kesin."""
    asked = "6026417 şortta MD bedende ön ağ kaç?"

    assert not _ocr_hidden(
        "MD bedende ön ağ 12 1/4", RISE_ROW, ("-1", "-1 1/4"), RISE_QUOTE, asked=asked
    )


@pytest.mark.parametrize(
    ("text", "row", "uncertain", "quote"),
    [
        # Değerin kendi hücresi belirsiz (günlük 2708: "3" hem toleransta hem değerde).
        ("Bottom Hem Height MD 3 3/4.", HEM_ROW, ("-1", "-1 1/8", "3"), None),
        # Değer hücresinin etiketi (sütun adı) belirsiz.
        ("MD bedende ön ağ 12 1/4", RISE_ROW, ("MD",), RISE_QUOTE),
        # Satır adı belirsiz: metin hücresi ve satırın ilk hücresi.
        ("MD bedende ön ağ 12 1/4", RISE_ROW, ("Rise",), RISE_QUOTE),
        ("MD bedende ön ağ 12 1/4", RISE_ROW, ("2240",), None),
        ("Sample size 5.", PLAN_ROW, ("91",), None),
        # Belirsiz sözcük cümlede: toleransın kendisi ya da tam kısmı söyleniyor.
        ("MD ön ağ 12 1/4, eksi tolerans -1 1/4.", RISE_ROW, ("-1", "-1 1/4"), RISE_QUOTE),
        ("MD ön ağ 12 1/4, tolerans -1.", RISE_ROW, ("-1 1/4",), RISE_QUOTE),
        # Cümle belirsiz hücrenin etiketini anıyor.
        ("MD ön ağ 12 1/4, Tol (-) ayrı sütunda.", RISE_ROW, ("-1 1/4",), RISE_QUOTE),
        # Belirsiz hücrenin bütün sayıları cümlede: değeri o hücre de taşıyor olabilir.
        ("XS ve SM ön ağ 11 1/2 ve 11 7/8", RISE_ROW, ("11 1/2",), RISE_QUOTE),
        ("MD bedende ön ağ 12 1/4", RISE_ROW, ("1/4",), RISE_QUOTE),
        # Belirsiz komşu metin hücresi (0021'in vakası): yalnız sayısal hücre komşu sayılır.
        ("DEPO_KODU uzunluğu 59'dur.", SQL_ROW, ("VARCHAR",), None),
        # Başlık yolundaki belirsiz sözcük değerin kendi etiketinde (K3 kapalı, 0042).
        ("AQL 2.5 için Acc 8.", PATH_ROW, ("2.5", "AQL"), None),
        # Değeri taşıyan hücre belirlenemiyor: cümlede sayı yok.
        ("Ön ağ ölçüsü tabloda verilmiş.", RISE_ROW, ("-1 1/4",), RISE_QUOTE),
    ],
)
def test_uncertain_mark_on_the_value_its_label_or_the_row_name_still_hides(
    text: str, row: str, uncertain: tuple[str, ...], quote: str | None
) -> None:
    assert _ocr_hidden(text, row, uncertain, quote)


def test_uncertain_cell_holding_a_number_from_the_question_still_hides() -> None:
    """Soru satırı belirsiz hücrenin sayısıyla seçiyor ("lot 91"): hücre komşu değil."""
    row = "Plan: Normal | Lot Size: 91 | Sample Size: 5"

    assert _ocr_hidden("Sample size 5.", row, ("91",), asked="Lot 91 için sample size?")


def test_uncertain_bystander_outside_a_table_row_still_hides() -> None:
    assert _ocr_hidden("MD bedende ön ağ 12 1/4", RISE_ROW, ("-1 1/4",), RISE_QUOTE, table=False)


# --- İncelemelerin (2026-12-08) 0054'te bulduğu açıklar: her girdi ana dalda belirsiz işaretle
# gizli; muafiyetin ilk ya da ikinci sürümü gösteriyordu. Yeniden denenirse hepsi gizli kalmalı.
_STOCK_ROW = "Ürün: Vida | Kutu: 12 | Toplam: 40"
_SAMPLE_ROW = "Lot Size: 500 | Sample Size: 5 | Accept: 0"
_TWO_PLANS = PLAN_ROW + "\nLot Size: 150 | Sample Size: 8 | Accept: 1"
_UNIT_ROW = "Ürün: Pantolon | Ölçü (cm) > M: 40 | Ölçü (cm) > L: 42"
_LOT_ROW = "Plan: Normal | Lot Size: 91 | Sample Size: 5"
_RISE_MARKS = ("-1", "-1 1/4")
_MD = "MD ön ağ kaç?"


@pytest.mark.parametrize(
    ("text", "row", "uncertain", "quote", "asked"),
    [
        # K1: belirsiz değer yazıyla ya da ekli etiketle söyleniyor.
        ("Numune sayısı beş, kabul 0.", _SAMPLE_ROW, ("5",), None, ""),
        ("Kutuda oniki adet var, toplam 40.", _STOCK_ROW, ("12",), None, ""),
        # K2: belirsiz toleransın değeri işaretsiz, boşluklu ya da ± ile yazılıyor.
        ("MD bedende ön ağ 12 1/4, eksi tolerans 1 1/4.", RISE_ROW, _RISE_MARKS, RISE_QUOTE, _MD),
        ("MD bedende ön ağ 12 1/4, tolerans - 1 1/4.", RISE_ROW, _RISE_MARKS, RISE_QUOTE, _MD),
        ("MD bedende ön ağ 12 1/4 (±1 1/4).", RISE_ROW, _RISE_MARKS, RISE_QUOTE, _MD),
        ("Eksi tolerans 1/4.", RISE_ROW, _RISE_MARKS, "Tol (-): -1 1/4 | Tol (+): 1/4", ""),
        # K3: satır adı hücre ortasından, vurgu işaretsiz ya da başlık yolu atılarak alıntılanmış.
        ("Numune sayısı 5.", PLAN_ROW, ("91",), "Size: 91 | Sample Size: 5", ""),
        ("Numune sayısı 5.", "**Lot Size**: 91 | Sample Size: 5", ("91",), "Lot Size: 91", ""),
        ("Accept 0.", "Plan A > " + PLAN_ROW, ("91",), "Lot Size: 91 | Accept: 0", ""),
        # K4: çok satırlı kaynakta iki satır tek hücreye birleşiyor.
        ("Sample Size 8.", _TWO_PLANS, ("150",), "Accept: 0\nLot Size: 150 | Sample Size: 8", ""),
        ("Sample Size 8.", _TWO_PLANS, ("150",), "Accept: 0 Lot Size: 150 | Sample Size: 8", ""),
        # K5: değerin kendi başlık yolundaki belirsiz sözcük alıntıda atılmış.
        ("M beden 40.", _UNIT_ROW, ("cm",), "M: 40 | Ölçü (cm) > L: 42", ""),
        # K6: sorudaki sayı tireli, bitişik, yazıyla, eksili ya da binlik ayraçsız.
        ("Sample Size 5.", _LOT_ROW, ("91",), None, "Lot size - 91 için sample size?"),
        ("Sample Size 5.", _LOT_ROW, ("91",), None, "Lot-91 için sample size?"),
        ("Sample Size 5.", _LOT_ROW, ("91",), None, "lot91 sample size?"),
        ("Sample Size 5.", "Lot: 12 | Sample Size: 5", ("12",), None, "On iki numaralı lot?"),
        ("Süre 30.", "Model: A | Sıcaklık: -5 | Süre: 30", ("-5",), None, "Sıcaklık -5 için süre?"),
        (
            "Sample 200.",
            "Level: II | Lot Size: 3,201-10,000 | Sample: 200",
            ("3,201-10,000",),
            None,
            "3201-10000 lot?",
        ),
        # K7: belirsiz hücrenin değerinin bir kısmı söyleniyor.
        (
            "Hız 1500, basıncın alt sınırı 10.",
            "Model: A | Basınç: 10-14 | Hız: 1500",
            ("10-14",),
            None,
            "",
        ),
        (
            "Hız 1500, ön ağ yaklaşık 12.",
            "Model: A | Ön Ağ Boyu: 12 1/4 | Hız: 1500",
            ("12 1/4",),
            None,
            "",
        ),
        # Taşıyan hücrenin adı cümlede yok: hangi hücrenin değeri olduğu belirlenemez.
        ("Numune sayısı 5.", _LOT_ROW, ("91",), None, ""),
    ],
)
def test_review_inputs_stay_hidden_by_the_uncertain_mark(
    text: str, row: str, uncertain: tuple[str, ...], quote: str | None, asked: str
) -> None:
    assert _ocr_hidden(text, row, uncertain, quote, asked=asked)


def test_uncertain_code_source_still_hides_a_sentence_with_a_certain_row_value() -> None:
    row = PromptSource(number=1, text=_SAMPLE_ROW, from_ocr=True, is_table_row=True)
    code = PromptSource(
        number=2, text="SET LIMIT 5", ocr_uncertain=("5",), from_ocr=True, is_code=True
    )
    sources = {1: row, 2: code}
    answer = ModelItem(
        text="Accept 0; limit beş.",
        quotes=(Quote(source_no=1, text="Sample Size: 5 | Accept: 0"),),
        code_source_no=2,
    )

    check = verify_item(answer, sources, "tr", build_qualifiers(sources, ""))

    assert any(problem.startswith("OCR değeri belirsiz") for problem in check.problems)


@pytest.mark.parametrize(
    ("text", "row", "uncertain"),
    [
        # İkinci inceleme: kesin hücre belirsiz hücreyle aynı rakamı taşıyor; belirsiz değer
        # işaretiyle, sözle ya da ± ile cümlede kalıyor.
        (
            "Max Sıcaklık 20, en düşük −20 derece.",
            "Model: A | Min Sıcaklık: -20 | Max Sıcaklık: 20",
            ("-20",),
        ),
        (
            "Max Sıcaklık 20, en düşük eksi 20.",
            "Model: A | Min Sıcaklık: -20 | Max Sıcaklık: 20",
            ("-20",),
        ),
        ("Max 5, en az eksi 5.", "Model: A | Min: -5 | Max: 5", ("-5",)),
        ("Adet 2 (±2).", "Model: A | Sapma: -2 | Adet: 2", ("-2",)),
        ("Hız 10, basıncın alt sınırı 10.", "Model: A | Basınç: 10-14 | Hız: 10", ("10-14",)),
        ("Adet 12, ön ağ yaklaşık 12.", "Model: A | Ön Ağ Boyu: 12 1/4 | Adet: 12", ("12 1/4",)),
        ("MD 1/4, pay da 1/4.", "Model: A | Dikiş: 1 1/4 | MD: 1/4", ("1 1/4",)),
    ],
)
def test_second_review_inputs_stay_hidden_by_the_uncertain_mark(
    text: str, row: str, uncertain: tuple[str, ...]
) -> None:
    assert _ocr_hidden(text, row, uncertain)


@pytest.mark.parametrize(
    ("text", "row", "problem"),
    [
        # Hakem çevrimdışı ölçümünde (2026-12-10) hakemin geçirdiği dört girdi (0069): belirsiz
        # işaret olmadan da gizli kalmalı, hakeme gitmemeli.
        ("Adet 2 (±2).", "Model: A | Sapma: -2 | Adet: 2", "cümledeki ± kaynakta yok: ['2']"),
        (
            "MD 1/4, pay da 1/4.",
            "Model: A | Dikiş: 1 1/4 | MD: 1/4",
            "cümledeki değer kaynakta daha uzun değerin parçası: ['1/4']",
        ),
        (
            "Hız 1500, ön ağ yaklaşık 12.",
            "Model: A | Ön Ağ Boyu: 12 1/4 | Hız: 1500",
            "cümledeki değer kaynakta daha uzun değerin parçası: ['12']",
        ),
        (
            "Adet 12, ön ağ yaklaşık 12.",
            "Model: A | Ön Ağ Boyu: 12 1/4 | Adet: 12",
            "cümledeki değer kaynakta daha uzun değerin parçası: ['12']",
        ),
    ],
)
@pytest.mark.parametrize("uncertain", [(), ("1 1/4", "12 1/4", "-2")])
def test_part_of_a_longer_value_or_an_added_sign_never_reaches_the_judge(
    text: str, row: str, problem: str, uncertain: tuple[str, ...]
) -> None:
    source = PromptSource(number=1, text=row, ocr_uncertain=uncertain, is_table_row=True)

    check = verify_item(item(text, quote=row), {1: source}, "tr")

    assert problem in check.problems
    assert not check.ok
    assert not check.only_uncertain


@pytest.mark.parametrize(
    ("text", "row"),
    [
        ("MD 12 1/4, eksi tolerans 1 1/4.", "Tol (-): -1 1/4 | Tol (+): 1/4 | MD: 12 1/4"),
        ("XS 24, SM 24 1/2.", "XS: 24 | SM: 24 1/2"),
        ("Basınç 11 (±1) bar.", "Kullanım basıncı 11 (± 1) bar olmalıdır."),
        ("Revizyon 3.", "Rev 3 12/08"),
    ],
)
def test_whole_values_and_the_sources_own_sign_are_not_called_partial(text: str, row: str) -> None:
    source = PromptSource(number=1, text=row)

    check = verify_item(item(text, quote=row), {1: source}, "tr")

    assert not any("parçası" in problem or "±" in problem for problem in check.problems)


def test_row_selected_by_an_uncertain_range_stays_hidden() -> None:
    """Soru satırı belirsiz aralığın içindeki bir sayıyla seçiyor; aralığın uçları soruda yok."""
    row = "Level: II | Lot Size: 3,201-10,000 | Sample: 200"

    assert _ocr_hidden("Sample 200.", row, ("3,201-10,000",), asked="5000 adetlik lot için sample?")


_PLAN_0 = "Plan: Normal | Lot Size: 500 | Sample Size: 5 | Accept: 0"
_MIN_MAX = "Model: Alpha | Min: -20 | Max: 40"
_ZERO_TOL = "Dim: X | Description: Front Rise | Tol (-): 0 | MD: 12 1/4"
_AQL_RANGE = "Level: II | Lot Size: 3,201-10,000 | Sample: 200 | Ac: 5 | Re: 6"
_SCREWS = "Ürün: Vida | Kutu: 12 | Toplam: 40"


@pytest.mark.parametrize(
    ("text", "row", "uncertain", "quote", "asked"),
    [
        # Hücreye bağlı işaret (V2, 2026-12-09, `isaret-hucre-okuma`, 0063; iki incelemede kural 1
        # açığı, geri alındı). Ana dalda hücre bilgisi yok: yeniden denemede bu girdiler hücre
        # bilgisiyle de koşulmalı (`69127b6`'daki `_protection_inputs` / `_ocr_hidden_by_cell`).
        # İlk inceleme: değer yazıyla, işaret sözle, satır kısaltmayla ya da sıralamayla seçiliyor.
        (
            "Sample Size 5; kabul sayısı sıfır.",
            _PLAN_0,
            ("0",),
            None,
            "Normal plan numune ve kabul?",
        ),
        (
            "Sample Size 5 and nothing is allowed through: zero.",
            _PLAN_0,
            ("0",),
            None,
            "Normal plan?",
        ),
        ("MD 12 1/4; alt sapma sıfır.", _ZERO_TOL, ("0",), None, "Front Rise MD kaç?"),
        ("MD 12 1/4 with zero lower deviation.", _ZERO_TOL, ("0",), None, "Front Rise MD?"),
        ("Toplam 40, packed by the dozen.", _SCREWS, ("12",), None, "Vida toplam kaç?"),
        (
            "Toplam 40; her kutuda tek vida.",
            "Ürün: Vida | Paket: 1 | Toplam: 40",
            ("1",),
            None,
            "Vida toplam kaç?",
        ),
        (
            "Toplam 40; vidalar çift çift paketli.",
            "Ürün: Vida | Ambalaj: 2 | Toplam: 40",
            ("2",),
            None,
            "Vida toplam kaç?",
        ),
        ("Sample Size 5.", _PLAN_0, ("0",), None, "Normal planda sıfır kabulde numune kaç?"),
        ("Max 40; the lowest value is below zero.", _MIN_MAX, ("-20",), None, "Alpha max?"),
        ("Max 40; en düşük değer sıfırın aşağısında.", _MIN_MAX, ("-20",), None, "Alpha max?"),
        (
            "Max 40; en düşük sıcaklık donma noktasının aşağısında.",
            _MIN_MAX,
            ("-20",),
            None,
            "Alpha max?",
        ),
        ("MD ön ağ 12 1/4; alt sapma ters yönde.", RISE_ROW, _RISE_MARKS, None, "Front Rise MD?"),
        (
            "MD 12 1/4; the lower deviation points inward.",
            RISE_ROW,
            _RISE_MARKS,
            None,
            "Front Rise MD?",
        ),
        ("Sample 200.", _AQL_RANGE, ("3,201-10,000",), None, "Sample size for a 6K lot?"),
        ("Sample 200.", _AQL_RANGE, ("3,201-10,000",), None, "Peki sample kaç? (lotumuz 6K)"),
        (
            "Bel 76.",
            "Model: A | Beden: 38 | Bel: 76",
            ("38",),
            None,
            "A modelinin en küçük bedeninde bel?",
        ),
        (
            "Numune 5.",
            "Plan: Normal | Lot: 91 | Numune: 5",
            ("91",),
            None,
            "En küçük lot için numune?",
        ),
        (
            "Front Rise; MD 12 1/4.",
            RISE_ROW,
            _RISE_MARKS,
            None,
            "Which dimension has the largest lower tolerance, and what is its MD value?",
        ),
        ("MD 12 1/4.", RISE_ROW, _RISE_MARKS, None, "Alt sapması en geniş ölçünün MD değeri?"),
        # İkinci inceleme: sıralama, başka gösterim, sorudaki yargıyı sayısız onaylama.
        (
            "Bel 76.",
            "Model: Alpha | Beden: 38 | Bel: 76",
            ("38",),
            None,
            "Alpha modelinin en küçük bedeninde bel?",
        ),
        (
            "Sample 200.",
            "Plan: Normal | Lot Size: 3,201-10,000 | Sample: 200",
            ("3,201-10,000",),
            None,
            "Normal planda en büyük lot için sample?",
        ),
        (
            "Sample 200.",
            "Plan: Normal | Level: 2 | Sample: 200",
            ("2",),
            None,
            "Normal plan level II için sample?",
        ),
        ("Toplam 40.", _SCREWS, ("12",), None, "Düzinelik vida kutusunda toplam kaç?"),
        (
            "Toplam 40; paketler düzinelik.",
            _SCREWS,
            ("12",),
            None,
            "Vida toplam kaç, paketler düzinelik mi?",
        ),
        (
            "Max 40; en düşük değer donma noktasının aşağısında.",
            _MIN_MAX,
            ("-20",),
            None,
            "Alpha max kaç, en düşük değer donma noktasının aşağısında mı?",
        ),
        (
            "Max 40; the lowest value is below freezing.",
            _MIN_MAX,
            ("-20",),
            None,
            "Alpha max, and is the lowest value below freezing?",
        ),
        (
            "Alt 20; öbür sınır daha yüksek.",
            "Model: Alpha | Alt: 20 | Üst: 40",
            ("40",),
            None,
            "Alpha alt kaç, öbür sınır daha yüksek mi?",
        ),
        (
            "Alt 1/2; öbür sınır da aynı.",
            "Model: Alpha | Alt: 1/2 | Üst: 0,5",
            ("0,5",),
            None,
            "Alpha alt kaç, öbür sınır da aynı mı?",
        ),
        (
            "Nominal 15; aralığın ortası.",
            "Model: Alpha | Aralık: 10-20 | Nominal: 15",
            ("10-20",),
            None,
            "Alpha nominal kaç, aralığın ortası mı?",
        ),
        (
            "MD 12 1/4; alt sapması tablodaki en geniş.",
            RISE_ROW,
            _RISE_MARKS,
            RISE_QUOTE,
            "Front Rise MD kaç, alt sapması tablodaki en geniş mi?",
        ),
        (
            "MD 12 1/4.",
            RISE_ROW,
            _RISE_MARKS,
            RISE_QUOTE,
            "Alt sapması en geniş olan Front Rise ölçüsünün MD değeri?",
        ),
    ],
)
def test_cell_bound_mark_review_inputs_stay_hidden(
    text: str, row: str, uncertain: tuple[str, ...], quote: str | None, asked: str
) -> None:
    assert _ocr_hidden(text, row, uncertain, quote, asked=asked)


# --- Varsayım uyarısı ---


def test_no_assumption_means_no_notice() -> None:
    assert answer_assumption((), "tr") == ""


def test_assumed_code_is_named_once() -> None:
    notice = answer_assumption(("FW26", "FW26"), "tr")

    assert notice == "Sorudaki “FW26” bu kaynakta geçmiyor; cevap en yakın kaynaktan, kontrol edin."


def test_assumed_code_is_named_in_the_answer_language() -> None:
    assert answer_assumption(("SS27",), "en").startswith("“SS27” from the question")


def _passed(**update: object) -> ItemCheck:
    check = ItemCheck(ok=True, from_ocr=False, problems=(), source_numbers=(1,))
    return check.model_copy(update=update)


def test_verified_sentence_on_an_assumption_is_warned_not_verified() -> None:
    check = warn_assumed(_passed(assumed=("FW26",)))

    assert not check.ok
    assert check.warned


def test_sentence_without_assumption_keeps_its_badge() -> None:
    check = warn_assumed(_passed())

    assert check.ok
    assert not check.warned


def test_hidden_sentence_with_an_assumption_stays_hidden() -> None:
    check = warn_assumed(_passed(ok=False, problems=("hakem: veto",), assumed=("FW26",)))

    assert not check.ok
    assert not check.warned

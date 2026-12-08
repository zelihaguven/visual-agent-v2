"""Alıntı denetimi: yalnız biçim farkı yok sayılır, içerik olabilecek işaret korunur."""

import pytest

from visual_agent.verification.quote import (
    QUOTE_LIMIT,
    contains_whole,
    labeled_cells,
    pieces_match,
    quote_matches,
    skipped_cells,
    starts_cell,
    without_cut_fraction,
)
from visual_agent.verification.text import markdown_plain_form, numbers_in, quote_form

# Gerçek örnekler: parça metni ve modelin alıntısı (FastReact tur 1, sorular 2, 12, 15, 7, 17).
LOG_SOURCE = (
    "or checking here. **Log to text file:** This is provided to help FastReact support staff"
    " to diagnose problems. Only turn this on if you are asked to by FastReact staff."
)
MENU_SOURCE = (
    "# Main Menu - Tools - Archiving - Archive Orders **Source:** FastReact Help (version 4.44)"
    " — User manual\n**Menu path:** Main Menu > Tools > Archiving > Archive Orders\n"
    "**Index keywords:** Archive"
)
WILDCARD_SOURCE = (
    "Wild cards explained Two wild card match characters are available. An asterisk ‘\\*’ and a"
    " question mark ‘?’. The asterisk matches any number of characters whilst the question mark"
    " matches one single character."
)
POSSIBLE_SOURCE = (
    'When the delivery date is changed the system will also generate a "possible" date for the'
    " order. A possible date is the best estimated date based on where the order has been planned."
)
RELEASE_SOURCE = (
    "*Context: FastReact Help › Software Releases > 4.44 › Release content › New Enhancements And"
    " Additional Fucntionality* **Ref 17394 — New reporting function @SPLITPART to allow splitting"
    " of data in a reporting field** Functionality has been added to allow the splitting of data"
)
RELEASE_QUOTE = (
    "Software Releases > 4.44 › Release content › New Enhancements And Additional"
    " Fucntionality* **Ref 17394 — New reporting function @SPLITPART to allow"
)
KWARGS_SOURCE = "pass **kwargs and **bold** text"


@pytest.mark.parametrize(
    ("quote", "source"),
    [
        (
            "Log to text file: This is provided to help FastReact support staff to diagnose"
            " problems. Only turn this on if you are asked to by FastReact staff.",
            LOG_SOURCE,
        ),
        ("Menu path: Main Menu > Tools > Archiving > Archive Orders", MENU_SOURCE),
        (
            "Two wild card match characters are available. An asterisk ‘*’ and a question mark"
            " ‘?’.",
            WILDCARD_SOURCE,
        ),
        (
            "the system will also generate a 'possible' date for the order. A possible date is"
            " the best estimated date based on where the order has been planned.",
            POSSIBLE_SOURCE,
        ),
        (RELEASE_QUOTE, RELEASE_SOURCE),
    ],
)
def test_real_quotes_differing_only_in_format_are_accepted(quote: str, source: str) -> None:
    assert quote_matches(quote, source, "tr")


@pytest.mark.parametrize(
    ("quote", "source"),
    [
        ("bold.", "**bold**."),
        ("Use Archive Orders, then save.", "Use **Archive Orders**, then save."),
        ("Set it to bold-italic now", "Set it to ***bold-italic*** now"),
        ("Enter P.CODE here", "Enter `P.CODE` here"),
        ("pass **kwargs and bold text", KWARGS_SOURCE),
    ],
)
def test_markdown_emphasis_and_code_marks_are_format(quote: str, source: str) -> None:
    assert quote_matches(quote, source, "tr")


@pytest.mark.parametrize(
    ("quote", "source"),
    [
        ("Enter ABC to match", "Enter ABC* to match"),
        ("Filter .txt files only", "Filter *.txt files only"),
        ("pass kwargs and", KWARGS_SOURCE),
        ("pass kwargs to the function", "pass **kwargs to the function"),
        ("result is 234", "result is 2*3*4"),
        ("x2 + y2", "x**2 + y**2"),
        ("call init now", "call __init__ now"),
    ],
)
def test_marks_that_may_be_content_are_not_dropped(quote: str, source: str) -> None:
    assert not quote_matches(quote, source, "tr")


@pytest.mark.parametrize(
    "source",
    [
        "Enter ABC* to match",
        "pass **kwargs to the function",
        "Use `ls -la` here",
        "result is 2*3*4",
    ],
)
def test_a_verbatim_quote_of_content_marks_is_accepted(source: str) -> None:
    assert quote_matches(source, source, "tr")


@pytest.mark.parametrize(
    ("quote", "source"),
    [
        ("Production is 1500 units per day.", "**Production** is 1000 units per day."),
        ("Bel ölçüsü 76 mm.", "**Bel ölçüsü** 76 cm."),
        ("Tolerans 15 cm.", "**Tolerans** 1,5 cm."),
        ("Kapasite 1000 adet.", "**Kapasite** 1.000 adet."),
        ("Mandatory field: `P.TYPE`", "**Mandatory field:** `P.CODE`"),
        ("Use O.QTY WEEK in the layout.", "Use **O.QTY_WEEK** in the layout."),
        ("Use @SUMS in the layout.", "Use `@SUM` in the layout."),
        ("Only turn this on if asked to by FastReact staff.", LOG_SOURCE),
        ("Only turn this on if you are explicitly asked to by FastReact staff.", LOG_SOURCE),
        (RELEASE_QUOTE.replace("17394", "17349"), RELEASE_SOURCE),
    ],
)
def test_quotes_with_a_different_value_code_or_wording_are_still_rejected(
    quote: str, source: str
) -> None:
    assert not quote_matches(quote, source, "tr")


def test_labeled_quote_matches_through_emphasis() -> None:
    assert quote_matches("Week numbers: Enabled", "**Week numbers:** Enabled | Year 1: x", "tr")
    assert quote_matches("Week numbers: Enabled", "Week numbers: Enabled | Year 1: x", "tr")


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("**Log to text file:** On", "log to text file: on"),
        ("Use **Archive Orders**, then", "use archive orders, then"),
        ("`EF.NAME` alanı", "ef.name alanı"),
        ("An asterisk ‘\\*’", 'an asterisk "*"'),
        ("*Context: Help › Index*", "context: help › index"),
        (KWARGS_SOURCE, "pass **kwargs and bold text"),
        ("ABC* and *.txt", "abc* and *.txt"),
        ("2*3*4 and x**2", "2*3*4 and x**2"),
        ("O.QTY_WEEK~1, __init__ and _x_", "o.qty_week~1, __init__ and _x_"),
        ("# Başlık [bağlantı](x) | a | b", "# başlık [bağlantı](x) | a | b"),
        ("C:\\Program Files\\FastReact", "c:\\program files\\fastreact"),
        ("“possible”  date\nnext", '"possible" date next'),
        ("`my_var` değişkeni", "my_var değişkeni"),  # kod içinde kaçış kalmaz
        ("``x**2`` ve `a_b`", "x**2 ve a_b"),
    ],
)
def test_parser_removes_only_emphasis_code_marks_and_escapes(text: str, expected: str) -> None:
    assert markdown_plain_form(text) == expected


def test_quote_without_backticks_matches_inline_code_with_underscores_or_stars() -> None:
    """PR #4 (Bugbot): kod içindeki alt çizgi ve yıldız kaçışla korununca ters bölü kodda
    kalıyordu; kodu ters tırnaksız alıntılayan doğru alıntı reddediliyordu."""
    source = "Kolon `my_var` ile `x**2` hesaplanır"
    assert quote_matches("Kolon my_var ile x**2 hesaplanır", source, "tr")
    assert not quote_matches("Kolon my_var ile x**3 hesaplanır", source, "tr")


@pytest.mark.parametrize(
    "source",
    [
        "Tork değeri \\`2*3*4\\` Nm",  # kaçışlı ters tırnak kod değildir
        "Tork değeri `2*3*4 Nm",  # kapanmayan ters tırnak
        "Tork değeri \\\\`2*3*4` Nm",  # kaçışlı ters bölüden sonraki kod
    ],
)
def test_text_that_is_not_inline_code_keeps_its_stars(source: str) -> None:
    """Yıldızlar içerik olarak kalır; vurgu sanılıp silinseydi "234" doğrulanırdı."""
    assert not quote_matches("234", source, "tr")
    assert not quote_matches("değeri 234 Nm", source, "tr")


def test_same_text_inside_and_outside_code_is_read_the_same() -> None:
    assert markdown_plain_form("`my_var` ve my_var") == "my_var ve my_var"
    assert markdown_plain_form("`a\n_b_`") == "a _b_"


def test_verbatim_way_changes_only_quote_marks_and_spacing() -> None:
    assert quote_form("**A** ‘x’  y") == '**a** "x" y'


def test_escaped_asterisks_are_literal_not_emphasis() -> None:
    assert markdown_plain_form("\\*\\*not bold\\*\\*") == "**not bold**"


@pytest.mark.parametrize(
    ("quote", "source"),
    [
        ("4 cm", "Genişlik 74 cm"),
        ("2,5", "Beden M: 72,5 | Beden L: 74,0"),
        ("Genişlik 7", "Genişlik 7,5 cm"),
        ("72", "Kod 1720 kayıtlı"),
        ("5 adet", "Parti 1.5 adet"),
    ],
)
def test_quote_cannot_start_or_end_inside_a_number(quote: str, source: str) -> None:
    assert not quote_matches(quote, source, "tr")


def test_labeled_quote_cannot_cut_a_number() -> None:
    assert not quote_matches("Genişlik: 7", "Genişlik: 72 | Boy: 110", "tr")


@pytest.mark.parametrize(
    ("quote", "source"),
    [
        ("M: 76,5", "İç paça | M: 76,5 | Tolerans: 0,5"),
        ("76,5", "İç paça | M: 76,5."),
        ("Genişlik 74 cm", "Ölçü: Genişlik 74 cm, boy 110 cm"),
        ("1,0", "Tolerans (cm): 1,0"),
    ],
)
def test_whole_numbers_are_still_accepted(quote: str, source: str) -> None:
    assert quote_matches(quote, source, "tr")


CUT_SOURCE = (
    "Dikiş makinesi ayarlarında kullanılacak iğne numarası ve iplik kalınlığı üretim talimatında"
    " belirtilen değerlere göre seçilmeli ve her vardiya başında kontrol edilmelidir ve kayıt"
    " tutulur."
)
# Kesik alıntı hoşgörüsü yalnız 135-150 karakterde açıktır (kararlar 0055); baş, kuyruğuyla
# birlikte o aralıkta kalacak yerden başlar.
CUT_LONG_HEAD = CUT_SOURCE.removesuffix(" kayıt tutulur.")
CUT_HEAD = CUT_LONG_HEAD.removeprefix("Dikiş makinesi ayarlarında kullanılacak iğne ")


def test_cut_quote_cannot_add_a_number_in_its_unchecked_tail() -> None:
    assert not quote_matches(CUT_HEAD + " değer 99 cm.", CUT_SOURCE, "tr")


def test_cut_quote_cannot_add_a_code_in_its_unchecked_tail() -> None:
    assert not quote_matches(CUT_HEAD + " kod PNT-77.", CUT_SOURCE, "tr")


def test_cut_quote_with_a_plain_broken_tail_is_still_accepted() -> None:
    assert quote_matches(CUT_HEAD + " kayıt tutu", CUT_SOURCE, "tr")


@pytest.mark.parametrize(
    "source", ["Çalışma sıcaklığı -5 °C", "Çalışma sıcaklığı −5 °C", "En düşük (-5 °C)"]
)
def test_quote_cannot_drop_the_minus_sign_of_a_value(source: str) -> None:
    assert not quote_matches("5 °C", source, "tr")


@pytest.mark.parametrize(
    ("quote", "source"),
    [
        ("-5 °C", "Çalışma sıcaklığı -5 °C"),
        ("14 dikiş", "10-14 dikiş"),
        ("10-14 dikiş", "10-14 dikiş"),
    ],
)
def test_a_dash_that_is_not_a_sign_does_not_block_the_quote(quote: str, source: str) -> None:
    assert quote_matches(quote, source, "tr")


def test_digits_inside_a_code_are_not_a_quotable_value() -> None:
    assert not quote_matches("5 adet", "Kod A-5 adet", "tr")


def test_cut_quote_cannot_add_a_number_word_in_its_unchecked_tail() -> None:
    assert not quote_matches(CUT_HEAD + " beş kez yapılır.", CUT_SOURCE, "tr")


@pytest.mark.parametrize("tail", [" İki kez yapılır.", " ALTI kez yapılır.", " **İki** kez."])
def test_cut_quote_cannot_add_a_capitalized_number_word_in_its_tail(tail: str) -> None:
    assert not quote_matches(CUT_HEAD + tail, CUT_SOURCE, "tr")


def test_html_escaped_quote_mark_from_the_model_matches_the_source() -> None:
    """Model JSON'da tırnağı `&quot;` yazabiliyor; değer ve kelimeler yine birebir aranır."""
    source = 'Material Details: KNT-222888/PacMan - Fleece/58.6" | Qty: 1.5454'

    assert quote_matches("Fleece/58.6&quot; | Qty: 1.5454", source, "en")
    assert not quote_matches("Fleece/58.6&quot; | Qty: 1.5455", source, "en")


def test_spacing_around_the_table_cell_separator_is_format() -> None:
    source = "XL: 30 | XXL: 31 | 3XL: 32 | 4XL: 33 | 5XL: 34"

    assert quote_matches("XL: 30 | XXL: 31 | 3XL: 32 | 4XL: 33|", source, "en")
    assert not quote_matches("XL: 30 | XXL: 31 | 3XL: 32 | 4XL: 38|", source, "en")


# --- Mutasyon denetimi (tur 4): yaşayan mutantların gösterdiği sınanmamış davranışlar ---

LONG_SOURCE = CUT_SOURCE + " " + CUT_SOURCE


@pytest.mark.parametrize(
    "text",
    ["Kod AB-", "Kod ABC-", "Ölçü 5 -", LONG_SOURCE + " -", LONG_SOURCE + " Boy 5."],
)
def test_a_dash_or_dot_at_the_very_end_is_plain_text(text: str) -> None:
    """Metnin son karakteri çizgi ya da noktaysa ardında rakam aranmaz; alıntı kabul edilir
    (kısa ve 256 karakterden uzun metinde, çizgi tek ve çift konumda)."""
    assert quote_matches(text, text, "tr")


@pytest.mark.parametrize(
    ("quote", "source"),
    [
        ("5", "Çalışma sıcaklığı -5"),  # işaretli sayı metnin sonunda
        ("5 ile 7", "-5 ile 7"),  # işaret metnin başında, metin rakamla bitiyor
        ("6 derece", "1234a -6 derece"),  # çizgiden önce harf, daha önce rakamlar
        ("5 adet", "1,5 adet"),  # ondalık sayı metnin başında
        ("Genişlik 7", "Genişlik 7,5"),  # ondalık sayı metnin sonunda
    ],
)
def test_quote_cannot_cut_a_signed_or_decimal_number_at_the_text_edges(
    quote: str, source: str
) -> None:
    assert not quote_matches(quote, source, "tr")


@pytest.mark.parametrize(
    ("quote", "source"),
    [
        ("9 ef", "ab cd 7-9 ef"),  # aralık çizgisi: önündeki karakter rakam, öbürleri değil
        ("Boy 5", "Boy 5. Sonra ölç"),  # cümle sonu noktası sayının parçası değil
    ],
)
def test_range_dash_and_sentence_dot_do_not_block_the_quote(quote: str, source: str) -> None:
    assert quote_matches(quote, source, "tr")


@pytest.mark.parametrize(
    ("quote", "source"),
    [
        ("En: 110", "Boy: 110 cm"),  # etiket başka (alfabede sonra gelse de)
        ("X: a|b", "X: k a|b"),  # değerde hücre ayırıcı
        ("A|X: 5", "A|X: k 5"),  # etikette hücre ayırıcı
    ],
)
def test_labeled_quote_needs_the_same_label_and_no_cell_separator(quote: str, source: str) -> None:
    assert not quote_matches(quote, source, "tr")


def test_labeled_cells_split_at_the_first_or_the_last_label_separator() -> None:
    line = "Not | Renk: 100: White | Adet: 5"

    assert labeled_cells(line) == [("Renk", "100: White"), ("Adet", "5")]
    assert labeled_cells(line, last=True) == [("Renk: 100", "White"), ("Adet", "5")]


def test_labeled_cells_skip_a_label_longer_than_eighty_characters() -> None:
    assert labeled_cells("L" * 80 + ": 1") == [("L" * 80, "1")]
    assert labeled_cells("L" * 81 + ": 1") == []


CUT_SHORT_HEAD = CUT_SOURCE[: CUT_SOURCE.index(" ve her vardiya")]


@pytest.mark.parametrize(("length", "expected"), [(134, False), (135, True)])
def test_cut_quote_is_accepted_only_near_the_length_limit(length: int, expected: bool) -> None:
    """Sonu bozuk alıntı ancak uzunluk sınırına (150) en çok 15 karakter kala kabul edilir."""
    quote = CUT_SHORT_HEAD + " " + "q" * (length - len(CUT_SHORT_HEAD) - 1)

    assert len(quote) == length
    assert quote_matches(quote, CUT_SOURCE, "tr") is expected


@pytest.mark.parametrize(("tail", "expected"), [(" " + "q" * 19, True), (" " + "q" * 20, False)])
def test_cut_quote_tail_is_at_most_twenty_characters(tail: str, expected: bool) -> None:
    assert quote_matches(CUT_HEAD + tail, CUT_SOURCE, "tr") is expected


@pytest.mark.parametrize(
    "quote",
    [
        "",
        "   ",
        " [3",
        "Bu cümle kaynakta hiç geçmeyen sözcüklerden kurulmuştur; uzunluk sınırına dayanması onu"
        " kaynakla örtüşen bir alıntı yapmaz, baştan sona uydurmadır ve reddedilir.",
        "uydurma" + " " * 140 + "söz",
    ],
)
def test_quote_without_any_matching_head_is_rejected(quote: str) -> None:
    """Boş alıntı ve başı kaynakta olmayan uzun alıntı (boşlukla uzatılmış olsa da) reddedilir."""
    assert not quote_matches(quote, CUT_SOURCE, "tr")


WORD_SOURCE = (
    "Makinenin yağ seviyesi ile kayış gerginliği bakım sorumlusu tarafından ölçülür ve ölçüm"
    " sonuçları üretim alanındaki vardiya amiri tarafından günde iki kez - gerekirse daha sık"
    " kontrol edilir ve bakım formuna işlenir."
)
WORD_HEAD = WORD_SOURCE[: WORD_SOURCE.index(" kez - ")].removeprefix("Makinenin yağ ")
DASH_HEAD = WORD_SOURCE[WORD_SOURCE.index("bakım") : WORD_SOURCE.index(" kontrol")]
BAR_SOURCE = "Hat A|Hat B: " + WORD_SOURCE[WORD_SOURCE.index("gerginliği") :]
BAR_HEAD = BAR_SOURCE[: BAR_SOURCE.index(" kez - ")] + " kez"
PATHS = (
    "üretim/planlama/haftalık/çizelge/arşivi",
    "üretim/kalite/kontrol/haftalık/ölçüm/raporları",
    "üretim/bakım/arıza/onarım/kayıt/defteri",
)
PATH_SOURCE = "Kayıtlar şu iki " + " ".join(PATHS) + " klasöründe saklanır."
LONG_PATH_SOURCE = "Yol: " + "/".join(PATHS) + "/yedek/kopya klasöründe."


@pytest.mark.parametrize(
    ("quote", "source"),
    [
        (WORD_HEAD + " kex", WORD_SOURCE),  # sayı sözcüğü başın son sözcüğü
        (WORD_HEAD + " kex yap", WORD_SOURCE),  # iki sözcüklü kuyruk
        (DASH_HEAD + " kontx edil", WORD_SOURCE),  # başta çizgi: yazılı sözcük sayısı fazla
        (BAR_HEAD + " dahx", BAR_SOURCE),  # başta bitişik "|": yazılı sözcük sayısı az
        ("iki " + " ".join(PATHS) + " ve de bu şu", PATH_SOURCE),  # kuyruk baş kadar sözcük
        ("/".join(PATHS) + "/yedek/kopya klasörx", LONG_PATH_SOURCE),  # baş tek sözcük
    ],
)
def test_number_word_in_the_matched_head_does_not_block_a_cut_quote(
    quote: str, source: str
) -> None:
    """Yazıyla sayı yalnız denetlenmeyen kuyrukta aranır; kaynakla örtüşen baştaki "iki"
    alıntıyı düşürmez."""
    assert quote_matches(quote, source, "tr")


@pytest.mark.parametrize(
    ("quote", "source"),
    [
        (CUT_HEAD + " on kez yapılır.", CUT_SOURCE),  # Türkçe "on"
        (CUT_HEAD + " iki - ad ne", CUT_SOURCE),  # çizgi kuyruğun sözcük sayısını azaltır
        (BAR_HEAD + " üç kez olur.", BAR_SOURCE),  # baştaki "|" sözcük sayısını artırır
    ],
)
def test_cut_quote_cannot_hide_a_number_word_when_the_word_count_changes(
    quote: str, source: str
) -> None:
    assert not quote_matches(quote, source, "tr")


PIECE_SOURCE = "Uzun: 110 cm | Kısa: 90 cm | Kalın: 4 mm"


@pytest.mark.parametrize(
    ("pieces", "expected"),
    [
        (["Uzun: 110 cm", "Kalın: 4 mm"], True),
        (["110 cm", "Kısa: 90 cm"], True),
        (["Kısa: 90 cm", "Uzun: 110 cm"], False),  # ters sıra
        (["110 cm", "110 cm"], False),  # aynı parça iki kez, kaynakta bir kez
        (["Uzun: 110 cm | Kısa", "Kısa: 90 cm"], False),  # örtüşen parçalar
        ([], False),
    ],
)
def test_pieces_must_follow_each_other_in_the_source(pieces: list[str], expected: bool) -> None:
    assert pieces_match(pieces, PIECE_SOURCE, "tr") is expected


@pytest.mark.parametrize(
    ("piece", "source", "expected"),
    [
        ("M: 74,0", "Beden toplam M: 74,0 | M: 74,0", True),  # ilk geçiş hücre ortasında
        ("M: 74,0", "Beden toplam M: 74,0 | Beden L: 76,0", False),
        ("", "Beden M: 74,0 | Beden L: 76,0", False),  # boş parça hücre başı sayılmaz
    ],
)
def test_piece_starts_a_cell_only_at_a_cell_start(piece: str, source: str, expected: bool) -> None:
    assert starts_cell(piece, source) is expected


SIZE_ROW = "Beden S: 70 | Beden M: 72 | Beden L: 74 | Tolerans: 1"
PATH_ROW = "Bölüm > Dikim | Adet: 5 | Süre: 3"


@pytest.mark.parametrize(
    ("quote", "source", "expected"),
    [
        (
            "Beden S: 70 | Beden L: 74 | Tolerans: 1",
            SIZE_ROW,
            ["Beden S: 70", "Beden L: 74", "Tolerans: 1"],
        ),
        ("Bölüm > Dikim | Süre: 3", PATH_ROW, ["Bölüm > Dikim", "Süre: 3"]),  # etiketsiz hücre
        ("Beden M: 72", SIZE_ROW, None),  # tek parça: atlanan hücre yok
        ("Beden M: 72 | Beden M: 72", SIZE_ROW, None),  # aynı hücre iki kez
        ("Adet: 5 | Renk: mavi", "Adet: 5 | Renk: mavi | Adet: 5", None),  # parça iki hücreye uyar
        (": 315 | Adet: 5", "Numune > : 315 | Adet: 5", None),  # yaprak etiketi boş
    ],
)
def test_skipped_cells_returns_the_whole_cells_or_nothing(
    quote: str, source: str, expected: list[str] | None
) -> None:
    assert skipped_cells(quote, source) == expected


# --- Tur 4 mutasyon incelemesinde (2026-12-04) bulunan açıklar. Tur 5'te kapananların testi
# geçer; açık kalanı (boşlukla uzatılmış alıntı) xfail'dir ve kapanınca kendiliğinden kırılır.

_KNOWN_GAP_HEAD = (
    "Vardiya başında temizlenir ve yağ seviyesi kontrol edilir, ardından deneme "
    "dikişi atılır ve sonuç forma yazılır, form amire teslim ed"
)


@pytest.mark.parametrize(
    ("source", "quote"),
    [
        ("Kalınlık .5 mm olmalıdır.", "5 mm olmalıdır"),
        ("Kalınlık ,5 mm olmalıdır.", "5 mm olmalıdır"),
        ("Kademe 2 -5 °C saklanır.", "5 °C saklanır"),
        ("Boy 1/5 cm kısaltılır.", "5 cm kısaltılır"),
    ],
)
def test_quote_cannot_start_inside_a_leading_decimal_a_spaced_minus_or_a_fraction(
    source: str, quote: str
) -> None:
    """ "0,5 mm"den "5 mm" ve "-5 °C"den "5 °C" gibi bu yazımlarda da reddedilir."""
    assert not quote_matches(quote, source, "tr")


@pytest.mark.xfail(strict=True, reason="açık: kesik alıntı kapısı alıntının ham uzunluğuna bakıyor")
def test_quote_padded_with_spaces_is_not_a_cut_quote() -> None:
    """Kaynakta yalnız "Dikiş" var; boşlukla 135 karaktere uzatılan alıntının sonu uydurma."""
    padded = "Dikiş" + " " * 125 + "yapılmaz"
    assert not quote_matches(padded, "Dikiş iki iğne ile atılır.", "tr")


@pytest.mark.parametrize("tail", [" yirmi kez", " yüz kez", " twenty times"])
def test_cut_quote_tail_cannot_carry_a_number_word_above_twelve(tail: str) -> None:
    """Kuyruktaki "on iki" gibi "yirmi", "yüz", "twenty" de sayı sözcüğüdür."""
    assert 135 <= len(_KNOWN_GAP_HEAD + tail) <= 150
    assert not quote_matches(_KNOWN_GAP_HEAD + tail, _KNOWN_GAP_HEAD + "ilir.", "tr")


@pytest.mark.parametrize(
    "tail",
    [" otuz kez", " kırk kez", " elli kez", " altmış kez", " yetmiş kez", " seksen kez"]
    + [" doksan kez", " bin kez", " Yüz kez", " BİN kez", " thirty", " forty", " fifty", " sixty"]
    + [" seventy", " eighty", " ninety", " hundred", " thousand", " Twenty"],
)
def test_cut_quote_tail_cannot_carry_tens_hundred_or_thousand(tail: str) -> None:
    assert not quote_matches(_KNOWN_GAP_HEAD + tail, _KNOWN_GAP_HEAD + "ilir.", "tr")


@pytest.mark.parametrize("tail", [" bina kez", " yüzey kez", " kabin kez", " hundreds"])
def test_word_that_only_contains_a_number_word_does_not_block_a_cut_quote(tail: str) -> None:
    assert quote_matches(_KNOWN_GAP_HEAD + tail, _KNOWN_GAP_HEAD + "ilir.", "tr")


def test_large_number_word_in_the_matched_head_does_not_block_a_cut_quote() -> None:
    head = "Kumaş yüz yüze katlanır ve bin dikişte bir kontrol edilir; " + _KNOWN_GAP_HEAD[53:]
    assert 135 <= len(head + " kex") <= 150
    assert quote_matches(head + " kex", head + "ilir.", "tr")


MINUS_SOURCE = "Kademe 2 -5 °C saklanır; aralık 10-14 dikiş, pay 3 - 4 mm."


@pytest.mark.parametrize(
    "quote",
    [
        "Kademe 2 -5 °C saklanır",  # boşluklu eksi alıntıda da aynı yazılırsa birebirdir
        "-5 °C saklanır",  # işaretiyle birlikte
        "Kademe 2",  # önündeki sayı işaretli sayıdan ayrıdır
        "14 dikiş",  # aralığın ucu
        "aralık 10-14 dikiş",
        "aralık 10 - 14 dikiş",  # aralık çizgisinin çevresindeki boşluk biçim farkıdır
        "pay 3-4 mm",
        "4 mm",
    ],
)
def test_spaced_minus_stays_a_sign_and_a_range_dash_stays_a_range(quote: str) -> None:
    assert quote_matches(quote, MINUS_SOURCE, "tr")


@pytest.mark.parametrize(
    "quote",
    [
        "5 °C saklanır",  # işaret düşmüş
        "Kademe 2-5 °C",  # eksi beş, "2-5" aralığı olarak yazılmış
        "Kademe 2 - 5 °C",
    ],
)
def test_spaced_minus_is_not_read_as_a_range_or_dropped(quote: str) -> None:
    assert not quote_matches(quote, MINUS_SOURCE, "tr")


def test_spaced_minus_is_kept_in_the_markdown_form_too() -> None:
    assert quote_matches("**Kademe** 2 -5 °C", "Kademe 2 -5 °C saklanır.", "tr")
    assert not quote_matches("**5** °C saklanır", "Kademe 2 -5 °C saklanır.", "tr")


@pytest.mark.parametrize(
    ("source", "quote"),
    [
        ("Boy 1/5 cm kısaltılır.", "Boy 1"),  # kesrin payı tek başına
        ("Boy 1/5 cm kısaltılır.", "Boy 1/"),  # kısa alıntı sınırda kesilmiş olamaz
        ("Boy 21/5 cm kısaltılır.", "1/5 cm"),
    ],
)
def test_quote_cannot_end_or_start_inside_a_fraction(source: str, quote: str) -> None:
    assert not quote_matches(quote, source, "tr")


@pytest.mark.parametrize(
    ("source", "quote"),
    [
        ("Boy 1/5 cm kısaltılır.", "Boy 1/5 cm"),
        ("Boy 1/5 cm kısaltılır.", "1/5"),
        ("Kumaş A/5 rafında.", "5 rafında"),  # harften sonraki eğik çizgi kesir değildir
        ("Kumaş 3/B rafında.", "Kumaş 3"),
        ("Devam…5 adet", "5 adet"),  # üç nokta ondalık ayraç değildir
        ("Devam...5 adet", "5 adet"),
        ("Liste: 3,,5 adet", "5 adet"),
        ("Kalınlık .5 mm olmalıdır.", ".5 mm"),
        ("Kalınlık .5 mm olmalıdır.", "Kalınlık"),
        (".5 mm", ".5 mm"),  # ondalık ayraç metnin başında
        ("/5 cm", "5 cm"),  # eğik çizgi metnin başında: önünde rakam yok
    ],
)
def test_whole_fraction_and_plain_slash_or_dots_do_not_block_the_quote(
    source: str, quote: str
) -> None:
    assert quote_matches(quote, source, "tr")


FRACTION_ROW = (
    "Dim: AB025 | Description: Across Shoulder | Tol (-): -3/8 | Tol (+): 3/8 | XXS: 13 1/4"
    " | XS: 13 3/4 | SM: 14 1/4 | MD: 14 3/4 | LG: 15 1/2 | XL: 16 1/2 | 2XL: 17 1/2"
)


def test_quote_cut_at_the_length_limit_may_end_on_a_fraction_slash() -> None:
    """Günlük tekrarında görüldü: 150 karakterde kesilen alıntı kesrin çizgisinde bitiyor."""
    cut = FRACTION_ROW[:QUOTE_LIMIT]
    assert cut.endswith("XL: 16 1/")
    assert quote_matches(cut, FRACTION_ROW, "en")
    assert not contains_whole(FRACTION_ROW, cut)
    assert contains_whole(FRACTION_ROW, cut, cut_end=True)


def test_cut_end_opens_only_a_trailing_slash() -> None:
    assert not contains_whole("XL: 16 1/2", "XL: 1", cut_end=True)
    assert not contains_whole("XL: 16 1/2", "6 1/", cut_end=True)  # başı yine sayıyı bölemez
    cut = FRACTION_ROW[: QUOTE_LIMIT - 1]
    assert cut.endswith("XL: 16 1")
    assert not quote_matches(cut, FRACTION_ROW, "en")


@pytest.mark.parametrize(("length", "expected"), [(134, False), (135, True)])
def test_trailing_slash_is_open_only_near_the_length_limit(length: int, expected: bool) -> None:
    quote = "x" * (length - 5) + " 16 1/"
    quote = quote[-length:]
    assert len(quote) == length
    assert quote_matches(quote, quote + "2 inç", "tr") is expected


@pytest.mark.parametrize(
    ("source", "quote"),
    [
        ("Raf 10 5 adet alır.", "5 adet"),  # iki sayı arasındaki boşluk bağlayıcı değildir
        ("Süre 38:72 dk olur.", "72 dk"),  # iki nokta üst üste de
    ],
)
def test_only_a_slash_between_digits_ties_a_fraction(source: str, quote: str) -> None:
    assert quote_matches(quote, source, "tr")


def test_long_row_quote_matches_and_may_be_cut_at_the_schema_limit() -> None:
    """Tablo satırı alıntısı 600 karaktere kadar uzar (kararlar 0055); şema sınırında kesilen
    alıntı 150'de kesilen gibi kesrin çizgisinde bitebilir."""
    row = " | ".join(f"Beden {size}: {size} 1/2" for size in range(30, 90))
    assert quote_matches(row[:300].rpartition(" | ")[0], row, "tr")
    cut = row[:600]
    while not cut.endswith("1/"):
        cut = cut[:-1]
    assert not contains_whole(row, cut)
    assert quote_matches(cut, row, "tr")


LONG_ROW = (
    "Style: 6028355 | Description: Tall Inseam Pant | POM: BW005 | Measurement: Inseam | "
    "Tolerance (+): 1/2 | Tolerance (-): 1/2 | XS: 30 | SM: 31 | MD: 32 | LG: 33 1/2 | "
    "XL: 34 3/4 | 2XL: 35 | Qty: 12 | Ratio: 3/4 | Speed: 1500 | Status: Approved | Trim: Nickel"
)
LONG_ROW_HEAD = LONG_ROW[: LONG_ROW.index(" | Status")]


@pytest.mark.parametrize("tail", [" rpm", " %", " milyon", " buçuk", " eksi", " | Onay: Hayır"])
def test_uncut_row_quote_cannot_end_in_text_the_source_does_not_have(tail: str) -> None:
    """150 ile şema sınırı arasındaki hücreli alıntıyı kesen sınır yok: kuyruğu hoşgörülmez
    (kararlar 0055, inceleme). Aynı kuyruk kaynakta yazmayan birimi ya da çarpanı taşırdı."""
    assert 150 < len(LONG_ROW_HEAD + tail) < 585
    assert quote_matches(LONG_ROW_HEAD, LONG_ROW, "en")
    assert not quote_matches(LONG_ROW_HEAD + tail, LONG_ROW, "en")


@pytest.mark.parametrize("end", ["XL: 34 3/", "Ratio: 3/", "Status: Rejected"])
def test_uncut_row_quote_cannot_stop_inside_a_fraction_or_change_a_cell(end: str) -> None:
    label = end.partition(":")[0]
    quote = LONG_ROW[: LONG_ROW.index(label + ":")] + end
    assert 150 < len(quote) < 585
    assert not quote_matches(quote, LONG_ROW, "en")


@pytest.mark.parametrize("tail", [" rpm", " kayıt tutx", " edilmeli"])
def test_plain_quote_beyond_the_prompt_limit_is_not_a_cut_quote(tail: str) -> None:
    """Düz metinde 150'yi aşan alıntıyı kesen bir sınır yoktur; sonu kaynakta yazmıyorsa
    reddedilir (kararlar 0055). Birebir geçen uzun alıntı kabul edilir."""
    assert len(CUT_LONG_HEAD) > 150
    assert quote_matches(CUT_LONG_HEAD, CUT_SOURCE, "tr")
    assert not quote_matches(CUT_LONG_HEAD + tail, CUT_SOURCE, "tr")


# --- Karma kesir tek sayıdır (kararlar 0056): alıntı onu bölemez ---

MIXED_ROW = "Dim: AB025 | XS: 13 3/4 | SM: 14 1/4 | MD: 14 3/4 | LG: 15"


@pytest.mark.parametrize(
    "quote",
    ["Dim: AB025 | XS: 13", "MD: 14", "3/4 | LG: 15", "4 | LG: 15", "SM: 14 1/4 | MD: 14"],
)
def test_quote_cannot_split_a_mixed_fraction(quote: str) -> None:
    """ "MD: 14 3/4" kaynağından "MD: 14" alıntısı 14'ü dayanak yapardı (kararlar 0044)."""
    assert not quote_matches(quote, MIXED_ROW, "en")
    assert not contains_whole(MIXED_ROW, quote)


@pytest.mark.parametrize("quote", ["MD: 14 3/4", "XS: 13 3/4 | SM: 14 1/4", "LG: 15", MIXED_ROW])
def test_quote_with_whole_mixed_fractions_still_matches(quote: str) -> None:
    assert quote_matches(quote, MIXED_ROW, "en")


@pytest.mark.parametrize(
    ("quote", "expected"),
    [
        ("LG: 15 1/2 | XL: 16 1/", {"15 1/2"}),
        ("LG: 15 1/2 | XL: 16 1/…", {"15 1/2"}),
        ("LG: 15 1/2 | XL: 16 1/ ...", {"15 1/2"}),
        ("LG: 15 1/2 | XL: 16 1/ [1", {"15 1/2"}),
        ("XL: 16 1/ … LG: 15 1/2", {"15 1/2"}),
        ("LG: 15 1/2 | XL: 16 1/2", {"15 1/2", "16 1/2"}),
        ("Tol: 3/", {"3"}),  # karma kesir değil
    ],
)
def test_cut_mixed_fraction_is_dropped_from_the_evidence(quote: str, expected: set[str]) -> None:
    assert numbers_in(without_cut_fraction(quote)) == expected

import pytest

from visual_agent.domain.result import MAX_QUESTION_CHARS
from visual_agent.verification.text import (
    canon_chars,
    identifiers_in,
    is_grounded,
    list_marks,
    marked_tokens,
    measures_in,
    mixed_parts,
    normalize,
    numbers_in,
    prefixed_codes_in,
    strip_citations,
    turkish_lower,
    turkish_tens,
    word_number_spans,
    word_numbers,
)


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("S-7300A makinesinde 11 dikiş, E-07 hatası, ASTM D6193", {"11"}),
        ("10-14 dikiş", {"10", "14"}),
        ("Adımlar:\n1. Gücü kapatın.\n4. Somunu (2) çevirin.\n12) Kontrol edin", {"2"}),
        ("Şu adımları izleyin: 1) Güçten ayırın. 2) Makine başını 90° kaldırın.", {"90"}),
        ("Hız 4. kademeye alınır, 3000 sti/min", {"4", "3000"}),
        ("12mm ve 3/16", {"12", "3", "16"}),
        ("Bantlar sol kolda [1, 2]. Hız 5000 [2,3,5]; ayar [1-3] ve [1; 4].", {"5000"}),
        ("ekipmanlar: [1, 5] 1. Gözlük takın. [1, 5] 2. Uygun ayakkabı giyin.", set()),
        ("Paneldeki düğmeler [1]:<br>1. Saat ekranı<br>2. Seçici düğme", set()),
        ("varsayılan 2.00, ayar 0,50 ve .5 mm", {"2", "0.5"}),
        ("Keep pressing the button ❶", {"1"}),
        ("Ceza tutarı 1.000 TL", {"1.000"}),
        ("Parti 1.500 adet, ayrıca 1,5 kg", {"1.500", "1.5"}),
        ("Kalınlık 0,500 mm", {"0.5"}),
        ("Sıcaklık -5 °C, en az −10 ve (-2)", {"-5", "-10", "-2"}),
        ("5-10 mm aralığı", {"5", "10"}),
        ("Bel 40,0 ya da 40", {"40"}),
        ("30. günde ödeme yapılır", {"30"}),
        ("Price 1,234.50 USD", {"1,234.50"}),
        ("Fiyat 1.234,50 TL", {"1.234,50"}),
        ("Tarih 12.05.2024.", {"12.05.2024"}),
    ],
)
def test_numbers_in(text: str, expected: set[str]) -> None:
    assert numbers_in(text) == expected


def test_vulgar_fraction_reads_as_the_same_number() -> None:
    assert numbers_in("½ inch") == numbers_in("1/2 inch")


def test_word_numbers_ignore_ambiguous_words() -> None:
    assert word_numbers("every six months, a team of two workers, back on again, once") == {
        "6",
        "2",
    }


def test_normalize_ignores_multiplication_sign_style() -> None:
    assert normalize("Please use the needle DC × 27") == normalize("Please use the needle DC X 27")


def test_canon_chars_reads_circled_digits() -> None:
    assert canon_chars("❶ ➋ ⓷ ⓬ ① ⑳") == "1 2 3 12 1 20"


def test_normalize_handles_width_and_superscript() -> None:
    assert normalize("Ｘ²") == "x2"


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("Kolon SIPARIS_TARIHI olarak değişir.", {"siparis_tarihi"}),
        ("PNT-4417 modelinde", {"pnt-4417"}),
        ("E050 hatası", {"e050"}),
        ("siparis_tarihi alanı", {"siparis_tarihi"}),
        ("`dbo.Musteri` tablosu", {"dbo.musteri"}),
        ("SİPARİŞ_TARİHİ kolonu", {"sipariş_tarihi"}),
        ("Normal bir Türkçe cümle, iki-üç kelime.", set()),
    ],
)
def test_identifiers_in(text: str, expected: set[str]) -> None:
    assert identifiers_in(text) == expected


@pytest.mark.parametrize(
    ("text", "expected"),
    [("İki gün", {"2"}), ("ALTI adım", {"6"}), ("SIX steps", {"6"}), ("Üç kez", {"3"})],
)
def test_word_numbers_read_capitalised_turkish_and_english(text: str, expected: set[str]) -> None:
    assert word_numbers(text) == expected


@pytest.mark.parametrize(
    ("text", "language", "expected"),
    [
        ("Bekleme on dakikadır.", "tr", {("10", "dakikadir")}),
        ("On dakika bekleyin, on iki adım.", "tr", {("10", "dakika"), ("12", "adim")}),
        ("Süre on.", "tr", {("10", "")}),
        ("Anahtarı ON konumuna getirin.", "tr", set()),
        ("Turn on the switch.", "en", set()),
        ("Bekleme on dakikadır.", "", set()),
        ("press on bir", "", set()),
        ("Renk bloklaması (Color blocking on 3 stripes) sorun yaratır.", "tr", set()),
    ],
)
def test_turkish_ten_counts_only_in_turkish_text(
    text: str, language: str, expected: set[tuple[str, str]]
) -> None:
    assert turkish_tens(text, language) == expected


@pytest.mark.parametrize(
    ("text", "merged", "turkish"),
    [
        ("KILIF", "kilif", "kılıf"),
        ("İKİ", "iki", "iki"),
        ("kılıf", "kilif", "kılıf"),
        ("PNT-1162", "pnt-1162", "pnt-1162"),
    ],
)
def test_turkish_lower_keeps_or_merges_the_dotless_i(text: str, merged: str, turkish: str) -> None:
    assert turkish_lower(text, merge_dotless_i=True) == merged
    assert turkish_lower(text) == turkish


def test_identifiers_match_whatever_the_dotted_or_dotless_i() -> None:
    assert identifiers_in("KIL-12 kodu") == identifiers_in("`kıl-12` kodu") == {"kil-12"}


@pytest.mark.parametrize("dash", ["\u2010", "\u2011"])
def test_hyphen_variants_read_as_a_hyphen(dash: str) -> None:
    """Word'ün bölünmez tiresiyle yazılmış kod kod olarak, eksi işareti eksi olarak okunur."""
    source = f"PNT{dash}1162 tork 12 Nm; sıcaklık {dash}5 °C"

    assert identifiers_in(source) == identifiers_in("PNT-1162 tork 12 Nm; sıcaklık -5 °C")
    assert prefixed_codes_in(source) == prefixed_codes_in("PNT-1162")
    assert numbers_in(source) == {"12", "-5"}
    assert normalize(f"PNT{dash}1162") == normalize("PNT-1162")


@pytest.mark.parametrize(
    ("rewritten", "expected"),
    [
        ("6–9 inç kaç puan?", True),  # uzun tireli aralık kullanıcının yazdığı gibi
        ("6 - 9 inç kaç puan?", True),
        ("Tork değeri - 12 Nm mi?", False),  # tireden sonra eklenen sayı denetlenir
        ("Sıcaklık ayarı - 5 derece mi?", False),
        ("Sıcaklık –5 derece mi?", False),
    ],
)
def test_a_dash_joins_only_a_range_the_user_wrote(rewritten: str, expected: bool) -> None:
    said = ("Peki 6–9 inç?", "Vida kaç Nm, sıcaklık ayarı ne?")
    assert is_grounded(rewritten, said) is expected


@pytest.mark.parametrize(
    ("rewritten", "expected"),
    [
        ("Sıcaklık -5 derece mi?", False),  # ASCII eksiden sonraki sayı da denetlenir
        ("Sıcaklık değeri-17 mi?", False),
        ("Sıcaklık -5 derece ise vida kaç Nm?", False),
        ("PNT-1162 tork kaç Nm?", True),  # kod tiresi eksi değildir
        ("abc-12 kodunun torku kaç?", True),  # kullanıcının yazdığı tireli sözcük bozulmaz
        ("Sıcaklık -3 derece ise tork kaç?", True),
        ("Sıcaklık 3 derece ise tork kaç?", False),  # eksi düşmez
        ("Tork 7 Nm mi?", True),
        ("Tork -7 Nm mi?", False),  # eksi eklenmez
        ("6-9 inç için tork?", True),
        ("9 inç için tork?", False),  # aralık daralmaz
        ("1162 Nm mi?", False),  # kodun parçası tek başına söylenmemiştir
    ],
)
def test_a_number_after_an_ascii_minus_is_checked(rewritten: str, expected: bool) -> None:
    said = ("PNT-1162 ve abc-12 kodunun torku?", "Sıcaklık -3 derece ise? Tork 7 Nm, 6-9 inç")
    assert is_grounded(rewritten, said) is expected


# Çalışma anında üretilen "tr": belge dili veritabanından gelir, kaynak koddaki sabitle aynı nesne
# değildir. Dil karşılaştırması kimlikle (is) değil değerle yapılmalı.
_RUNTIME_TR = "TR".lower()


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("5 - 7 arası değişir", set()),  # listedeki "-" yer tutucudur, sayı değildir
        ("twice daily", {"2"}),
        ("Apply twice, then wait two minutes", {"2"}),
    ],
)
def test_word_numbers_read_twice_and_skip_the_placeholder_dash(
    text: str, expected: set[str]
) -> None:
    assert word_numbers(text) == expected


@pytest.mark.parametrize(
    ("text", "language", "expected"),
    [
        ("on bir gün", "tr", {("11", "gün")}),
        ("On bir adım, on iki tur, on gün", "tr", {("11", "adim"), ("12", "tur"), ("10", "gün")}),
        ("on bir gün", _RUNTIME_TR, {("11", "gün")}),
        ("on bir gün", "vi", set()),  # alfabede "tr"den sonra gelen dil de Türkçe değildir
    ],
)
def test_turkish_eleven_is_read_only_in_turkish_text(
    text: str, language: str, expected: set[tuple[str, str]]
) -> None:
    assert turkish_tens(text, language) == expected


@pytest.mark.parametrize(
    ("language", "expected"),
    [
        ("tr", [(19, 22), (8, 10)]),
        (_RUNTIME_TR, [(19, 22), (8, 10)]),
        ("en", [(19, 22)]),
        ("", [(19, 22)]),
        ("vi", [(19, 22)]),
    ],
)
def test_stream_mask_covers_turkish_ten_only_in_turkish_text(
    language: str, expected: list[tuple[int, int]]
) -> None:
    """Akış maskesi yalnız "on" sözcüğünü örter; ardındaki sözcük açık kalır."""
    assert word_number_spans("Bekleme on dakika, two kez", language) == expected


def test_stream_mask_covers_the_whole_turkish_twelve() -> None:
    assert word_number_spans("On iki adım, üç tur", "tr") == [(3, 6), (13, 15), (0, 6)]


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("❶❿", "110"),
        ("➀➁➉", "1210"),
        ("➊➓", "110"),
        ("⓵⓾", "110"),
        ("⓫⓴", "1120"),
        ("⓿", "0"),
        ("➔ ❵", "➔ ❵"),  # dizilerin hemen ardındaki işaretler rakam değildir
    ],
)
def test_canon_chars_reads_each_circled_digit_series_end_to_end(text: str, expected: str) -> None:
    assert canon_chars(text) == expected


def test_normalize_ignores_typographic_quotes_and_long_dashes() -> None:
    assert normalize("“Ayar” – 5 — 7") == '"ayar"-5-7'
    assert normalize("Operator’s Manual") == "operator's manual"


def test_list_mark_word_is_read_without_bold_marks() -> None:
    marks = {("1", "kaydet"), ("2", "kapat")}
    assert list_marks("1. **Kaydet** düğmesine basın. 2) Kapat") == marks


@pytest.mark.parametrize(
    ("language", "expected"),
    [
        ("tr", {("5", "gr"), ("5", "g")}),
        (_RUNTIME_TR, {("5", "gr"), ("5", "g")}),
        ("en", {("5", "gr")}),  # İngilizce belgede "gr" grain olabilir
        ("vi", {("5", "gr")}),
        ("", {("5", "gr")}),
    ],
)
def test_gr_covers_g_only_in_a_turkish_document(
    language: str, expected: set[tuple[str, str]]
) -> None:
    assert measures_in("5 gr", language) == expected


def test_identifier_written_both_quoted_and_bare_is_still_checked() -> None:
    text = "`PNT-4417` kodu PNT-4417 ile aynı, `dbo.Musteri` ayrı"
    assert identifiers_in(text) == {"pnt-4417", "dbo.musteri"}


def test_marked_tokens_keep_the_minus_only_where_it_was_written() -> None:
    marked = {"12", "-15", "-5,5", "a5", "-7", "c"}
    assert marked_tokens("Tork 12 Nm, -15 °C, -5,5 bar, A5 ve -7") == marked


@pytest.mark.parametrize(
    ("rewritten", "said", "expected"),
    [
        ("Sıcaklık 12 derece ise tork kaç?", "Sıcaklık -12 derece ise?", False),  # eksi düşmez
        ("Sıcaklık 5,5 derece ise tork kaç?", "Sıcaklık -5,5 derece ise?", False),
        ("Sıcaklık -5,5 derece ise tork kaç?", "Sıcaklık -5,5 derece ise?", True),
        ("siparis_tarihi kolonu nedir?", "kolon nedir?", False),  # küçük harfli teknik ad
        ("siparis_tarihi kolonu nedir?", "siparis_tarihi kolonu?", True),
        ("7 12", "12 7", True),  # kullanıcının bütün değerleri geçse de kabul edilir
        ("   ", "tork kaç", False),
        ("tork " * (MAX_QUESTION_CHARS // 5), "tork kaç", True),  # tam sınırda
        ("tork " * (MAX_QUESTION_CHARS // 5) + "a", "tork kaç", False),  # sınırın bir üstü
    ],
)
def test_grounding_rejects_dropped_minus_new_identifier_empty_and_overlong(
    rewritten: str, said: str, expected: bool
) -> None:
    assert is_grounded(rewritten, (said,)) is expected


def test_citation_ranges_are_removed_whatever_their_size() -> None:
    """Çok geniş ya da ters aralık açılmadan kalkar; bellek aralığın boyuna bağlı değildir."""
    text = "Hız 5000 [1-999999999999999999], ayar [3-1] ve [2, 4-6; 9]."
    assert strip_citations(text) == "Hız 5000 , ayar  ve ."
    assert numbers_in(text) == {"5000"}


@pytest.mark.parametrize("citation", ["[0-3]", "[0-0]", "[0–2, 5]", "[0, 4]"])
def test_citation_range_starting_at_zero_is_removed_like_any_other(citation: str) -> None:
    """Sıfırla başlayan aralık da siliniyor; aralık hesabı sıfırda hata vermez."""
    assert strip_citations(f"Bel 74,0 {citation} olur.") == "Bel 74,0  olur."


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("Bel 74,0 [1].", "Bel 74,0 ."),
        ("Bel [1][2] ve [3, 4] ile [5-7; 9].", "Bel  ve  ile ."),
        ("Bel [ 1 ] ve [1,] ile [a1] kalır [].", "Bel [ 1 ] ve [1,] ile [a1] kalır []."),
        ("İç içe [[1,2]3] ve [1[2-3]].", "İç içe [3] ve [1]."),
        ("Aralık [3–1] ve [2 ; 4 - 6].", "Aralık  ve ."),
        ("Ölçü [12,5] mm", "Ölçü  mm"),  # köşeli ayraçtaki sayı listesi atıf sayılır (eskiden de)
    ],
)
def test_citations_are_removed_in_one_pass_as_before(text: str, expected: str) -> None:
    """Tur 5: atıfı önce tek tek açan ara adım silindi; çıktı aynı kalır."""
    assert strip_citations(text) == expected


def test_non_breaking_hyphen_needs_no_table_entry() -> None:
    """Tur 5: U+2011 tablodan çıktı; NFKC onu U+2010'a, tablo da kısa tireye indirir."""
    assert canon_chars("PNT\u20111162 \u20115") == canon_chars("PNT\u20101162 \u20105")
    assert canon_chars("PNT\u20111162 \u20115") == "PNT-1162 -5"


# --- Karma kesir tek değerdir (kararlar 0056) ---


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("XS: 24 | SM: 24 1/2", {"24", "24 1/2"}),
        ("MD: 14  3/4", {"14 3/4"}),  # boşluk sayısı yazım farkıdır
        ("MD: 14 ¾", {"14 3/4"}),
        ("Tol (-): -1 1/4", {"-1 1/4"}),  # eksi işareti değerin parçası
        ("13 3/4-14 3/4", {"13 3/4", "14 3/4"}),  # aralık çizgisi işaret değildir
        ("Tol: 3/8", {"3", "8"}),  # yalın kesir eskisi gibi okunur
        ("Rev 3 12/2026", {"3", "12", "2026"}),  # paydası iki haneden uzun: tarih, kesir değil
        ("1,5 1/2", {"1.5", "1", "2"}),  # ondalık sayı karma kesrin tam kısmı olmaz
        ("14 3/4,5", {"14", "3", "4.5"}),
        ("Adet 24\n1/2 inç", {"24", "1", "2"}),  # satır sonu karma kesri bölmez mi: böler
    ],
)
def test_mixed_fraction_is_read_as_one_value(text: str, expected: set[str]) -> None:
    assert numbers_in(text) == expected


def test_mixed_fraction_carries_its_unit_whole() -> None:
    assert measures_in("Boy 24 1/2 cm", "tr") == {("24 1/2", "cm")}


def test_mixed_fraction_parts_split_only_mixed_values() -> None:
    assert mixed_parts({"24 1/2", "-1 1/4", "25", "3.5"}) == {
        "24",
        "1",
        "2",
        "-1",
        "4",
        "25",
        "3.5",
    }


@pytest.mark.parametrize("text", ["4 1/2", "1/4 1/2 3/4"])
def test_fraction_denominator_is_not_the_whole_part_of_the_next_fraction(text: str) -> None:
    assert ("4 1/2" in numbers_in(text)) is (text == "4 1/2")

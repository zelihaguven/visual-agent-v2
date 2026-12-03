import pytest

from visual_agent.verification.text import (
    canon_chars,
    identifiers_in,
    is_grounded,
    normalize,
    numbers_in,
    prefixed_codes_in,
    turkish_lower,
    turkish_tens,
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

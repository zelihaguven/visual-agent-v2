from evals.b2_puan import Item, PageChunk, parse_set, row_matches, score_item

ROW = "Dim: RS005 | Description: Front Rise | XS: 11 1/2 | MD: 12 1/4 | XL: 13 | XXL: 13 3/8"


def item(
    value: str, column: str = "MD", group: str = "hedef", row: str = "RS005 Front Rise"
) -> Item:
    return Item("B2-X-01", "6026417-x.pdf", 11, row, column, value, group)


def chunk(text: str, uncertain: tuple[str, ...] = ()) -> PageChunk:
    return PageChunk("d:1", text, uncertain)


def test_value_under_its_column_is_correct_or_hidden() -> None:
    assert score_item(item("12 1/4"), [chunk(ROW)]).category == "doğru"
    assert score_item(item("12 1/4"), [chunk(ROW, ("1/4",))]).category == "gizli"


def test_a_short_size_header_does_not_match_a_longer_one() -> None:
    assert score_item(item("13", "XL"), [chunk(ROW)]).category == "doğru"


def test_value_under_another_column_is_wrong_unless_indistinguishable() -> None:
    same = [chunk("Dim: IO055 | Description: Inseam | MD: 7 | LG: 7")]
    assert score_item(item("7", "MD", "ayırt edilemez", "IO055 Inseam"), same).category == "doğru"
    assert score_item(item("7", "MD", "hedef", "IO055 Inseam"), same).category == "yanlış"


def test_another_value_under_the_right_column_is_a_conflict() -> None:
    result = score_item(item("13", "MD"), [chunk(ROW)])
    assert (result.category, result.detail) == ("yanlış", "çelişen")


def test_headerless_row_is_not_found() -> None:
    result = score_item(item("12 1/4"), [chunk("RS005 | Front Rise | 11 1/2 | 12 1/4")])
    assert (result.category, result.detail) == ("bulunamadı", "başlıksız")


def test_row_label_must_end_at_a_cell_boundary() -> None:
    assert row_matches("Coverage | Level 0: N/A", "X > Coverage")
    assert not row_matches("Coverage (Per Style) | Level 0: N/A", "X > Coverage")


def test_guard_value_must_not_become_a_header() -> None:
    guard = item("Prototype 1", "(etiket–değer)", "koruma", "Supplier Request Round")
    assert score_item(guard, [chunk("Supplier Request Round | Prototype 1")]).category == "temiz"
    assert score_item(guard, [chunk("Waist | Prototype 1: 30")]).category == "ihlal"


def test_set_rows_are_parsed_with_escaped_pipes() -> None:
    text = "| B2-B-01 | Bold.pdf | 6 | şekil | A > WOMEN \\| KIDS | toplam | 56mm | şekil |  |"
    [parsed] = parse_set(text)
    assert (parsed.row, parsed.value, parsed.group) == ("A > WOMEN \\| KIDS", "56mm", "şekil")

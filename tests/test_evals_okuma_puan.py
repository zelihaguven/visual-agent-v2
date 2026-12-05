"""313 değer puanlayıcısı: sahte parçalarla sınıflar, tablo biçimleri, taban farkı, belge eşleme."""

import json
import sqlite3
from pathlib import Path

import pytest

from evals import okuma_puan
from evals.b2_puan import PageChunk
from evals.okuma_puan import Scored, Value, changes, classify, parse_values

SET_1 = """# Doğru cevap tablosu

## Ölçüt (ölçümden önce yazıldı, sonra değişmez)
| QM-0-0 | 0 | M | ölçüt satırı değer değildir | yok |

## Quality Manual (4a484fff…)
| Kimlik | S. | Tür | Etiket | Doğru değer |
|---|---|---|---|---|
| QM-7-1 | 7 | M | PTH yılda en az | five times a year |
| QM-7-2 | 7 | M | azaltma eşiği | 92% or higher, two consecutive quarters |
| QM-7-3 | 7 | M | okunmayan | six month |
"""
SET_2 = """# İkinci set

## Föy 6026412 (119bde3c…), UA W Challenger Train Pant
| Kimlik | S. | Tür | Etiket | Doğru değer |
|---|---|---|---|---|
| F2-1-4 | 1 | Y | Material Description | Jersey- 28gg \\| Wicking |
| F2-1-5 | 1 | Y | Size Range / Actual Sizes | XS-XXL(4) / XS-XXL |
"""


def _db(tmp_path: Path, chunks: list[dict[str, object]]) -> Path:
    path = tmp_path / "va.db"
    connection = sqlite3.connect(path)
    connection.executescript(
        "create table documents (doc_id text, filename text, status text);"
        "create table chunks (chunk_id text, doc_id text, position integer, payload text);"
    )
    connection.executemany(
        "insert into documents values (?, ?, 'ready')",
        [
            ("qm", "Quality Manual - v8.3.pdf"),
            ("other", "Apparel_and_Equipment_Quality_Manual (1).pdf"),
            ("f2", "6026412-SS28-6026412-US-T.pdf"),
        ],
    )
    connection.executemany(
        "insert into chunks values (?, ?, ?, ?)",
        [(c["chunk_id"], c["doc_id"], n, json.dumps(c)) for n, c in enumerate(chunks)],
    )
    connection.commit()
    connection.close()
    return path


def _chunk(chunk_id: str, doc_id: str, page: int, text: str, *uncertain: str) -> dict[str, object]:
    return {
        "chunk_id": chunk_id,
        "doc_id": doc_id,
        "text": text,
        "location": {"page": page},
        "ocr_uncertain": list(uncertain),
    }


def test_both_table_formats_are_parsed_with_their_documents() -> None:
    values = parse_values(SET_1, "set 1") + parse_values(SET_2, "set 2")

    assert [(v.key, v.document, v.page) for v in values] == [
        ("QM-7-1", "Quality Manual", 7),
        ("QM-7-2", "Quality Manual", 7),
        ("QM-7-3", "Quality Manual", 7),
        ("F2-1-4", "Föy 6026412", 1),
        ("F2-1-5", "Föy 6026412", 1),
    ]
    assert values[3].value == "Jersey- 28gg \\| Wicking"


@pytest.mark.parametrize(
    ("text", "uncertain", "category"),
    [
        ("PTH must be audited five times a year.", (), "gösterilen"),
        ("PTH must be audited five times a year.", ("five",), "gizli"),
        ("PTH must be audited every year.", (), "okunamayan"),
    ],
    ids=["gosterilen", "gizli", "okunamayan"],
)
def test_three_classes(text: str, uncertain: tuple[str, ...], category: str) -> None:
    value = Value("QM-7-1", "set 1", "Quality Manual", 7, "PTH", "five times a year")

    assert classify(value, [PageChunk("c1", text, uncertain)]).category == category


def test_value_shown_unhidden_in_another_chunk_counts_as_shown() -> None:
    """Etiket bağı ayrılmaz: değer sayfanın bir parçasında işaretsizse gösterilen sayılır."""
    value = Value("QM-16-5", "set 1", "Quality Manual", 16, "Score", "Score 5")
    chunks = [PageChunk("a", "OQL | Score: 5", ("5",)), PageChunk("b", "SQL | Score: 5", ())]

    assert classify(value, chunks).category == "gösterilen"


@pytest.mark.parametrize(
    ("value", "text"),
    [
        (
            "92% or higher, two consecutive quarters",
            "received 92%or higher, for two consecutive quarters",
        ),
        ("8mm -> 9mm", "2 NEEDLE DISTANCE | 8mm \\rightarrow 9mm | 10mm"),
        (">>$5000.00", "Red: >>$5,000.00"),
        ("10%", "PTH audit scores - 10%o CFA inspections"),
        ("XS-XXL(4) / XS-XXL", "Size Range: XS-XXL(4) | Actual Sizes: XS-XXL"),
    ],
    ids=["virgul-parcalari", "ok", "binlik", "yapisik-madde", "egik-cizgi-parcalari"],
)
def test_spelling_differences_are_not_counted(value: str, text: str) -> None:
    item = Value("X-1-1", "set 1", "Quality Manual", 1, "etiket", value)

    assert classify(item, [PageChunk("c", text, ())]).category == "gösterilen"


@pytest.mark.parametrize("text", ["Width: 124 | Length: 2.24", "Width: 24.5", "Width: 24,5"])
def test_number_is_not_found_inside_a_longer_number(text: str) -> None:
    item = Value("X-1-1", "set 1", "Quality Manual", 1, "etiket", "24")

    assert classify(item, [PageChunk("c", text, ())]).category == "okunamayan"


def test_documents_are_matched_by_number_or_title_prefix(tmp_path: Path) -> None:
    db = _db(tmp_path, [])
    connection = sqlite3.connect(db)

    assert okuma_puan.document_ids(connection, "Quality Manual") == ["qm"]
    assert okuma_puan.document_ids(connection, "Föy 6026412") == ["f2"]
    assert okuma_puan.document_ids(connection, "Föy 6099999") == []


def test_changes_against_the_base_are_listed() -> None:
    base = [Scored("A", "set 1", "QM", "gizli"), Scored("B", "set 1", "QM", "gösterilen")]
    now = [Scored("A", "set 1", "QM", "gösterilen"), Scored("B", "set 1", "QM", "gösterilen")]

    assert changes(now, base) == [{"kimlik": "A", "önce": "gizli", "sonra": "gösterilen"}]


def test_cli_writes_report_and_base_changes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    (tmp_path / "s1.md").write_text(SET_1, encoding="utf-8")
    (tmp_path / "s2.md").write_text(SET_2, encoding="utf-8")
    monkeypatch.setattr(
        okuma_puan, "SETS", (("set 1", tmp_path / "s1.md"), ("set 2", tmp_path / "s2.md"))
    )
    chunks = [
        _chunk(
            "qm:1", "qm", 7, "audited five times a year; 92% or higher, two consecutive quarters"
        ),
        _chunk("f2:1", "f2", 1, "Size Range: XS-XXL(4) | Actual Sizes: XS-XXL", "XS-XXL"),
    ]
    db = _db(tmp_path, chunks)
    base = tmp_path / "taban.json"

    assert okuma_puan.main(["--db", str(db), "--cikti", str(base)]) == 0
    report = json.loads(base.read_text(encoding="utf-8"))
    assert report["ozet"]["set 1"]["toplam"] == {"gösterilen": 2, "gizli": 0, "okunamayan": 1}
    assert report["ozet"]["set 2"]["toplam"] == {"gösterilen": 0, "gizli": 1, "okunamayan": 1}

    report["maddeler"][0]["category"] = "okunamayan"
    base.write_text(json.dumps(report), encoding="utf-8")
    assert okuma_puan.main(["--db", str(db), "--taban", str(base)]) == 0
    assert "değişen: QM-7-1 okunamayan → gösterilen" in capsys.readouterr().out


def test_same_data_twice_gives_no_changes(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Tutarlılık (yeni R2): aynı veriyle iki koşunun `--taban` farkı 0 madde."""
    (tmp_path / "s1.md").write_text(SET_1, encoding="utf-8")
    (tmp_path / "s2.md").write_text(SET_2, encoding="utf-8")
    monkeypatch.setattr(
        okuma_puan, "SETS", (("set 1", tmp_path / "s1.md"), ("set 2", tmp_path / "s2.md"))
    )
    chunks = [
        _chunk("qm:1", "qm", 7, "audited five times a year", "five"),
        _chunk("f2:1", "f2", 1, "Size Range: XS-XXL(4) | Actual Sizes: XS-XXL"),
    ]
    db = _db(tmp_path, chunks)
    first, second = tmp_path / "bir.json", tmp_path / "iki.json"

    okuma_puan.main(["--db", str(db), "--cikti", str(first)])
    okuma_puan.main(["--db", str(db), "--cikti", str(second), "--taban", str(first)])

    assert json.loads(second.read_text(encoding="utf-8"))["degisen"] == []


@pytest.mark.parametrize(
    ("value", "text", "uncertain", "category"),
    [
        ("<=2.5% (Green)", "Defect Rate | <=2.5% | 2.51-3.99%", (), "gösterilen"),
        ("72mm, all adults", "Bold Pro 72mm for all adults", ("72mm",), "gizli"),
        (">>$5000.00", "Red: >>$5,000.00", (">>$5,000.00",), "gizli"),
        ("8mm -> 9mm", "8mm → 9mm", ("8mm→9mm",), "gizli"),
        # Parçanın sonundaki not da düşer; notsuz parçalar sayfada.
        ("Grain, Selvage (iki kenarda)", "Grain\nStraight\nSelvage\nSelvage", (), "gösterilen"),
        ('1/4" 2N 401 (üst ve alt), 514', '1/4" 2N 401\n514', (), "gösterilen"),
        # Not düşünce yalnız sayı kalan parça denenmez.
        ("401 (On-Field), 201 (IOF)", "Group 401 (OnField) or 201 (IOF)", (), "okunamayan"),
        # Rakamlı not değerin kendisi: düşmez.
        ("MEN / YOUTH (56mm)", "MEN\nYOUTH", (), "okunamayan"),
    ],
    ids=[
        "sondaki-not",
        "bilesik-parca-gizli",
        "binlik-isaret",
        "ok-isaret",
        "parca-notu",
        "parca-notu-ortada",
        "parca-notu-sayi",
        "parca-notu-rakamli",
    ],
)
def test_note_parts_and_marks(
    value: str, text: str, uncertain: tuple[str, ...], category: str
) -> None:
    item = Value("X-1-1", "set 1", "Quality Manual", 1, "etiket", value)

    assert classify(item, [PageChunk("c", text, uncertain)]).category == category


def test_missing_document_is_reported(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    (tmp_path / "s.md").write_text(SET_1.replace("Quality Manual (", "Kayıp Kılavuz ("), "utf-8")
    monkeypatch.setattr(okuma_puan, "SETS", (("set 1", tmp_path / "s.md"),))

    assert okuma_puan.main(["--db", str(_db(tmp_path, []))]) == 0
    assert "belge bulunamadı: Kayıp Kılavuz" in capsys.readouterr().err

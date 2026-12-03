"""Okuma setinin 313 değerini (`evals/okuma_planlari_dogru_cevaplar.md` ve `_2.md`) işlenmiş
parçalara karşı puanlar; bulut ya da model çağrısı yok.

Her değer, belgenin o sayfasındaki parçalarda aranır ve üç sınıftan birine girer:
- **gösterilen**: değer bir parçada var ve o parçada belirsiz işaretli değil;
- **gizli**: değer var ama bulunduğu her parçada belirsiz işaretli (cevapta gösterilmez);
- **okunamayan**: değer o sayfanın parçalarında yok.

**Sınır:** değerin doğru etikete bağlı olup olmadığını (29 Kasım puanlamasının "yanlış gösterilen"
sınıfı) bu araç ayıramaz: tabloların Etiket sütunu serbest metindir ("PTH yılda en az"), parçadaki
sütun ya da satır adıyla eşlenemez. Etiket bağı B2 setinin işidir (`evals/b2_puan.py`). Bu yüzden
"gösterilen" doğru ve yanlış gösterileni, "gizli" gizlenen doğru ve yanlışı birlikte sayar.

Değer, birden çok parçadan oluşuyorsa (" / ", "; ", ", " ya da " + " ile ayrılmış, ör. "XS-XXL(4) /
XS-XXL", "72mm, all adults") ve bütün hâliyle bulunamazsa, parçalarının hepsi sayfada aranır.
Sondaki açıklama notu ("… (Green)") bütün hâliyle bulunamazsa düşürülerek denenir. Yazım farkı
sayılmaz (`_plain`): iki nokta ve tırnak boşluk sayılır ("Score 5" = "Score: 5"), ok yazımları
("->", "\rightarrow", "→") ve binlik ayracı ("5,000.00" = "5000.00") eşitlenir; noktalamayla biten
değerin ardına yapışmış harf (madde işareti, "10%o") sınır sayılır. Yazım eşitleme, belge eşleme ve
belirsiz işaret denetimi `b2_puan`'dan gelir. Belge, tablonun üstündeki başlıktan eşlenir: başlıkta
model numarası varsa adı o numarayla başlayan belge ("Föy 6013448"), yoksa adı başlıkla başlayan
belge ("Quality Manual" → "Quality Manual - v8.3.pdf").

`--karsilastir docs/okuma-planlari.md`: 29 Kasım elle puanlamasıyla ("Mac sonuçları" tablosu,
"Set N, Mac, E" satırları) set toplamlarıyla karşılaştırır; madde düzeyinde elle karar repoda
yoktur. Doğru ve yanlış gösterilen → gösterilen, gizlenen doğru ve yanlış → gizli. Her sınıfın
setteki payı elle puanlamanınkinden en çok 3 yüzde puan farklı olabilir; değilse çıkış kodu 1.

Kullanım:
    uv run --no-sync python -m evals.okuma_puan --cikti okuma-taban.json
    uv run --no-sync python -m evals.okuma_puan --cikti okuma-yeni.json --taban okuma-taban.json
    uv run --no-sync python -m evals.okuma_puan --db <eski.db> --karsilastir docs/okuma-planlari.md
"""

import argparse
import json
import re
import sqlite3
import sys
from collections import Counter
from collections.abc import Sequence
from dataclasses import asdict, dataclass, field
from pathlib import Path

from evals.b2_puan import _CELL_SPLIT, PageChunk, _document_ids, hidden, norm, page_chunks

SETS = (
    ("set 1", Path("evals/okuma_planlari_dogru_cevaplar.md")),
    ("set 2", Path("evals/okuma_planlari_dogru_cevaplar_2.md")),
)
DB_PATH = Path("data/visual_agent.db")
CLASSES = ("gösterilen", "gizli", "okunamayan")
TOLERANCE_POINTS = 3.0
_KEY = re.compile(r"^[A-Z0-9]+-\d+-\d+$")
_MODEL_NUMBER = re.compile(r"\b(\d{5,})\b")
_PARTS = re.compile(r"\s+/\s+|;\s+|,\s+|\s+\+\s+")
_TRAILING_NOTE = re.compile(r"\s*\([^()]*\)\s*$")
_MANUAL_ROW = re.compile(r"^\|\s*Set (\d+), Mac, E\s*\|")


@dataclass(frozen=True)
class Value:
    key: str
    set_name: str
    document: str
    page: int
    label: str
    value: str


@dataclass
class Scored:
    key: str
    set_name: str
    document: str
    category: str
    chunks: list[str] = field(default_factory=list)


def parse_values(text: str, set_name: str) -> list[Value]:
    """Tablo satırları (Kimlik, S., Tür, Etiket, Doğru değer); belge, üstteki "## " başlığından."""
    values: list[Value] = []
    document: str | None = None
    for line in text.splitlines():
        if line.startswith("## "):
            title = line[3:].split(" (", 1)[0].strip()
            document = None if title.startswith("Ölçüt") else title
            continue
        if document is None or not line.startswith("| "):
            continue
        cells = [cell.strip() for cell in _CELL_SPLIT.split(line.strip())[1:-1]]
        if len(cells) < 5 or not _KEY.match(cells[0]):
            continue
        key, page, _kind, label, value = cells[:5]
        values.append(Value(key, set_name, document, int(page), label, value))
    return values


def document_ids(connection: sqlite3.Connection, title: str) -> list[str]:
    number = _MODEL_NUMBER.search(title)
    if number:
        return _document_ids(connection, f"{number.group(1)}-")
    rows = connection.execute("SELECT doc_id, filename FROM documents WHERE status = 'ready'")
    return [doc for doc, filename in rows if filename.startswith(title)]


_ARROWS = re.compile(r"\s*(?:->|\\rightarrow|→|\$\s*\\to\s*\$|\\to)\s*")
_THOUSANDS = re.compile(r"(?<=\d),(?=\d{3}\b)")
_LOOSE = re.compile(r"[:\"“”'’]")


def _plain(text: str) -> str:
    """b2 eşitlemesi ve yazım farkları: oklar, binlik ayracı, iki nokta ve tırnaklar."""
    text = _ARROWS.sub(" → ", text)
    return norm(_LOOSE.sub(" ", _THOUSANDS.sub("", text)))


def _pattern(text: str) -> re.Pattern[str] | None:
    wanted = _plain(text)
    if not wanted:
        return None
    start = r"(?<![\w.])" if wanted[0].isalnum() else ""
    end = r"(?!\w)" if wanted[-1].isalnum() else ""
    return re.compile(rf"{start}{re.escape(wanted)}{end}")


def _holders(text: str, chunks: Sequence[PageChunk]) -> list[PageChunk]:
    pattern = _pattern(text)
    return [chunk for chunk in chunks if pattern and pattern.search(_plain(chunk.text))]


def _readings(value: str) -> list[list[str]]:
    """Değerin aranacak okumaları, sırayla: bütün hâli, notsuz hâli, parçaları."""
    readings = [[value]]
    without_note = _TRAILING_NOTE.sub("", value)
    if without_note.strip() and without_note != value:
        readings.append([without_note])
    parts = [part for part in _PARTS.split(value) if part.strip()]
    if len(parts) > 1:
        readings.append(parts)
    return readings


def classify(value: Value, chunks: Sequence[PageChunk]) -> Scored:
    for reading in _readings(value.value):
        holders = [_holders(part, chunks) for part in reading]
        if not all(holders):
            continue
        shown = all(
            any(not hidden(part, chunk.uncertain) for chunk in found)
            for part, found in zip(reading, holders, strict=True)
        )
        ids = sorted({chunk.chunk_id for found in holders for chunk in found})
        category = "gösterilen" if shown else "gizli"
        return Scored(value.key, value.set_name, value.document, category, ids)
    return Scored(value.key, value.set_name, value.document, "okunamayan")


def score(values: Sequence[Value], connection: sqlite3.Connection) -> list[Scored]:
    results = []
    for value in values:
        ids = document_ids(connection, value.document)
        chunks = page_chunks(connection, ids, value.page) if ids else []
        results.append(classify(value, chunks))
    return results


def summary(results: Sequence[Scored]) -> dict[str, dict[str, dict[str, int]]]:
    """{set: {belge ya da "toplam": {sınıf: sayı}}}."""
    table: dict[str, dict[str, Counter[str]]] = {}
    for result in results:
        table.setdefault(result.set_name, {}).setdefault(result.document, Counter())[
            result.category
        ] += 1
    for documents in table.values():
        documents["toplam"] = sum(documents.values(), Counter())
    return {
        set_name: {doc: {c: counts[c] for c in CLASSES} for doc, counts in documents.items()}
        for set_name, documents in table.items()
    }


def changes(results: Sequence[Scored], base: Sequence[Scored]) -> list[dict[str, str]]:
    before = {result.key: result.category for result in base}
    return [
        {"kimlik": r.key, "önce": before.get(r.key, "yok"), "sonra": r.category}
        for r in results
        if before.get(r.key) != r.category
    ]


def manual_totals(text: str) -> dict[str, dict[str, int]]:
    """29 Kasım elle puanlaması: "Set N, Mac, E" satırları → üç sınıf."""
    totals = {}
    for line in text.splitlines():
        match = _MANUAL_ROW.match(line)
        if not match:
            continue
        cells = [cell.strip(" *") for cell in line.strip().strip("|").split("|")][1:6]
        right, wrong, hidden_right, hidden_wrong, unread = (int(cell) for cell in cells)
        totals[f"set {match.group(1)}"] = {
            "gösterilen": right + wrong,
            "gizli": hidden_right + hidden_wrong,
            "okunamayan": unread,
        }
    return totals


def compare(
    computed: dict[str, dict[str, dict[str, int]]], manual: dict[str, dict[str, int]]
) -> tuple[bool, list[str]]:
    """Her sınıfın setteki payı (yüzde) elle puanlamanınkinden en çok TOLERANCE_POINTS farklı."""
    lines, ok = [], bool(manual)
    for set_name, expected in manual.items():
        actual = computed.get(set_name, {}).get("toplam", dict.fromkeys(CLASSES, 0))
        size = sum(expected.values())
        for name in CLASSES:
            gap = 100 * (actual[name] - expected[name]) / size
            fits = abs(gap) <= TOLERANCE_POINTS
            ok = ok and fits
            lines.append(
                f"{set_name} {name}: elle {expected[name]}, araç {actual[name]}, "
                f"fark {gap:+.1f} puan {'tutuyor' if fits else 'TUTMUYOR'}"
            )
    return ok, lines


def _load(path: Path) -> list[Scored]:
    return [Scored(**entry) for entry in json.loads(path.read_text(encoding="utf-8"))["maddeler"]]


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").split("\n")[0])
    parser.add_argument("--db", type=Path, default=DB_PATH)
    parser.add_argument("--cikti", type=Path)
    parser.add_argument("--taban", type=Path)
    parser.add_argument("--karsilastir", type=Path)
    args = parser.parse_args(argv)
    values = [v for name, path in SETS for v in parse_values(path.read_text("utf-8"), name)]
    connection = sqlite3.connect(f"file:{args.db}?mode=ro", uri=True)
    try:
        results = score(values, connection)
    finally:
        connection.close()
    table = summary(results)
    report: dict[str, object] = {"ozet": table, "maddeler": [asdict(r) for r in results]}
    if args.taban:
        report["degisen"] = changes(results, _load(args.taban))
    if args.cikti:
        args.cikti.write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    for set_name, documents in table.items():
        for document, counts in documents.items():
            print(f"{set_name} {document:20} " + ", ".join(f"{c} {counts[c]}" for c in CLASSES))
    for change in report.get("degisen", []):  # type: ignore[attr-defined]
        print(f"  değişen: {change['kimlik']} {change['önce']} → {change['sonra']}")
    if not args.karsilastir:
        return 0
    ok, lines = compare(table, manual_totals(args.karsilastir.read_text(encoding="utf-8")))
    print("\n".join(lines))
    print("uyum: tutuyor" if ok else "uyum: TUTMUYOR")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())

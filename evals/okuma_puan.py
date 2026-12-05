"""Okuma setinin 313 değerini (`evals/okuma_planlari_dogru_cevaplar.md` ve `_2.md`) işlenmiş
parçalara karşı puanlar; bulut ya da model çağrısı yok.

Her değer, belgenin o sayfasındaki parçalarda aranır ve üç sınıftan birine girer:
- **gösterilen**: değer bir parçada var ve o parçada belirsiz işaretli değil;
- **gizli**: değer var ama bulunduğu her parçada belirsiz işaretli (cevapta gösterilmez);
- **okunamayan**: değer o sayfanın parçalarında yok.

Araç iki veri durumunu karşılaştırmak içindir (`--taban`: madde madde açılan ve gizlenen); 29
Kasım elle puanlamasının toplamlarını vermez (ürün sahibi kararı, 2026-12-04; kararlar ve
docs/okuma-planlari.md).

**Sınırlar:** etiket bağını ölçmez (29 Kasım puanlamasının "yanlış gösterilen" sınıfı): tabloların
Etiket sütunu serbest metindir ("PTH yılda en az"), parçadaki sütun ya da satır adıyla eşlenemez;
etiket bağı B2 setinin işidir (`evals/b2_puan.py`). Bir değer sayfada başka bir satırda işaretsiz
geçiyorsa "gösterilen" sayılır, kendi satırında gizli olsa bile. "Gösterilen" doğru ve yanlış
gösterileni, "gizli" gizlenen doğru ve yanlışı birlikte sayar.

Değer, birden çok parçadan oluşuyorsa (" / ", "; ", ", " ya da " + " ile ayrılmış, ör. "XS-XXL(4) /
XS-XXL", "72mm, all adults") ve bütün hâliyle bulunamazsa, parçalarının hepsi sayfada aranır.
Sondaki açıklama notu ("… (Green)") bütün hâliyle bulunamazsa düşürülerek denenir; parçaların
sonundaki rakamsız not da en son düşürülerek denenir ("Selvage (iki kenarda)"; "(56mm)", "(4)"
düşmez); not düşünce yalnız sayı kalan parça varsa denenmez. Şu yazım farkları
sayılmaz (`_plain`; başka yazım farkları, ör. LaTeX üst simge "9 ^{th}", sayılır): iki nokta ve
tırnak boşluk sayılır ("Score 5" = "Score: 5"), ok yazımları ("->", "\\rightarrow", "→") ve binlik
ayracı ("5,000.00" = "5000.00") eşitlenir; noktalamayla biten değerin ardına yapışmış harf (madde
işareti, "10%o") sınır sayılır; sayı daha uzun bir sayının içinde ("24", "124" ya da "24.5" içinde)
aranmaz. Belirsiz işaret de aynı eşitlemeyle denetlenir. Yazım eşitleme, belge eşleme ve belirsiz
işaret denetimi `b2_puan`'dan gelir. Belge, tablonun üstündeki başlıktan eşlenir: başlıkta model
numarası varsa adı o numarayla başlayan belge ("Föy 6013448"), yoksa adı başlıkla başlayan belge
("Quality Manual" → "Quality Manual - v8.3.pdf").

Kullanım:
    uv run --no-sync python -m evals.okuma_puan --cikti okuma-taban.json
    uv run --no-sync python -m evals.okuma_puan --cikti okuma-yeni.json --taban okuma-taban.json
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

# b2_puan değiştirilemez ve kopyalanmaz: özel adları da buradan alınır (ürün sahibi, 2026-12-04).
from evals.b2_puan import (
    _CELL_SPLIT,
    _TRAILING_NOTE,
    PageChunk,
    _document_ids,
    hidden,
    norm,
    page_chunks,
)

SETS = (
    ("set 1", Path("evals/okuma_planlari_dogru_cevaplar.md")),
    ("set 2", Path("evals/okuma_planlari_dogru_cevaplar_2.md")),
)
DB_PATH = Path("data/visual_agent.db")
CLASSES = ("gösterilen", "gizli", "okunamayan")
_KEY = re.compile(r"^[A-Z0-9]+-\d+-\d+$")
_MODEL_NUMBER = re.compile(r"\b(\d{5,})\b")
_PARTS = re.compile(r"\s+/\s+|;\s+|,\s+|\s+\+\s+")
_DIGIT = re.compile(r"\d")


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
    end = r"(?!\w|[.,]\d)" if wanted[-1].isalnum() else ""
    return re.compile(rf"{start}{re.escape(wanted)}{end}")


def _holders(text: str, chunks: Sequence[PageChunk]) -> list[PageChunk]:
    pattern = _pattern(text)
    return [chunk for chunk in chunks if pattern and pattern.search(_plain(chunk.text))]


def _readings(value: str) -> list[list[str]]:
    """Değerin aranacak okumaları, sırayla: bütün hâli, notsuz hâli, parçaları, notsuz parçaları."""
    readings = [[value]]
    without_note = _TRAILING_NOTE.sub("", value)
    if without_note.strip() and without_note != value:
        readings.append([without_note])
    parts = [part for part in _PARTS.split(value) if part.strip()]
    if len(parts) > 1:
        readings.append(parts)
        # Yalnız rakamsız not düşer ("(56mm)", "(4)", "(K1)" değerin kendisi); not düşünce yalnız
        # sayı kalan parça varsa denenmez: not sayının ne olduğunu söyler ("401 (On-Field)").
        bare = [_bare(part) for part in parts]
        cut = [part for part, whole in zip(bare, parts, strict=True) if part != whole]
        if cut and all(any(ch.isalpha() for ch in part) for part in cut):
            readings.append(bare)
    return readings


def _bare(part: str) -> str:
    note = _TRAILING_NOTE.search(part)
    if note is None or _DIGIT.search(note.group(0)):
        return part
    return part[: note.start()] or part


def _hidden(part: str, uncertain: Sequence[str]) -> bool:
    """Belirsiz işaret, aramayla aynı eşitlemeyle de denetlenir ("5,000.00" = "5000.00")."""
    return hidden(part, uncertain) or hidden(_plain(part), [_plain(token) for token in uncertain])


def classify(value: Value, chunks: Sequence[PageChunk]) -> Scored:
    for reading in _readings(value.value):
        holders = [_holders(part, chunks) for part in reading]
        if not all(holders):
            continue
        shown = all(
            any(not _hidden(part, chunk.uncertain) for chunk in found)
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
        if not ids:
            print(f"belge bulunamadı: {value.document} ({value.key})", file=sys.stderr)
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


def _load(path: Path) -> list[Scored]:
    return [Scored(**entry) for entry in json.loads(path.read_text(encoding="utf-8"))["maddeler"]]


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").split("\n")[0])
    parser.add_argument("--db", type=Path, default=DB_PATH)
    parser.add_argument("--cikti", type=Path)
    parser.add_argument("--taban", type=Path)
    args = parser.parse_args(argv)
    values = [v for name, path in SETS for v in parse_values(path.read_text("utf-8"), name)]
    connection = sqlite3.connect(f"file:{args.db}?mode=ro", uri=True)
    try:
        results = score(values, connection)
    finally:
        connection.close()
    table = summary(results)
    report: dict[str, object] = {"ozet": table, "maddeler": [asdict(r) for r in results]}
    changed = changes(results, _load(args.taban)) if args.taban else []
    if args.taban:
        report["degisen"] = changed
    if args.cikti:
        args.cikti.write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    for set_name, documents in table.items():
        for document, counts in documents.items():
            print(f"{set_name} {document:20} " + ", ".join(f"{c} {counts[c]}" for c in CLASSES))
    for change in changed:
        print(f"  değişen: {change['kimlik']} {change['önce']} → {change['sonra']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

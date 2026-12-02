"""B2 doğru cevap setini işlenmiş parçalara karşı puanlar (bulut ya da model çağrısı yok).

Set (`data/gercek-belgeler/b2-dogru-cevaplar.md`) gerçek belge içeriği taşır; repoya girmez.
Bu araç ve ölçütleri kural değişikliğinden önce sabitlendi (2026-12-02); ölçüm sırasında
değiştirilmez.

Her madde, belgenin o sayfasındaki parçalarda aranır:
- **doğru**: satırın parçasında, sütun yolunun bütün parçalarını taşıyan başlığın altında değer
  birebir var ve belirsiz işaretli değil.
- **gizli**: aynısı, ama değer belirsiz işaretli (cevapta gösterilmez).
- **yanlış**: satırın parçasında değer başka bir sütunun başlığı altında (başlık sütun yolunun
  son parçasını taşımıyor), ya da doğru başlığın altında başka bir değer var (çelişen okuma).
  Belirsiz işaretliyse "yanlış (gizli)".
- **bulunamadı**: öbür durumlar; alt neden yazılır (eksik başlık, başlıksız, satır yok, yok).
"Ayırt edilemez" maddelerin doğru sütunu kanıt sayılmaz; yalnız yanlış sayımına girerler.
Koruma maddeleri: değer (ya da "→" ile ayrılmış parçaları; en az iki sözcük) bir hücrenin
başlığına girmişse ya da değer satır etiketinden başka bir başlığın altına bağlanmışsa ihlaldir.
Belge, adının başındaki numarayla (yoksa tam adıyla) eşleşir.

Kullanım:
    uv run --no-sync python -m evals.b2_puan --cikti b2-taban.json
    uv run --no-sync python -m evals.b2_puan --cikti b2-a.json --taban b2-taban.json
"""

import argparse
import json
import re
import sqlite3
import sys
import unicodedata
from collections import Counter
from collections.abc import Iterable, Sequence
from dataclasses import asdict, dataclass, field
from pathlib import Path

SET_PATH = Path("data/gercek-belgeler/b2-dogru-cevaplar.md")
DB_PATH = Path("data/visual_agent.db")

GROUPS = ("hedef", "ayırt edilemez", "şekil", "koruma", "gerileme")
SHOWN = ("doğru", "yanlış")
_CELL_SPLIT = re.compile(r"(?<!\\)\|")
_DASHES = str.maketrans({c: "-" for c in "–—−‐‑"})
_SPACED_MARK = re.compile(r"\s*([-/%])\s*")
_TRAILING_NOTE = re.compile(r"\s*\([^()]*\)\s*$")
_LEADING_NUMBER = re.compile(r"^(\d+)-")


@dataclass(frozen=True)
class Item:
    key: str
    document: str
    page: int
    row: str
    column: str
    value: str
    group: str


@dataclass
class Result:
    key: str
    group: str
    category: str
    detail: str = ""
    chunks: list[str] = field(default_factory=list)


def norm(text: str) -> str:
    folded = unicodedata.normalize("NFKC", text).casefold().translate(_DASHES)
    folded = folded.replace("\\|", "|")
    return re.sub(r"\s+", " ", _SPACED_MARK.sub(r"\1", folded)).strip(" .")


def parse_set(text: str) -> list[Item]:
    items = []
    for line in text.splitlines():
        if not line.startswith("| B2-"):
            continue
        cells = [cell.strip() for cell in _CELL_SPLIT.split(line.strip())[1:-1]]
        key, document, page, _table, row, column, value, group = cells[:8]
        items.append(Item(key, document, int(page), row, column, value, group))
    return items


def _row_keys(row: str) -> list[str]:
    """Satır etiketinin son parçası; parantez içindeki açıklama notu da düşürülerek denenir.
    Tamamı parantezli etiket ("(başlık hücresi notu)") satır koşulu koymaz."""
    last = row.split(" > ")[-1].strip()
    if last.startswith("(") and last.endswith(")"):
        return [""]
    keys = [norm(last)]
    stripped = _TRAILING_NOTE.sub("", last)
    if stripped and stripped != last:
        keys.append(norm(stripped))
    return keys


_SEP = "\x1f"


def _row_pattern(key: str) -> re.Pattern[str]:
    """Etiket hücre değerlerinin ardışık sözcükleri olarak aranır ve bir hücrenin sonunda biter:
    "VQA Inline Inspection Coverage", "% VQA Inline Inspection Coverage (Per Style)" satırına
    uymaz. "…" etiketin kısaltılmış yeridir."""
    pieces = []
    for piece in key.split("…"):
        words = [re.escape(word) for word in piece.split()]
        pieces.append(r"[\s\x1f]+".join(words))
    body = r".*?".join(piece for piece in pieces if piece)
    return re.compile(rf"(?:^|[\s\x1f]){body}(?=\x1f|$)")


def _row_text(chunk_text: str) -> str:
    """Hücrelerin başlıksız değerleri ve hücrelerin tamamı, hücre sınırı işaretiyle."""
    whole = chunk_text.split(" | ")
    values = [cell.rsplit(": ", 1)[-1] for cell in whole]
    return _SEP.join(norm(v) for v in [*values, *whole])


def row_matches(chunk_text: str, row: str) -> bool:
    text = _row_text(chunk_text)
    return any(key == "" or _row_pattern(key).search(text) for key in _row_keys(row))


def cells(chunk_text: str) -> list[list[tuple[str | None, str]]]:
    """Her hücrenin olası (başlık, değer) okumaları: başlık ": " ile ayrılır, başlığın kendisi
    ": " taşıyabilir ("001: Black / / White: Clear 960"); başlıksız okuma da vardır."""
    result = []
    for cell in chunk_text.split(" | "):
        readings: list[tuple[str | None, str]] = [(None, cell)]
        for match in re.finditer(r": ", cell):
            readings.append((cell[: match.start()], cell[match.end() :]))
        result.append(readings)
    return result


def _column_segments(column: str) -> list[str]:
    return [norm(part) for part in column.split(" > ") if part.strip()]


def _has_segment(head: str, segment: str) -> bool:
    """Sütun parçası başlıkta sözcük sınırıyla geçer: "xl", "xxl" ya da "3xl" başlığına uymaz."""
    return re.search(rf"(?<!\w){re.escape(segment)}(?!\w)", head) is not None


def hidden(value: str, uncertain: Iterable[str]) -> bool:
    tokens = set(norm(value).split())
    return any(norm(token) in tokens or norm(token) == norm(value) for token in uncertain)


@dataclass(frozen=True)
class PageChunk:
    chunk_id: str
    text: str
    uncertain: tuple[str, ...]


def _cell_category(
    item: Item, header: str | None, cell_value: str, uncertain: Sequence[str]
) -> str | None:
    """Satırın bir hücre okumasının bu madde için anlamı; ilgisizse None."""
    segments = _column_segments(item.column)
    same = norm(cell_value) == norm(item.value)
    if header is None:
        return "başlıksız" if same else None
    head = norm(header)
    if all(_has_segment(head, segment) for segment in segments):
        if same:
            return "gizli" if hidden(item.value, uncertain) else "doğru"
        if not cell_value.strip():
            return None
        return "çelişen (gizli)" if hidden(cell_value, uncertain) else "çelişen"
    if not same:
        return None
    if segments and not _has_segment(head, segments[-1]) and item.group != "ayırt edilemez":
        return "yanlış (gizli)" if hidden(item.value, uncertain) else "yanlış"
    return "eksik başlık"


def score_item(item: Item, chunks: Sequence[PageChunk]) -> Result:
    if item.group == "koruma":
        return _score_guard(item, chunks)
    found: dict[str, list[str]] = {}
    for chunk in chunks:
        if not row_matches(chunk.text, item.row):
            if any(norm(v) == norm(item.value) for c in cells(chunk.text) for _, v in c):
                found.setdefault("satır yok", []).append(chunk.chunk_id)
            continue
        for readings in cells(chunk.text):
            for header, cell_value in readings:
                category = _cell_category(item, header, cell_value, chunk.uncertain)
                if category is not None:
                    found.setdefault(category, []).append(chunk.chunk_id)
    return _decide(item, found)


def _decide(item: Item, found: dict[str, list[str]]) -> Result:
    wrong = [*found.get("yanlış", []), *found.get("çelişen", [])]
    if wrong:
        detail = "çelişen" if found.get("çelişen") else "yanlış sütun"
        return Result(item.key, item.group, "yanlış", detail, wrong)
    for category in ("doğru", "gizli"):
        if found.get(category):
            return Result(item.key, item.group, category, "", found[category])
    hidden_wrong = [*found.get("yanlış (gizli)", []), *found.get("çelişen (gizli)", [])]
    if hidden_wrong:
        return Result(item.key, item.group, "yanlış (gizli)", "", hidden_wrong)
    for reason in ("eksik başlık", "başlıksız", "satır yok"):
        if found.get(reason):
            return Result(item.key, item.group, "bulunamadı", reason, found[reason])
    return Result(item.key, item.group, "bulunamadı", "yok")


def _score_guard(item: Item, chunks: Sequence[PageChunk]) -> Result:
    """Koruma: değer başlık olmamalı; satır etiketinden başka bir başlığa bağlanmamalı."""
    # Tek sözcüklü değer ("LG", "SS28") başka bir tablonun gerçek sütun başlığı olabilir; başlığa
    # girme denetimi en az iki sözcüklü değerlerde yapılır ("Prototype 1").
    pieces = [norm(p) for p in item.value.split("→") if len(norm(p).split()) >= 2]
    keys = [key for key in _row_keys(item.row) if key]
    breaches = []
    for chunk in chunks:
        for readings in cells(chunk.text):
            for header, cell_value in readings:
                if header is None:
                    continue
                head = norm(header)
                foreign = keys and not any(key in head for key in keys)
                if any(piece in head for piece in pieces) or (
                    foreign and norm(cell_value) == norm(item.value)
                ):
                    breaches.append(chunk.chunk_id)
    if breaches:
        return Result(item.key, item.group, "ihlal", "", sorted(set(breaches)))
    return Result(item.key, item.group, "temiz")


def _document_ids(connection: sqlite3.Connection, name: str) -> list[str]:
    number = _LEADING_NUMBER.match(name)
    rows = connection.execute(
        "SELECT doc_id, filename FROM documents WHERE status = 'ready'"
    ).fetchall()
    if number:
        return [doc for doc, filename in rows if filename.startswith(number.group(1) + "-")]
    return [doc for doc, filename in rows if filename == name]


def page_chunks(
    connection: sqlite3.Connection, doc_ids: Sequence[str], page: int
) -> list[PageChunk]:
    marks = ", ".join("?" * len(doc_ids))
    rows = connection.execute(
        f"SELECT payload FROM chunks WHERE doc_id IN ({marks}) ORDER BY doc_id, position",  # noqa: S608
        tuple(doc_ids),
    ).fetchall()
    found = []
    for (payload,) in rows:
        chunk = json.loads(payload)
        if (chunk.get("location") or {}).get("page") == page:
            found.append(
                PageChunk(chunk["chunk_id"], chunk["text"], tuple(chunk.get("ocr_uncertain", ())))
            )
    return found


def score(items: Sequence[Item], connection: sqlite3.Connection) -> list[Result]:
    results = []
    for item in items:
        doc_ids = _document_ids(connection, item.document)
        if not doc_ids:
            results.append(Result(item.key, item.group, "bulunamadı", "belge yok"))
            continue
        results.append(score_item(item, page_chunks(connection, doc_ids, item.page)))
    return results


def summary(results: Sequence[Result]) -> dict[str, dict[str, int]]:
    table: dict[str, Counter[str]] = {group: Counter() for group in GROUPS}
    for result in results:
        table.setdefault(result.group, Counter())[result.category] += 1
    return {group: dict(counts) for group, counts in table.items()}


def regressions(results: Sequence[Result], base: Sequence[Result]) -> list[str]:
    """Tabanda doğru olup artık doğru olmayan maddeler (grubundan bağımsız)."""
    before = {result.key: result.category for result in base}
    return [r.key for r in results if before.get(r.key) == "doğru" and r.category != "doğru"]


def _load(path: Path) -> list[Result]:
    return [Result(**entry) for entry in json.loads(path.read_text(encoding="utf-8"))["maddeler"]]


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--set", type=Path, default=SET_PATH)
    parser.add_argument("--db", type=Path, default=DB_PATH)
    parser.add_argument("--cikti", type=Path, required=True)
    parser.add_argument("--taban", type=Path)
    args = parser.parse_args(argv)
    items = parse_set(args.set.read_text(encoding="utf-8"))
    connection = sqlite3.connect(f"file:{args.db}?mode=ro", uri=True)
    try:
        results = score(items, connection)
    finally:
        connection.close()
    table = summary(results)
    report: dict[str, object] = {"ozet": table, "maddeler": [asdict(r) for r in results]}
    lost = regressions(results, _load(args.taban)) if args.taban else []
    report["gerileme"] = lost
    args.cikti.write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    for group, counts in table.items():
        print(f"{group:15} " + ", ".join(f"{k} {v}" for k, v in sorted(counts.items())))
    shown_wrong = sum(1 for r in results if r.category == "yanlış")
    breaches = sum(1 for r in results if r.category == "ihlal")
    print(f"yanlış (gösterilen) {shown_wrong}; koruma ihlali {breaches}; gerileme {len(lost)}")
    for key in lost:
        print(f"  gerileme: {key}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

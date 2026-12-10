"""Kod ve teknik adların tam eşleşme indeksi: taramasız arama."""

import asyncio
import re
from collections import defaultdict
from collections.abc import Iterable, Sequence
from dataclasses import dataclass, field
from typing import Protocol

from visual_agent.catalog.memory import DocumentCatalog
from visual_agent.domain.document import Chunk, ChunkKind, DocumentMeta
from visual_agent.ingest.elements import EMPTY_CELL
from visual_agent.verification.qualifier import table_labels
from visual_agent.verification.text import compact_identifier, identifiers_in

_SPOKEN_CODE_RE = re.compile(r"(?<!\w)[^\W\d_]{1,6}[-_\s]?\d+(?!\w)")
_SUFFIX_RE = re.compile(r"['’]\w+")
_WORD_RE = re.compile(r"[^\W_]+")
_MIN_PHRASE_WORDS = 2
_MAX_PHRASE_WORDS = 8
_MIN_PAGES = 2
_BAND_MIN_PAGES = 3
_BAND_PAGE_SHARE = 0.6
_BAND_MIN_CHARS = 4


def _words(text: str) -> list[str]:
    """Küçük harfli sözcükler; kesmeyle bağlanan ek ayrılır ("Pant'ın" -> "pant"). Türkçe I/ı
    i'ye katlanır: büyük harfli başlık ("KIRMIZI") ile soru ("kırmızı") aynı yazılır."""
    lowered = _SUFFIX_RE.sub("", text.replace("İ", "i").lower())
    return _WORD_RE.findall(lowered.replace("ı", "i"))


def _on_most_pages(phrase: str, pages: Sequence[str]) -> bool:
    """Sayfaların yarısından fazlasında geçiyor; sonuç belli olunca sayım durur."""
    needed, found = len(pages) // 2 + 1, 0
    for index, page in enumerate(pages):
        found += f" {phrase} " in page
        if found >= needed:
            return True
        if found + len(pages) - index - 1 < needed:
            return False
    return False


def _page_band(chunks: Sequence[Chunk]) -> str:
    """Belgenin sayfalarının en az %60'ında (en az 3 sayfa) aynen yinelenen, harf içeren tablo
    hücreleri; en çok sayfada geçen önce. Föyde ürün adıdır; yöntem ürünü değil yinelenen hücreyi
    bulur (kararlar 0072). Yoksa boş."""
    pages = {chunk.location.page for chunk in chunks if chunk.location.page is not None}
    seen: defaultdict[str, set[int]] = defaultdict(set)
    for chunk in chunks:
        if chunk.kind is not ChunkKind.TABLE_ROW or chunk.location.page is None:
            continue
        for cell in map(str.strip, chunk.text.split(" | ")):
            if len(cell) >= _BAND_MIN_CHARS and cell != EMPTY_CELL and any(map(str.isalpha, cell)):
                seen[cell].add(chunk.location.page)
    needed = max(_BAND_MIN_PAGES, _BAND_PAGE_SHARE * len(pages))
    kept = [cell for cell, on_pages in seen.items() if len(on_pages) >= needed]
    return " | ".join(sorted(kept, key=lambda cell: (-len(seen[cell]), cell)))


def _phrase_re(phrase: str) -> re.Pattern[str]:
    """Öbeğin metindeki yazılışı: sözcükler arasında boşluk ya da noktalama, sonda kesmeli ek.
    Tire ya da alt çizgiyle başka bir sözcüğe bağlıysa öbek değildir: "QC-SP" öbeği "QC-SP-22"
    kodunun parçasıdır, koddan koparılmaz."""
    gap = r"(?:['’]\w+)?[\W_]+"
    body = gap.join(re.escape(word) for word in phrase.split())
    return re.compile(
        rf"(?<![^\W_])(?<![^\W_][-_]){body}(?:['’]\w+)?(?![^\W_])(?![-_][^\W_])", re.IGNORECASE
    )


Posting = tuple[str, str]


@dataclass(frozen=True)
class IdentifierIndex:
    _postings: dict[str, tuple[Posting, ...]]
    _chunks: dict[str, Chunk]
    _aliases: dict[str, tuple[str, ...]]
    _in_text: frozenset[tuple[str, str]]
    """(parça, kod): kod parçanın kendi metninde geçiyor; başlıkta ya da bölüm adında değil."""
    _pages: dict[str, tuple[str, ...]] = field(default_factory=dict)
    """Belge başına sayfa metinleri (küçük harfli sözcükler, başta ve sonda boşluk)."""
    _documents: dict[str, tuple[Chunk, ...]] = field(default_factory=dict)
    """Belge başına parçalar."""
    _labels: dict[str, dict[str, frozenset[str]]] = field(default_factory=dict, compare=False)
    """Belge başına tablo satırı etiketleri; ilk istenişte hesaplanır (görüntü değişmez)."""
    _bands: dict[str, str] = field(default_factory=dict, compare=False)
    """Belge başına sayfa bandı; ilk istenişte hesaplanır."""

    def _postings_of(self, identifier: str) -> tuple[Posting, ...]:
        keys = self._aliases.get(compact_identifier(identifier), ())
        return tuple(dict.fromkeys(posting for key in keys for posting in self._postings[key]))

    def lookup(self, identifier: str, doc_ids: Sequence[str] | None = None) -> tuple[str, ...]:
        return tuple(
            chunk_id
            for doc_id, chunk_id in self._postings_of(identifier)
            if doc_ids is None or doc_id in doc_ids
        )

    def chunks_naming(self, identifier: str, doc_ids: Sequence[str]) -> tuple[Chunk, ...]:
        """Kodu kendi metninde taşıyan parçalar; yazım farkı (boşluk, tire, büyük harf) sayılmaz."""
        keys = self._aliases.get(compact_identifier(identifier), ())
        return tuple(
            dict.fromkeys(
                self._chunks[chunk_id]
                for key in keys
                for doc_id, chunk_id in self._postings[key]
                if doc_id in doc_ids and (chunk_id, key) in self._in_text
            )
        )

    def chunk(self, chunk_id: str) -> Chunk | None:
        return self._chunks.get(chunk_id)

    def chunks_of(self, doc_id: str) -> tuple[Chunk, ...]:
        return self._documents.get(doc_id, ())

    def page_band(self, doc_id: str) -> str:
        if doc_id not in self._bands:
            self._bands[doc_id] = _page_band(self.chunks_of(doc_id))
        return self._bands[doc_id]

    def _table_labels(self, doc_id: str) -> dict[str, frozenset[str]]:
        if doc_id not in self._labels:
            self._labels[doc_id] = table_labels(
                chunk.text for chunk in self.chunks_of(doc_id) if chunk.kind is ChunkKind.TABLE_ROW
            )
        return self._labels[doc_id]

    def document_labels(self, chunks: Iterable[Chunk]) -> dict[str, dict[str, frozenset[str]]]:
        """Kural E: parçaların belgelerindeki bütün tablo satırı etiketleri, belge adına göre
        (kaynak yalnız adını taşır). Aynı adlı belgelerin etiketleri birleşir (gizleme yönü)."""
        merged: dict[str, dict[str, set[str]]] = {}
        for doc_id, title in {chunk.doc_id: chunk.title for chunk in chunks}.items():
            labels = merged.setdefault(title, {})
            for label, values in self._table_labels(doc_id).items():
                labels.setdefault(label, set()).update(values)
        return {
            title: {label: frozenset(values) for label, values in labels.items()}
            for title, labels in merged.items()
        }

    def documents_with(self, identifier: str) -> tuple[str, ...]:
        return tuple(dict.fromkeys(doc_id for doc_id, _ in self._postings_of(identifier)))

    def codes_in_speech(self, text: str) -> set[str]:
        """Yazıya çevirmede tiresi düşmüş ya da küçülmüş kodlar; yalnız belgede olanlar sayılır."""
        candidates = (compact_identifier(m.group(0)) for m in _SPOKEN_CODE_RE.finditer(text))
        return {self._aliases[key][0] for key in candidates if key in self._aliases}

    def without_repeated_phrases(self, text: str, doc_id: str) -> str:
        """Belgenin sayfalarının yarısından fazlasında aynen geçen, en az iki sözcüklü öbekler
        (sayfa üst bilgisi, ürün adı: "Challenger Train Pant") metinden çıkar; en uzun öbek
        önce. Belge içinde ayırt edici değillerdir, koleksiyon IDF'i yüzünden aramayı her
        sayfanın başlık satırına çekerler. Öbek metinde her geçtiği yerden çıkar. Metin boş
        kalırsa olduğu gibi döner.

        Öbek en çok 8 sözcük; bir öbek ancak iki alt öbeği de sıksa denenir (sık olmayan öbeğin
        uzantısı da sık olamaz). Uzun soruda bile sayfa araması sözcük sayısıyla doğrusal kalır."""
        pages = self._pages.get(doc_id, ())
        if len(pages) < _MIN_PAGES:
            return text
        words = _words(text)
        frequent: dict[int, set[int]] = {1: set(range(len(words)))}
        for size in range(_MIN_PHRASE_WORDS, min(len(words), _MAX_PHRASE_WORDS) + 1):
            shorter = frequent[size - 1]
            frequent[size] = {
                start
                for start in range(len(words) - size + 1)
                if start in shorter
                and start + 1 in shorter
                and _on_most_pages(" ".join(words[start : start + size]), pages)
            }
            if not frequent[size]:
                break
        used = [False] * len(words)
        stripped = text
        for size in sorted((s for s in frequent if s >= _MIN_PHRASE_WORDS), reverse=True):
            for start in sorted(frequent[size]):
                if any(used[start : start + size]):
                    continue
                used[start : start + size] = [True] * size
                stripped = _phrase_re(" ".join(words[start : start + size])).sub(" ", stripped)
        stripped = " ".join(stripped.split())
        return stripped if _WORD_RE.search(stripped) else text

    def codes_of(self, doc_id: str) -> tuple[str, ...]:
        """Belgedeki kodlar; sütun ve tablo adları kod sayılmaz."""
        codes = (
            identifier
            for identifier, postings in self._postings.items()
            if any(c.isdigit() for c in identifier) and any(d == doc_id for d, _ in postings)
        )
        return tuple(sorted(code.upper() for code in codes))


def build_identifier_index(chunks: Iterable[Chunk]) -> IdentifierIndex:
    postings: defaultdict[str, list[Posting]] = defaultdict(list)
    by_id: dict[str, Chunk] = {}
    documents: defaultdict[str, list[Chunk]] = defaultdict(list)
    in_text: set[tuple[str, str]] = set()
    pages: defaultdict[str, defaultdict[int, list[str]]] = defaultdict(lambda: defaultdict(list))
    for chunk in chunks:
        by_id[chunk.chunk_id] = chunk
        documents[chunk.doc_id].append(chunk)
        if chunk.location.page is not None:
            pages[chunk.doc_id][chunk.location.page].append(" ".join(_words(chunk.text)))
        written = {compact_identifier(code) for code in identifiers_in(chunk.text)}
        written |= {compact_identifier(m.group(0)) for m in _SPOKEN_CODE_RE.finditer(chunk.text)}
        for identifier in identifiers_in(chunk.embed_text):
            postings[identifier].append((chunk.doc_id, chunk.chunk_id))
            if compact_identifier(identifier) in written:
                in_text.add((chunk.chunk_id, identifier))
    aliases: defaultdict[str, list[str]] = defaultdict(list)
    for identifier in sorted(postings):
        aliases[compact_identifier(identifier)].append(identifier)
    return IdentifierIndex(
        {key: tuple(value) for key, value in postings.items()},
        by_id,
        {key: tuple(value) for key, value in aliases.items()},
        frozenset(in_text),
        {
            doc_id: tuple(f" {' '.join(texts)} " for texts in by_page.values())
            for doc_id, by_page in pages.items()
        },
        {doc_id: tuple(rows) for doc_id, rows in documents.items()},
    )


# --- snapshot ------------------------------------------------------------------------------------
# Belge kaydının okuma görüntüsü; belgeler değişince yenilenir.


class SnapshotSource(Protocol):
    async def version(self) -> str: ...

    async def load_ready(self) -> tuple[Sequence[DocumentMeta], Sequence[Chunk]]: ...


@dataclass(frozen=True)
class CatalogSnapshot:
    version: str
    catalog: DocumentCatalog
    identifiers: IdentifierIndex


class SnapshotProvider:
    def __init__(self, source: SnapshotSource) -> None:
        self._source = source
        self._current: CatalogSnapshot | None = None
        self._lock = asyncio.Lock()

    async def current(self) -> CatalogSnapshot:
        version = await self._source.version()
        if self._current is not None and self._current.version == version:
            return self._current
        async with self._lock:
            if self._current is None or self._current.version != version:
                self._current = await self._load(version)
            return self._current

    async def _load(self, version: str) -> CatalogSnapshot:
        documents, chunks = await self._source.load_ready()
        catalog = DocumentCatalog()
        for document in documents:
            catalog.add(document)
        return CatalogSnapshot(version, catalog, build_identifier_index(chunks))

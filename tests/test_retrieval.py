import asyncio
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

import httpx
import pytest
from qdrant_client import AsyncQdrantClient

from visual_agent.domain.document import Chunk, ChunkKind, SourceLocation
from visual_agent.generation.helpers import (
    JsonModel,
    bm25_text,
    make_translator,
)
from visual_agent.retrieval import qdrant_store
from visual_agent.retrieval.encoders import normalize_for_bm25
from visual_agent.retrieval.hybrid import HybridRetriever, is_table_of_contents, rrf_fuse
from visual_agent.retrieval.qdrant_store import QdrantChunkStore, ScoredChunk, open_client


def _chunk(chunk_id: str, doc_id: str, text: str) -> Chunk:
    return Chunk(
        chunk_id=chunk_id,
        doc_id=doc_id,
        kind=ChunkKind.TEXT,
        text=text,
        title="t",
        location=SourceLocation(page=1),
    )


def _scored(chunk_id: str, score: float) -> ScoredChunk:
    return ScoredChunk(chunk=_chunk(chunk_id, "d", chunk_id), score=score)


def test_rrf_rewards_presence_in_both_arms() -> None:
    fused = rrf_fuse(
        [_scored("a", 0.9), _scored("b", 0.8)], [_scored("b", 5.0), _scored("c", 4.0)], 3
    )

    assert [item.chunk.chunk_id for item in fused] == ["b", "a", "c"]


def test_rrf_order_is_deterministic_on_ties() -> None:
    first = rrf_fuse([_scored("b", 0.5)], [_scored("a", 1.0)], 2)
    second = rrf_fuse([_scored("b", 0.5)], [_scored("a", 1.0)], 2)

    assert [item.chunk.chunk_id for item in first] == [item.chunk.chunk_id for item in second]
    assert first[0].chunk.chunk_id == "b"


def test_table_of_contents_lines_are_detected() -> None:
    assert is_table_of_contents("5-5-1. Needle up/down ........ 32")
    assert not is_table_of_contents("TOTAL. ....... 1 | 00.00% açıklama metni uzun")
    assert not is_table_of_contents("Normal bir cümle.")


def test_bm25_normalization_keeps_codes_and_turkish_letters_searchable() -> None:
    assert normalize_for_bm25("E-050 İğne") == "E050 iğne"


@pytest.mark.parametrize("dash", ["\u2010", "\u2011"])
def test_bm25_reads_hyphen_variants_like_the_verifier(dash: str) -> None:
    """Word'ün bölünmez tiresiyle yazılmış kod, sorgudaki yazımla aynı aranır."""
    assert normalize_for_bm25(f"PNT{dash}1162 bel") == normalize_for_bm25("PNT-1162 bel")
    assert normalize_for_bm25(f"sıcaklık {dash}5") == normalize_for_bm25("sıcaklık -5")


class FakeDense:
    size = 2

    def encode_documents(self, texts: Sequence[str]) -> list[list[float]]:
        return [[1.0, 0.0] if "elma" in text else [0.0, 1.0] for text in texts]

    def encode_query(self, text: str) -> list[float]:
        return [1.0, 0.0] if "elma" in text else [0.0, 1.0]


class FakeSparse:
    def encode_documents(self, texts: Sequence[str]) -> list[dict[int, float]]:
        return [{hash(word) % 1000: 1.0 for word in text.split()} for text in texts]

    def encode_query(self, text: str) -> dict[int, float]:
        return {hash(word) % 1000: 1.0 for word in text.split()}


async def _indexed_store() -> QdrantChunkStore:
    store = QdrantChunkStore(AsyncQdrantClient(":memory:"), "test")
    await store.ensure_collection(dense_size=2)
    chunks = [
        _chunk("1", "a", "elma tablosu"),
        _chunk("2", "b", "armut kodu"),
        _chunk("3", "a", "elma suyu"),
    ]
    dense, sparse = FakeDense(), FakeSparse()
    texts = [chunk.embed_text for chunk in chunks]
    await store.upsert(chunks, dense.encode_documents(texts), sparse.encode_documents(texts))
    return store


def test_store_searches_and_filters_by_document() -> None:
    async def run() -> list[str]:
        store = await _indexed_store()
        retriever = HybridRetriever(FakeDense(), FakeSparse(), store)
        hits = await retriever.search("elma", "elma", ("a",), 5)
        return [hit.chunk.doc_id for hit in hits]

    assert set(asyncio.run(run())) == {"a"}


def test_chunks_survive_the_round_trip() -> None:
    async def run() -> Chunk:
        store = await _indexed_store()
        hits = await HybridRetriever(FakeDense(), FakeSparse(), store).search(
            "armut", "armut", None, 1
        )
        return hits[0].chunk

    found = asyncio.run(run())

    assert found.location.page == 1
    assert found.kind is ChunkKind.TEXT


def test_delete_document_removes_its_chunks() -> None:
    async def run() -> list[str]:
        store = await _indexed_store()
        await store.delete_document("a")
        hits = await HybridRetriever(FakeDense(), FakeSparse(), store).search(
            "elma", "elma", None, 5
        )
        return [hit.chunk.doc_id for hit in hits]

    assert "a" not in asyncio.run(run())


def test_bm25_text_joins_translations_and_falls_back() -> None:
    assert bm25_text({"en": "inseam", "tr": "iç paça"}, "soru") == "inseam iç paça"
    assert bm25_text({}, "soru") == "soru"


@dataclass
class _Recorder:
    body: dict[str, object] | None = None


def test_translator_sends_only_the_question_with_zdr() -> None:
    import json

    recorder = _Recorder()

    def handler(request: httpx.Request) -> httpx.Response:
        recorder.body = json.loads(request.content)
        message = {"message": {"content": '{"en": "inseam"}'}}
        return httpx.Response(200, json={"choices": [message]})

    async def run() -> str:
        async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as http:
            translator = make_translator(
                JsonModel(http, "https://router.test/api/v1", "k", "m", ("alpha",), ())
            )
            return await translator("iç paça", "tr", ["en"])

    assert asyncio.run(run()) == "inseam"
    assert recorder.body is not None
    provider = recorder.body["provider"]
    assert isinstance(provider, dict)
    assert provider["zdr"] is True and provider["data_collection"] == "deny"
    assert "iç paça" in str(recorder.body["messages"])


def test_translator_does_not_ask_for_the_questions_own_language_and_records_the_provider() -> None:
    """2026-11-18: Türkçe soru Türkçeye de çevriliyordu (çıktı iki kat); cevap veren sağlayıcı
    kayda girmiyordu."""
    import json

    from visual_agent.generation.helpers import HELPER_PROVIDERS

    recorder = _Recorder()

    def handler(request: httpx.Request) -> httpx.Response:
        recorder.body = json.loads(request.content)
        message = {"message": {"content": '{"en": "inseam"}'}}
        return httpx.Response(200, json={"provider": "Parasail", "choices": [message]})

    async def run() -> tuple[str, list[str]]:
        used: list[str] = []
        HELPER_PROVIDERS.set(used)
        async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as http:
            translator = make_translator(
                JsonModel(http, "https://router.test/api/v1", "k", "m", ("alpha",), ())
            )
            return await translator("iç paça", "tr", ["tr", "en"]), used

    text, used = asyncio.run(run())

    assert text == "iç paça inseam"
    assert used == ["Parasail"]
    assert recorder.body is not None
    system = str(recorder.body["messages"][0])  # type: ignore[index]
    assert "into: English." in system and "(en)" in system and "Turkish, " not in system


def _race(answers: dict[str, object]) -> tuple[str, list[str], list[str]]:
    """İki istemcili çeviri: ilk sıradaki sağlayıcıya göre cevap (`answers`); "bekle" hiç dönmez.
    Döner: çeviri, kayda giren sağlayıcılar, isteklerin ilk sıradaki sağlayıcıları."""
    import json

    from visual_agent.ask.clients import translation_rivals
    from visual_agent.generation.helpers import HELPER_PROVIDERS

    asked: list[str] = []

    async def handler(request: httpx.Request) -> httpx.Response:
        provider = json.loads(request.content)["provider"]
        assert provider["zdr"] is True and sorted(provider["only"]) == ["alpha", "beta", "gamma"]
        first = provider["order"][0]
        asked.append(first)
        answer = answers[first]
        if answer == "bekle":
            await asyncio.Event().wait()
        if isinstance(answer, int):
            return httpx.Response(answer)
        message = {"message": {"content": answer}}
        return httpx.Response(200, json={"provider": first, "choices": [message]})

    async def run() -> tuple[str, list[str]]:
        used: list[str] = []
        HELPER_PROVIDERS.set(used)
        async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as http:
            helper = JsonModel(http, "https://router.test/api/v1", "k", "m", _RIVALS, ())
            translator = make_translator(*translation_rivals(helper))
            return await asyncio.wait_for(translator("iç paça", "tr", ["en"]), 5), used

    text, used = asyncio.run(run())
    return text, used, sorted(asked)


_RIVALS = ("alpha", "beta", "gamma")


@pytest.mark.parametrize(
    ("answers", "winner"),
    [
        ({"alpha": "bekle", "beta": '{"en": "inseam"}'}, "beta"),
        ({"alpha": '{"en": "inseam"}', "beta": "bekle"}, "alpha"),
        ({"alpha": 503, "beta": '{"en": "inseam"}'}, "beta"),
        ({"alpha": "çeviri yok", "beta": '{"en": "inseam"}'}, "beta"),
    ],
)
def test_translation_races_two_providers_and_takes_the_first_answer(
    answers: dict[str, object], winner: str
) -> None:
    """Yanıt vermeyen, hata veren ya da boş dönen sağlayıcı çeviriyi düşürmez; öbürü alınır."""
    text, used, asked = _race(answers)

    assert text == "inseam"
    assert winner in used
    assert asked == ["alpha", "beta"]


def test_translation_race_fails_only_when_both_providers_fail() -> None:
    with pytest.raises(httpx.HTTPStatusError):
        _race({"alpha": 503, "beta": 503})


@pytest.mark.parametrize(
    "answers", [{"alpha": 503, "beta": "çeviri yok"}, {"alpha": "çeviri yok", "beta": 503}]
)
def test_translation_race_reports_the_error_when_no_provider_translates(
    answers: dict[str, object],
) -> None:
    """Biri hata, öbürü boş: hangisi önce dönerse dönsün çeviri düşmüş sayılır."""
    with pytest.raises(httpx.HTTPStatusError):
        _race(answers)


def test_translation_race_leaves_no_call_behind_when_the_limit_passes() -> None:
    """İki sağlayıcı da asılı kalırsa çağıranın süre sınırı ikisini de iptal eder."""
    from visual_agent.ask.clients import translation_rivals

    async def handler(request: httpx.Request) -> httpx.Response:
        await asyncio.Event().wait()
        raise AssertionError

    async def run() -> int:
        async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as http:
            helper = JsonModel(http, "https://router.test/api/v1", "k", "m", _RIVALS, ())
            translator = make_translator(*translation_rivals(helper))
            with pytest.raises(TimeoutError):
                await asyncio.wait_for(translator("iç paça", "tr", ["en"]), 0.05)
            await asyncio.sleep(0)
            await asyncio.sleep(0)
            return len(asyncio.all_tasks()) - 1

    assert asyncio.run(run()) == 0


_KEYED = '{"en": "inseam"}'


def _timed_race(
    answers: Sequence[tuple[float, object]],
    targets: Sequence[str] = ("en",),
    source: str = "tr",
    question: str = "iç paça",
) -> tuple[str, int]:
    """Her istemci kendi sırasındaki (gecikme sn, cevap) ile döner; cevap sayıysa HTTP hatasıdır.
    Döner: çeviri ve cevabı tamamlanan çağrı sayısı."""
    import json

    finished: list[str] = []

    async def handler(request: httpx.Request) -> httpx.Response:
        first = json.loads(request.content)["provider"]["order"][0]
        delay, answer = answers[_RIVALS.index(first)]
        await asyncio.sleep(delay)
        finished.append(first)
        if isinstance(answer, int):
            return httpx.Response(answer)
        return httpx.Response(200, json={"choices": [{"message": {"content": answer}}]})

    async def run() -> str:
        async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as http:
            clients = [
                JsonModel(http, "https://router.test/api/v1", "k", "m", (name,), ())
                for name in _RIVALS[: len(answers)]
            ]
            translate = make_translator(*clients)
            return await asyncio.wait_for(translate(question, source, targets), 5)

    return asyncio.run(run()), len(finished)


@pytest.mark.parametrize(
    "fast",
    [
        '{"translation": "inseam"}',
        '{"en": ""}',
        '{"en": "   "}',
        '{"en": null}',
        '{"EN": "inseam"}',
        '{"tr": "iç paça"}',
    ],
)
def test_an_answer_without_a_target_translation_does_not_win_the_race(fast: str) -> None:
    """Hızlı cevap hedef dilin çevirisini taşımıyor: yarış sürer, çeviriyi taşıyan yavaş cevap
    alınır."""
    assert _timed_race([(0, fast), (0.05, _KEYED)]) == ("inseam", 2)
    assert _timed_race([(0.05, _KEYED), (0, fast)]) == ("inseam", 2)


def test_the_first_answer_with_a_target_translation_wins_the_race() -> None:
    assert _timed_race([(0, '{"en": "inside leg"}'), (0.05, _KEYED)]) == ("inside leg", 1)
    assert _timed_race([(0.05, '{"en": "inside leg"}'), (0, _KEYED)]) == ("inseam", 1)


def test_one_translated_target_is_enough_to_win_the_race() -> None:
    """İki hedef dilden yalnız biri çevrilmiş: cevap kazanır, eksik dil sorguya girmez."""
    answers = [(0, '{"de": "Schrittlänge"}'), (0.05, '{"en": "inseam", "de": "Innenbein"}')]
    assert _timed_race(answers, ("en", "de")) == ("Schrittlänge", 1)


def test_the_race_translates_nothing_when_no_answer_carries_a_target_translation() -> None:
    """İkisi de çeviri taşımıyor ve hata yok: çeviri boştur, özgün soruyla aranır."""
    assert _timed_race([(0, '{"translation": "inseam"}'), (0, '{"en": ""}')]) == ("iç paça", 2)


@pytest.mark.parametrize("delays", [(0, 0.05), (0.05, 0)])
def test_the_race_reports_the_error_when_the_other_answer_has_no_translation(
    delays: tuple[float, float],
) -> None:
    """Biri hata, öbürü çeviri taşımıyor: hangisi önce dönerse dönsün çeviri düşmüş sayılır."""
    with pytest.raises(httpx.HTTPStatusError):
        _timed_race([(delays[0], 503), (delays[1], '{"translation": "inseam"}')])


def test_a_single_client_translates_without_a_race() -> None:
    assert _timed_race([(0, _KEYED)]) == ("inseam", 1)
    assert _timed_race([(0, '{"translation": "inseam"}')]) == ("iç paça", 1)
    with pytest.raises(httpx.HTTPStatusError):
        _timed_race([(0, 503)])


def test_the_questions_own_language_is_not_a_target_of_the_race() -> None:
    """Soru dili hedefler arasında: o dilin anahtarı çeviri sayılmaz; soru sorguda bir kez kalır."""
    own, keyed = '{"tr": "iç paça ölçüsü"}', _KEYED
    assert _timed_race([(0, own), (0.05, keyed)], ("tr", "en")) == ("iç paça inseam", 2)
    assert _timed_race([(0, own), (0, own)], ("tr", "en")) == ("iç paça", 2)
    assert _timed_race([(0, own), (0, keyed)], ("tr",)) == ("iç paça", 2)


def test_language_codes_are_compared_by_value_not_by_order_or_identity() -> None:
    """Hedef dil soru dilinden alfabetik olarak sonra da gelebilir (en -> tr); dil kodları ayrı
    yerlerden gelir, aynı nesne olmaları beklenmez."""
    assert _timed_race([(0, '{"tr": "iç paça"}')], ("tr",), "en", "inseam") == ("iç paça", 1)
    assert _timed_race([(0, '{"tr": "iç paça"}')], ("en", "tr"), "en", "inseam") == (
        "inseam iç paça",
        1,
    )
    source = "".join(["t", "r"])
    own = '{"tr": "iç paça ölçüsü"}'
    both = '{"tr": "iç paça ölçüsü", "en": "inseam"}'
    assert _timed_race([(0, own), (0.05, both)], ("tr", "en"), source) == ("iç paça inseam", 2)


def test_translation_race_needs_two_providers() -> None:
    from visual_agent.ask.clients import translation_rivals

    async def run() -> list[tuple[str, ...]]:
        async with httpx.AsyncClient() as http:
            one = JsonModel(http, "u", "k", "m", ("alpha",), ("x",))
            three = JsonModel(http, "u", "k", "m", _RIVALS, ("x",))
            rivals = [*translation_rivals(one), *translation_rivals(three)]
            assert all(rival.ignored_providers == ("x",) for rival in rivals)
            return [tuple(rival.providers) for rival in rivals]

    assert asyncio.run(run()) == [
        ("alpha",),
        ("alpha", "beta", "gamma"),
        ("beta", "gamma", "alpha"),
    ]


def test_embedded_folder_keeps_vectors_after_reopening(tmp_path: Path) -> None:
    folder = str(tmp_path / "qdrant")

    async def write() -> None:
        client = open_client("http://kullanilmaz:6333", folder)
        store = QdrantChunkStore(client, "test")
        await store.ensure_collection(dense_size=2)
        await store.upsert([_chunk("1", "a", "elma")], [[1.0, 0.0]], [{1: 1.0}])
        await client.close()

    async def read() -> list[str]:
        client = open_client("http://kullanilmaz:6333", folder)
        arms = await QdrantChunkStore(client, "test").search([1.0, 0.0], {1: 1.0}, None, 5)
        await client.close()
        return [item.chunk.chunk_id for item in arms[0]]

    asyncio.run(write())
    assert asyncio.run(read()) == ["1"]


def test_server_client_is_used_without_a_folder(monkeypatch: pytest.MonkeyPatch) -> None:
    opened: list[dict[str, object]] = []
    monkeypatch.setattr(qdrant_store, "AsyncQdrantClient", lambda **kwargs: opened.append(kwargs))

    open_client("http://127.0.0.1:6333", None)

    assert opened == [{"url": "http://127.0.0.1:6333"}]


def test_deleting_before_the_collection_exists_removes_nothing_and_succeeds() -> None:
    async def run() -> None:
        await QdrantChunkStore(AsyncQdrantClient(":memory:"), "henuz-yok").delete_document("d")

    asyncio.run(run())

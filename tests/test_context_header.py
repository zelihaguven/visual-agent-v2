import asyncio
import json

import httpx
import pytest

from visual_agent.domain.answer import ModelItem, Quote
from visual_agent.domain.document import Chunk, ChunkKind, SourceLocation
from visual_agent.domain.result import Hit
from visual_agent.generation.helpers import JsonModel, judge_message
from visual_agent.generation.sources import build_user_message, to_prompt_sources
from visual_agent.ingest.context_header import (
    Header,
    judge_page,
    label_page,
    pages_of,
    parse_arguments,
    parse_headers,
    rejection,
    saved_accepted,
    with_headers,
)
from visual_agent.verification.answer import verify_item

PAGE = [
    "Stripe placement on pattern • 2 Stripes +1 Space toward front",
    "Above 35 Placement standard applicable for BU Sportwear   until FW26",
]


def _chunk(index: int, text: str, page: int = 15, header: str = "") -> Chunk:
    return Chunk(
        chunk_id=f"d:{index}",
        doc_id="d",
        kind=ChunkKind.TEXT,
        text=text,
        title="Bold",
        section="PLACEMENT",
        location=SourceLocation(page=page),
        context_header=header,
    )


def _page() -> list[Chunk]:
    return [_chunk(index, text) for index, text in enumerate(PAGE)]


def test_label_found_on_the_page_with_collapsed_spaces_is_kept() -> None:
    payload = {
        "parcalar": [
            {
                "parca": "d:0",
                "tablo": "Stripe placement on pattern",
                "sutunlar": [],
                "kapsam": ["BU Sportwear until FW26"],
            }
        ]
    }
    outcome = judge_page(15, _page(), payload)
    assert outcome.accepted == {
        "d:0": "Tablo: Stripe placement on pattern · Kapsam: BU Sportwear until FW26"
    }
    assert outcome.dropped == {}


def test_header_with_one_label_missing_from_the_page_is_dropped_whole() -> None:
    payload = {
        "parcalar": [
            {"parca": "d:0", "tablo": "Stripe placement on pattern", "kapsam": ["until SS27"]},
            {"parca": "d:1", "kapsam": ["bu sportwear until fw26"]},
        ]
    }
    outcome = judge_page(15, _page(), payload)
    assert outcome.accepted == {}
    assert set(outcome.dropped) == {"d:0", "d:1"}  # büyük-küçük harf korunur


def test_label_from_another_page_is_dropped() -> None:
    other = _chunk(9, "SS27 ONWARD", page=6)
    pages = pages_of([*_page(), other])
    outcome = judge_page(15, pages[15], {"parcalar": [{"parca": "d:0", "kapsam": ["SS27"]}]})
    assert outcome.accepted == {}


def test_empty_long_and_unknown_headers() -> None:
    assert rejection(Header(), "metin") == "boş"
    assert rejection(Header(table="a " * 150), "a " * 200) == "uzun"
    payload = {"parcalar": [{"parca": "x:1", "tablo": "Stripe"}, "bozuk", {"parca": "d:0"}]}
    assert parse_headers(payload, ["d:0"]) == {"d:0": Header()}
    assert parse_headers({"parcalar": "bozuk"}, ["d:0"]) == {}


def test_only_the_header_field_changes() -> None:
    chunks = [_chunk(0, PAGE[0], header="Tablo: eski"), _chunk(1, PAGE[1], header="Tablo: eski")]
    updated = with_headers(chunks, {"d:0": "Kapsam: BU Sportwear until FW26"})
    assert [c.context_header for c in updated] == ["Kapsam: BU Sportwear until FW26", ""]
    for before, after in zip(chunks, updated, strict=True):
        assert after.model_copy(update={"context_header": ""}) == before.model_copy(
            update={"context_header": ""}
        )


def test_header_enters_the_search_text_only() -> None:
    plain = _chunk(0, PAGE[0])
    labelled = _chunk(0, PAGE[0], header="Kapsam: BU Sportwear until FW26")
    assert plain.embed_text == f"Bold | PLACEMENT\n{PAGE[0]}"
    assert labelled.embed_text == f"Bold | PLACEMENT\nKapsam: BU Sportwear until FW26\n{PAGE[0]}"
    hits, labelled_hits = [Hit(chunk=plain, score=1.0)], [Hit(chunk=labelled, score=1.0)]
    assert to_prompt_sources(labelled_hits, lambda _: "en") == to_prompt_sources(
        hits, lambda _: "en"
    )
    assert build_user_message(labelled_hits, "soru", "tr") == build_user_message(hits, "soru", "tr")
    item = ModelItem(text="2 şerit.", quotes=(Quote(source_no=1, text="2 Stripes"),))
    assert judge_message("soru", item, labelled_hits) == judge_message("soru", item, hits)


def test_value_written_only_in_the_header_is_not_evidence() -> None:
    labelled = _chunk(0, PAGE[0], header="Kapsam: BU Sportwear until FW26")
    sources = to_prompt_sources([Hit(chunk=labelled, score=1.0)], lambda _: "en")
    quote = Quote(source_no=1, text="2 Stripes +1 Space toward front")
    shown = ModelItem(text="Öne 2 şerit ve 1 boşluk.", quotes=(quote,))
    assert verify_item(shown, sources, "tr").ok
    hidden = ModelItem(text="FW26'ya kadar öne 2 şerit ve 1 boşluk.", quotes=(quote,))
    assert not verify_item(hidden, sources, "tr").ok


def test_page_image_goes_with_zero_retention_and_reasoning_on() -> None:
    sent: list[dict[str, object]] = []

    def handle(request: httpx.Request) -> httpx.Response:
        sent.append(json.loads(request.content))
        answer = {"parcalar": [{"parca": "d:0", "kapsam": ["BU Sportwear until FW26"]}]}
        return httpx.Response(
            200,
            json={
                "choices": [{"message": {"content": json.dumps(answer)}}],
                "usage": {"cost": 0.02},
            },
        )

    async def run() -> object:
        async with httpx.AsyncClient(transport=httpx.MockTransport(handle)) as http:
            client = JsonModel(http, "https://x", "k", "m", ("bedrock",), ())
            return await label_page(client, 15, _page(), b"png")

    outcome = asyncio.run(run())
    body = sent[0]
    assert body["provider"]["zdr"] is True  # type: ignore[index]
    assert body["reasoning"] == {"effort": "low"}
    user = body["messages"][1]["content"]  # type: ignore[index]
    assert user[1]["image_url"]["url"].startswith("data:image/png;base64,")
    assert outcome.accepted == {"d:0": "Kapsam: BU Sportwear until FW26"}  # type: ignore[attr-defined]
    assert outcome.cost_usd == 0.02  # type: ignore[attr-defined]


def test_label_must_stand_on_word_boundaries_within_one_chunk() -> None:
    for label in ("FW2", "ward", "front Above 35"):
        outcome = judge_page(15, _page(), {"parcalar": [{"parca": "d:0", "kapsam": [label]}]})
        assert outcome.accepted == {}, label


def test_list_valued_chunk_id_is_ignored() -> None:
    assert parse_headers({"parcalar": [{"parca": ["d:0"], "tablo": "Stripe"}]}, ["d:0"]) == {}


def test_quote_taken_from_the_header_is_not_verbatim() -> None:
    labelled = _chunk(0, PAGE[0], header="Kapsam: BU Sportwear until FW26")
    sources = to_prompt_sources([Hit(chunk=labelled, score=1.0)], lambda _: "en")
    quote = Quote(source_no=1, text="BU Sportwear until FW26")
    item = ModelItem(text="Standart BU Sportwear için geçerli.", quotes=(quote,))
    assert not verify_item(item, sources, "tr").ok


def _answering(answer: object, sent: list[dict[str, object]], status: int = 200):  # type: ignore[no-untyped-def]
    def handle(request: httpx.Request) -> httpx.Response:
        sent.append(json.loads(request.content))
        body = {"choices": [{"message": {"content": json.dumps(answer)}}], "usage": {"cost": 0.0}}
        return httpx.Response(status, json=body)

    return handle


def test_zero_retention_cannot_be_overridden_by_extra_arguments() -> None:
    sent: list[dict[str, object]] = []

    async def run() -> None:
        transport = httpx.MockTransport(_answering({}, sent))
        async with httpx.AsyncClient(transport=transport) as http:
            client = JsonModel(http, "https://x", "k", "m", ("bedrock",), ())
            await client.complete_with_cost("s", "u", 10, provider={"zdr": False})

    asyncio.run(run())
    assert sent[0]["provider"]["zdr"] is True  # type: ignore[index]


def test_failed_page_call_leaves_page_without_headers() -> None:
    sent: list[dict[str, object]] = []

    async def run() -> object:
        transport = httpx.MockTransport(_answering({}, sent, status=502))
        async with httpx.AsyncClient(transport=transport) as http:
            client = JsonModel(http, "https://x", "k", "m", ("bedrock",), ())
            return await label_page(client, 15, _page(), None)

    outcome = asyncio.run(run())
    assert outcome.accepted == {}  # type: ignore[attr-defined]
    assert set(outcome.dropped.values()) == {"çağrı hatası: HTTPStatusError"}  # type: ignore[attr-defined]


def test_saved_output_is_judged_again_without_a_model() -> None:
    raw = {"parcalar": [{"parca": "d:0", "kapsam": ["BU Sportwear until FW26", "FW2"]}]}
    report = {"pages": [{"page": 15, "raw": raw, "accepted": {"d:0": "Kapsam: eski"}}]}
    assert saved_accepted(report, _page()) == {}
    raw["parcalar"][0]["kapsam"] = ["BU Sportwear until FW26"]
    assert saved_accepted(report, _page()) == {"d:0": "Kapsam: BU Sportwear until FW26"}


def test_writing_only_selected_pages_is_refused(monkeypatch: pytest.MonkeyPatch) -> None:
    argv = ["context_header", "--out", "o", "--pages", "15", "--write", "d"]
    monkeypatch.setattr("sys.argv", argv)
    with pytest.raises(SystemExit):
        parse_arguments()

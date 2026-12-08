"""Uygulama ve ölçüm model istemcilerini aynı yerden kurar."""

import asyncio
import json

import httpx
import pytest

from tests.test_ask_pipeline import FakeRetriever, make_deps
from visual_agent.ask.clients import build_ask_deps
from visual_agent.ask.deps import AskDeps
from visual_agent.domain.answer import ModelItem
from visual_agent.generation.openrouter import ServiceUnavailable
from visual_agent.settings import Settings

ANSWER_MODEL = "google/gemma-4-26b-a4b-it"
ZDR = {
    "data": [
        {"model_id": ANSWER_MODEL, "tag": "deepinfra", "safety_retention": False},
        {"model_id": ANSWER_MODEL, "tag": "venice", "safety_retention": False},
        {"model_id": ANSWER_MODEL, "tag": "risky", "safety_retention": True},
    ]
}


def _settings(answer_model: str = ANSWER_MODEL) -> Settings:
    return Settings(
        _env_file=None,
        answer_model=answer_model,
        answer_providers=("deepinfra", "venice", "parasail"),
        helper_model=ANSWER_MODEL,
        helper_providers=("venice",),
        judge_model="",
    )


def _build(
    settings: Settings, requests: list[httpx.Request], retriever: FakeRetriever | None = None
) -> AskDeps:
    def handle(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        return httpx.Response(200, json=ZDR)

    base = make_deps(None)  # type: ignore[arg-type]

    async def run() -> AskDeps:
        async with httpx.AsyncClient(transport=httpx.MockTransport(handle)) as http:
            return await build_ask_deps(
                http,
                settings,
                "anahtar",
                base.catalog,
                base.identifiers,
                retriever or FakeRetriever(),
            )

    return asyncio.run(run())


def test_only_zdr_providers_from_the_settings_are_used() -> None:
    requests: list[httpx.Request] = []

    deps = _build(_settings(), requests)

    assert [str(r.url) for r in requests] == ["https://openrouter.ai/api/v1/endpoints/zdr"]
    options = deps.answer_client._options  # type: ignore[attr-defined]
    assert options.providers == ("deepinfra", "venice")
    assert options.ignored_providers == ("risky",)
    assert deps.system_prompt


def test_a_model_without_a_zdr_endpoint_is_refused() -> None:
    with pytest.raises(ServiceUnavailable, match="ZDR"):
        _build(_settings(answer_model="baska/model"), [])


def test_ask_deps_wire_every_client() -> None:
    """Çeviri, takip tamamlama ve niyet yardımcı modele gider; cevap modeline değil."""
    helper = "yardimci/model"
    zdr = {"data": [*ZDR["data"], {"model_id": helper, "tag": "venice", "safety_retention": False}]}
    reply = '{"follows": false, "question": "", "intent": "greeting", "en": "question"}'
    bodies: list[dict[str, object]] = []

    def handle(request: httpx.Request) -> httpx.Response:
        if request.url.path.endswith("/endpoints/zdr"):
            return httpx.Response(200, json=zdr)
        bodies.append(json.loads(request.content))
        return httpx.Response(200, json={"choices": [{"message": {"content": reply}}]})

    settings = Settings(
        _env_file=None,
        answer_model=ANSWER_MODEL,
        answer_providers=("deepinfra",),
        helper_model=helper,
        helper_providers=("venice",),
        judge_model="",
    )
    base = make_deps(None)  # type: ignore[arg-type]
    retriever = FakeRetriever()

    async def run() -> AskDeps:
        async with httpx.AsyncClient(transport=httpx.MockTransport(handle)) as http:
            deps = await build_ask_deps(
                http, settings, "anahtar", base.catalog, base.identifiers, retriever
            )
            assert deps.translator is not None
            assert deps.rewriter is not None
            assert deps.intent_classifier is not None
            await deps.translator("soru", "tr", ("tr", "en"))
            await deps.rewriter("önceki soru", "peki M?")
            await deps.intent_classifier("merhaba")
            return deps

    deps = asyncio.run(run())

    assert deps.retriever is retriever
    assert deps.system_prompt
    assert [body["model"] for body in bodies] == [helper, helper, helper]
    assert all(body["provider"]["only"] == ["venice"] for body in bodies)  # type: ignore[index]


def test_judge_is_built_only_when_its_model_is_set() -> None:
    # Hakem ayarı boş verilince hakem yoktur: hiçbir hakem isteği gidemez. Ayarlıyken (varsayılan,
    # kararlar 0061) yalnız ayardaki ZDR sağlayıcıyla kurulur; ZDR ucu yoksa uygulama açılmaz.
    judge_model = "openai/gpt-6.1-terra"
    zdr = {
        "data": [
            *ZDR["data"],
            {"model_id": judge_model, "tag": "azure", "safety_retention": False},
            {"model_id": judge_model, "tag": "openai", "safety_retention": True},
        ]
    }
    bodies: list[dict[str, object]] = []

    def handle(request: httpx.Request) -> httpx.Response:
        if request.method == "GET":
            return httpx.Response(200, json=zdr)
        bodies.append(json.loads(request.content))
        content = '{"veto": false, "gerekce": "", "dogru_kaynak": null}'
        return httpx.Response(200, json={"choices": [{"message": {"content": content}}]})

    base = make_deps(None)  # type: ignore[arg-type]

    async def run(settings: Settings) -> AskDeps:
        async with httpx.AsyncClient(transport=httpx.MockTransport(handle)) as http:
            deps = await build_ask_deps(
                http, settings, "anahtar", base.catalog, base.identifiers, FakeRetriever()
            )
            if deps.judge is not None:
                item = ModelItem.model_validate({"metin": "76,5", "kod_kaynak_no": 1})
                assert (await deps.judge("soru", item, [])).status == "geçti"
            return deps

    assert Settings(_env_file=None).judge_model == judge_model
    assert asyncio.run(run(_settings())).judge is None
    assert asyncio.run(run(_settings().model_copy(update={"judge_model": "  "}))).judge is None
    assert bodies == []

    asyncio.run(run(_settings().model_copy(update={"judge_model": judge_model})))

    assert [body["model"] for body in bodies] == [judge_model]
    assert bodies[0]["provider"]["only"] == ["azure"]  # type: ignore[index]
    with pytest.raises(ServiceUnavailable):
        asyncio.run(run(_settings().model_copy(update={"judge_model": "yok/model"})))

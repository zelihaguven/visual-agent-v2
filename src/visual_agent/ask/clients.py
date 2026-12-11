"""Soru hattının model istemcileri ve bağımlılıkları; uygulama ve ölçüm aynı yerden kurar."""

from collections.abc import Mapping
from dataclasses import replace
from typing import Any

import httpx

from visual_agent.ask.deps import AskDeps, Retriever
from visual_agent.catalog.identifiers import IdentifierIndex
from visual_agent.catalog.memory import DocumentCatalog
from visual_agent.domain.answer import AnswerKind
from visual_agent.generation.helpers import (
    JsonModel,
    Judge,
    make_intent_classifier,
    make_judge,
    make_rewriter,
    make_translator,
)
from visual_agent.generation.openrouter import (
    AnswerClient,
    AnswerClientOptions,
    ZdrEntry,
    fetch_zdr_index,
    select_providers,
)
from visual_agent.generation.prompts import (
    load_answer_prompt,
    load_answer_schema,
    load_judge_prompt,
)
from visual_agent.settings import JUDGE_LIMIT_SECONDS, Settings


def translation_rivals(helper: JsonModel) -> list[JsonModel]:
    """Çeviri yarışının iki istemcisi: aynı ZDR sağlayıcıları, ilk sırada ayrı sağlayıcı. Yedek
    sağlayıcılar ikisinde de kalır; tek sağlayıcı varsa yarış yoktur."""
    names = tuple(helper.providers)
    return [replace(helper, providers=names[k:] + names[:k]) for k in range(min(2, len(names)))]


def helper_model(
    http: httpx.AsyncClient, settings: Settings, api_key: str, index: dict[str, ZdrEntry]
) -> JsonModel:
    """Yardımcı model (çeviri, takip tamamlama, niyet, konu adı); yalnız ZDR sağlayıcılarla."""
    providers, ignored = select_providers(settings.helper_model, settings.helper_providers, index)
    url = str(settings.openrouter_url).rstrip("/")
    return JsonModel(http, url, api_key, settings.helper_model, providers, ignored)


def judge_for(
    http: httpx.AsyncClient,
    settings: Settings,
    api_key: str,
    index: dict[str, ZdrEntry],
    limit_seconds: float = JUDGE_LIMIT_SECONDS,
) -> Judge | None:
    """Hakem ayarlıysa istemcisi (yalnız ZDR sağlayıcılarla); ayar boşsa None."""
    model = settings.judge_model.strip()
    if not model:
        return None
    providers, ignored = select_providers(model, settings.judge_providers, index)
    url = str(settings.openrouter_url).rstrip("/")
    client = JsonModel(http, url, api_key, model, providers, ignored)
    return make_judge(client, load_judge_prompt(), limit_seconds)


def without_clarify(schema: Mapping[str, Any]) -> dict[str, Any]:
    """Cevap şemasının netleştirme türü olmayan hâli: model cevap verir ya da "bulunamadı" der."""
    kinds = [kind.value for kind in AnswerKind if kind is not AnswerKind.CLARIFY]
    properties = {k: v for k, v in schema["properties"].items() if k != AnswerKind.CLARIFY.value}
    return {**schema, "properties": {**properties, "tur": {"type": "string", "enum": kinds}}}


async def build_ask_deps(
    http: httpx.AsyncClient,
    settings: Settings,
    api_key: str,
    catalog: DocumentCatalog,
    identifiers: IdentifierIndex,
    retriever: Retriever,
    judge_limit_seconds: float = JUDGE_LIMIT_SECONDS,
) -> AskDeps:
    """Yalnız veri saklamayan (ZDR) sağlayıcılarla cevap ve yardımcı model istemcileri.

    Model istemcileri bir kez kurulur; katalog değişince çağıran `dataclasses.replace` ile
    yalnız `catalog` ve `identifiers` alanlarını yeniler."""
    url = str(settings.openrouter_url).rstrip("/")
    index = await fetch_zdr_index(http, url, api_key)
    providers, ignored = select_providers(settings.answer_model, settings.answer_providers, index)
    options = AnswerClientOptions(
        model=settings.answer_model,
        providers=providers,
        ignored_providers=ignored,
        schema=load_answer_schema(),
        max_tokens=settings.answer_max_tokens,
        first_token_seconds=settings.answer_first_token_seconds,
        stall_seconds=settings.answer_stall_seconds,
        reasoning_effort=settings.answer_reasoning_effort,
        runaway_whitespace_limit=settings.stream_runaway_limit,
    )
    answer = AnswerClient(http, base_url=url, api_key=api_key, options=options)
    answer_only = AnswerClient(
        http,
        base_url=url,
        api_key=api_key,
        options=replace(options, schema=without_clarify(options.schema)),
    )
    # Tek yardımcı model üç işi yapar: BM25 çevirisi, takip sorusunu tamamlama, niyet.
    helper = helper_model(http, settings, api_key, index)
    return AskDeps(
        catalog=catalog,
        identifiers=identifiers,
        retriever=retriever,
        answer_client=answer,
        answer_only_client=answer_only,
        system_prompt=load_answer_prompt(),
        translator=make_translator(*translation_rivals(helper)),
        rewriter=make_rewriter(helper),
        intent_classifier=make_intent_classifier(helper),
        top_k=settings.top_k,
        translation_limit_seconds=settings.translation_limit_seconds,
        rewrite_limit_seconds=settings.rewrite_limit_seconds,
        intent_limit_seconds=settings.intent_limit_seconds,
        judge=judge_for(http, settings, api_key, index, judge_limit_seconds),
    )

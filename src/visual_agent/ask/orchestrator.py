"""Soru hattı: sıralı adımlar. Bir adım sonuç üretirse hat orada durur."""

import time
from collections.abc import Awaitable, Callable, Sequence
from dataclasses import dataclass, replace

from visual_agent.ask.context import next_context, resolve_context
from visual_agent.ask.deps import AskDeps, AskRequest
from visual_agent.ask.intent import resolve_intent
from visual_agent.ask.steps import AskState, generate, resolve_scope, retrieve, verify
from visual_agent.domain.messages import Message, localized
from visual_agent.domain.result import AskOutcome, AskResult, Failed, Hit, NotFound, Redirect
from visual_agent.generation.helpers import HELPER_PROVIDERS

__all__ = ["AskDeps", "AskRequest", "answer_question"]

Step = Callable[[AskState, AskDeps], Awaitable[AskState]]


@dataclass(frozen=True)
class NamedStep:
    name: str
    run: Step


PIPELINE = (
    NamedStep("context", resolve_context),
    NamedStep("scope", resolve_scope),
    NamedStep("intent", resolve_intent),
    NamedStep("retrieve", retrieve),
    NamedStep("generate", generate),
    NamedStep("verify", verify),
)


def _split_translation(timings: dict[str, float], translate: float | None) -> dict[str, float]:
    """Aramanın çeviriyi beklediği süre arama adımından ayrılır: gecikme kararı için ayrı
    görünür. Çeviri niyet adımıyla birlikte başladıysa bu yalnız kalan bekleme süresidir."""
    if translate is None or "retrieve" not in timings:
        return timings
    return {
        **timings,
        "retrieve": max(timings["retrieve"] - translate, 0.0),
        "translate": translate,
    }


async def answer_question(request: AskRequest, deps: AskDeps) -> AskOutcome:
    state = AskState(request=request)
    helper_providers: list[str] = []
    HELPER_PROVIDERS.set(helper_providers)
    timings: dict[str, float] = {}
    try:
        for step in PIPELINE:
            started = time.perf_counter()
            if request.on_event is not None:
                request.on_event({"type": "status", "stage": step.name})
            state = await step.run(state, deps)
            timings = {**timings, step.name: time.perf_counter() - started}
            if state.result is not None:
                break
    finally:
        # Erken başlatılan çeviri beklenmeden hat bittiyse (adımlar arasında hata) açık kalmaz.
        if state.translation is not None:
            state.translation.cancel()
    result = state.result or Failed(reason=localized(Message.NO_ANSWER, state.language))
    final = replace(state, result=with_related_headings(result, state.hits, state.language))
    timings = _split_translation(timings, final.translate_seconds)
    assert final.result is not None
    judgements = tuple(j for run in final.judge_runs for j in run.judgements())
    return AskOutcome(
        result=final.result,
        hits=final.hits,
        timings=timings,
        cost_usd=final.cost_usd + sum(judgement.cost_usd for judgement in judgements),
        provider=final.provider,
        first_verified_seconds=final.first_verified_seconds,
        provider_attempts=final.provider_attempts,
        provider_seconds=final.provider_seconds,
        provider_errors=final.provider_errors,
        question=final.question,
        context=next_context(final, deps.catalog),
        scope=final.scope,
        scope_inherited=final.scope_inherited,
        scope_narrowed=final.scope_narrowed,
        translation_failed=final.translation_failed,
        translation_error=final.translation_error,
        helper_providers=tuple(helper_providers),
        answer_language=final.language,
        bm25_query=final.bm25_query,
        ranking_query=final.ranking_query,
        model_question=final.model_question,
        raw_output=final.raw_output,
        judgements=judgements,
    )


# --- related -------------------------------------------------------------------------------------
# Doğrudan cevap yoksa getirilen parçaların başlıkları gösterilir.
#
# Yalnız arama sırasındaki belge ve bölüm adları yazılır; parçaların içeriğinden hiçbir şey
# cevap gibi aktarılmaz.

MAX_RELATED = 4


def _heading(hit: Hit) -> str:
    chunk = hit.chunk
    return chunk.section or chunk.title


def with_related_headings(result: AskResult, hits: Sequence[Hit], language: str) -> AskResult:
    """Gerekçesiz "bulunamadı" sonucuna ve yönlendirmeye en fazla dört başlık eklenir."""
    headings = list(dict.fromkeys(_heading(hit) for hit in hits))[:MAX_RELATED]
    if isinstance(result, Redirect) and hits:
        lead = localized(Message.REDIRECT_LEAD, language)
        return Redirect(question=result.question + lead + "; ".join(headings) + ".")
    if not isinstance(result, NotFound) or result.reason or not hits:
        return result
    lead = localized(Message.RELATED_LEAD, language)
    return NotFound(reason=lead + "; ".join(headings) + ".", suggestions=result.suggestions)

"""Sohbet bağlamı: soruyu tamamlar, sonraki tura ne taşınacağını belirler."""

import asyncio
import logging
import os
import re
from dataclasses import replace
from difflib import SequenceMatcher

from visual_agent.ask.deps import AskDeps
from visual_agent.ask.intent import common_small_talk
from visual_agent.ask.language import detect_language
from visual_agent.ask.steps import AskState
from visual_agent.catalog.memory import DocumentCatalog
from visual_agent.domain.answer import VerificationStatus
from visual_agent.domain.messages import Message, localized
from visual_agent.domain.result import Answered, Clarify, ConversationContext
from visual_agent.verification.text import (
    compact_identifier,
    identifiers_in,
    is_grounded,
    turkish_lower,
)

logger = logging.getLogger(__name__)

_CONTEXT_STATUSES = (VerificationStatus.VERIFIED, VerificationStatus.PARTIAL)


def _unresolved(state: AskState) -> AskState:
    question = localized(Message.CANNOT_COMPLETE, detect_language(state.request.question))
    return replace(state, context_resolved=False, result=Clarify(question=question))


_CONTENT_WORD_RE = re.compile(r"\w{4,}")
_PLAIN_LETTERS = str.maketrans("çğöşüâîû", "cgosuaiu")
_LOOKALIKE_RATIO = 0.75
_SHARED_STEM = 4  # Türkçe ek sözcüğün sonuna gelir: "modelinde" ile "modelin" aynı köktür


def _content_words(text: str) -> set[str]:
    folded = turkish_lower(text, merge_dotless_i=True).translate(_PLAIN_LETTERS)
    return set(_CONTENT_WORD_RE.findall(folded))


def _lookalike(word: str, other: str) -> bool:
    """Yazımı benzeyen ama kökü başka sözcük ("yapılır" ile "yazılır")."""
    stem = len(os.path.commonprefix((word, other)))
    return stem < _SHARED_STEM and SequenceMatcher(None, word, other).ratio() >= _LOOKALIKE_RATIO


def _swaps_user_word(message: str, rewritten: str, previous: str) -> bool:
    """Tamamlama kullanıcının bir sözcüğünü önceki sorudaki benzer yazımlı başka bir sözcükle
    değiştirdiyse yeni soru önceki sorunun sorusuna dönüşmüştür: "Paketlemede kalibrasyon
    geçmezse ne yapılır?" → "…QCI'ya ne yazılır?". Zamirin yerine konunun adı ("bunun" → "A-100
    modelinin"), ek değişimi ve yeni sözcüğün yazım düzeltmesi sayılmaz. Bilinen sınır: önceki
    soruda geçen sözcüğü ilk harflerinde yanlış yazmak ("yazlım" → "yazılım") tetikleyebilir;
    o zaman soru yazıldığı gibi, konunun belgelerinde aranır."""
    said = _content_words(message)
    kept = _content_words(rewritten)
    brought = (kept & _content_words(previous)) - said
    return any(_lookalike(word, other) for word in said - kept for other in brought)


def _codes_in(text: str, deps: AskDeps) -> set[str]:
    """Kodlar yazılışından bağımsız karşılaştırılır; söylenen kodlar da sayılır."""
    codes = identifiers_in(text) | deps.identifiers.codes_in_speech(text)
    return {compact_identifier(code) for code in codes}


async def resolve_context(state: AskState, deps: AskDeps) -> AskState:
    """Tamamlanamayan takip sorusu tahminle aranmaz; kullanıcıya geri sorulur."""
    request = state.request
    context = request.context
    if context is None or deps.rewriter is None or common_small_talk(request.question):
        return state
    try:
        rewrite = await asyncio.wait_for(
            deps.rewriter(context.question, request.question), deps.rewrite_limit_seconds
        )
    except Exception:
        logger.warning("Takip sorusu tamamlanamadı", exc_info=True)
        return _unresolved(state)
    if not rewrite.follows:
        return state
    has_new_identifier = bool(_codes_in(request.question, deps) - _codes_in(context.question, deps))
    inherited = () if has_new_identifier else context.doc_ids
    if _swaps_user_word(request.question, rewrite.question, context.question):
        # Kullanıcının sorusu kendi başına tamdır; konunun belgelerinde olduğu gibi aranır.
        logger.info("Tamamlama kullanıcının sözcüğünü önceki sorununkiyle değiştirdi")
        return replace(state, inherited_doc_ids=inherited)
    if not is_grounded(rewrite.question, (request.question, context.question)):
        logger.warning("Tamamlanan soruda kullanıcının söylemediği değer var")
        return _unresolved(state)
    if request.on_event is not None:
        request.on_event({"type": "resolved", "question": rewrite.question})
    return replace(state, resolved_question=rewrite.question, inherited_doc_ids=inherited)


def _from_verified(state: AskState, result: Answered) -> ConversationContext | None:
    citations = [c for item in result.items if item.verified for c in item.citations]
    documents = {citation.doc_id: citation.title for citation in citations}
    if not documents:
        return None
    return ConversationContext(
        question=state.question, doc_ids=tuple(documents), titles=tuple(documents.values())
    )


def _scope_context(state: AskState, catalog: DocumentCatalog) -> ConversationContext:
    """Bağlama o turun sorusu ve kapsamı girer; her belgenin adıyla.

    Ad katalogdan, katalogda yoksa (silinmiş belge) aramadan ya da önceki bağlamdan gelir.
    Tur yeni bir kodla arandıysa kapsam kodun belgeleridir, kod çok belgede geçtiği için bütün
    belgelerde arandıysa boştur; önceki konunun belgeleri taşınmaz.
    """
    previous = state.request.context
    # İstemcinin gönderdiği bağlamda ad olmayabilir; eksik ad boş sayılır.
    known = dict(zip(previous.doc_ids, previous.titles, strict=False)) if previous else {}
    known |= {hit.chunk.doc_id: hit.chunk.title for hit in state.hits}
    scope = state.scope or ()
    titles = tuple(catalog.find_title(doc) or known.get(doc, "") for doc in scope)
    return ConversationContext(question=state.question, doc_ids=scope, titles=titles)


def next_context(state: AskState, catalog: DocumentCatalog) -> ConversationContext | None:
    """Cevaplanan turda kullanıcının sorusu bağlama girer; netleştirme soruyu bekletir.

    Belgeler yalnız doğrulanmış cümlelerin kaynaklarından gelir. Cevap gizlendiyse soru yine
    bağlama girer, belgeler o turda aranan belgelerdir: sonraki takip sorusu kullanıcının son
    sorusuyla ve o sorunun kapsamıyla tamamlanır.
    """
    result = state.result
    if isinstance(result, Answered):
        usable = result.status in _CONTEXT_STATUSES
        verified = _from_verified(state, result) if usable else None
        return verified or _scope_context(state, catalog)
    if isinstance(result, Clarify) and state.context_resolved:
        return _scope_context(state, catalog)
    return state.request.context

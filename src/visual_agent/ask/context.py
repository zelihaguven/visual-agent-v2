"""Sohbet bağlamı: soruyu tamamlar, sonraki tura ne taşınacağını belirler."""

import asyncio
import logging
import os
import re
from dataclasses import replace

from visual_agent.ask.deps import AskDeps
from visual_agent.ask.intent import common_small_talk, topic_documents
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


_WORD_RE = re.compile(r"(\w+)(?:['’]\w+)?")  # kesmeden sonraki ek sözcük sayılmaz: "RL'de"
_PLAIN_LETTERS = str.maketrans("çğöşüâîû", "cgosuaiu")
_SHARED_STEM = 4  # Türkçe ek sözcüğün sonuna gelir: "modelinde" ile "modelin" aynı köktür
# Soru sözcükleri: tamamlama sorunun biçimini kurar ("Peki dış paça?" → "… kaç?").
_QUESTION_WORDS = frozenset(
    [
        "ne",
        "neden",
        "nedir",
        "neler",
        "nelerdir",
        "kac",
        "kactir",
        "hangi",
        "hangisi",
        "hangileri",
        "nasil",
        "nerede",
        "nereden",
        "nereye",
        "nicin",
        "niye",
        "kim",
        "kimdir",
        "mi",
        "mu",
        "what",
        "which",
        "how",
        "when",
        "where",
        "who",
        "why",
    ]
)
# Önceki soruya gönderen sözcükler: zamir ve "aynı". Bunu taşıyan mesaj kendi başına tam
# değildir ("PNT-4417'de aynı değer kaç?"). Yalın "şu" yok: yazımı "su" ile aynı.
_REFERENCE_WORDS = frozenset(
    [
        "bu",
        "bunun",
        "bunu",
        "buna",
        "bunda",
        "bundan",
        "sunun",
        "sunu",
        "o",
        "onun",
        "onu",
        "ona",
        "onda",
        "ondan",
        "ayni",
        "aynisi",
        "it",
        "its",
        "this",
        "that",
        "same",
    ]
)
# Bağlantı, dolgu, nezaket, niyet fiili ("soruyorum"), yardımcı fiil ve netleştirme cevabı:
# atılması sorunun anlamını değiştirmez.
_FILLER_WORDS = _REFERENCE_WORDS | frozenset(
    [
        "peki",
        "ya",
        "ve",
        "de",
        "da",
        "ki",
        "ile",
        "icin",
        "ama",
        "acaba",
        "hani",
        "simdi",
        "lutfen",
        "bana",
        "soyler",
        "soyle",
        "soyleyin",
        "soyleyebilir",
        "misin",
        "misiniz",
        "musun",
        "musunuz",
        "tesekkurler",
        "tesekkur",
        "ederim",
        "sag",
        "ol",
        "sagol",
        "birincisi",
        "ikincisi",
        "ucuncusu",
        "dorduncusu",
        "sonuncusu",
        "ilki",
        "soruyorum",
        "sordum",
        "istiyorum",
        "diyorum",
        "dedim",
        "dedin",
        "dediniz",
        "kastediyorum",
        "kastettim",
        "and",
        "about",
        "also",
        "please",
        "the",
        "a",
        "an",
        "of",
        "for",
        "in",
        "on",
        "then",
        "ok",
        "thanks",
        "is",
        "are",
        "was",
        "were",
        "do",
        "does",
        "did",
        "be",
    ]
)
# Mesaj bunlardan biriyle başlıyorsa kullanıcı kendisi önceki soruya bağlıyor.
_FOLLOW_UP_OPENERS = (("peki",), ("ya",), ("and",), ("what", "about"), ("how", "about"))
_MIN_FIELD_WORDS = 2
_MIN_NAME_CHARS = 5  # "Bold 3" (bold3) belge adıdır; tek harfli "S S" (ss) değildir


def _words(text: str) -> list[str]:
    folded = turkish_lower(text, merge_dotless_i=True).translate(_PLAIN_LETTERS)
    return _WORD_RE.findall(folded)


def _same_stem(word: str, others: set[str]) -> bool:
    return any(len(os.path.commonprefix((word, other))) >= _SHARED_STEM for other in others)


def _drops_user_word(message: str, rewritten: str, previous: str) -> bool:
    """Tamamlama kullanıcının bir sözcüğünü attıysa ya da önceki sorudan gelen bir sözcükle
    değiştirdiyse yeni soru önceki sorunun sorusuna dönüşmüştür: "…hangi aralıkta olmalı?" →
    "…en az ne olmalı?" (günlük 2615), "…ne yapılır?" → "…QCI'ya ne yazılır?" (2260). Kısa
    sözcükler de sayılır. Sayılmaz: ek değişimi, yazım düzeltmesi (yeni sözcük önceki soruda
    yok), dolgu ve zamir, soru sözcüğü, ve tamamlamanın iki sorudan da gelmeyen bir sözcük
    getirmesi (çeviri: "height" → "yüksekliği"). Bilinen sınırlar: önceki soruda geçen sözcüğü
    ilk harflerinde yanlış yazmak ("yazlım" → "yazılım") tetikleyebilir; sözcüğü yeni bir
    sözcükle değiştiren tamamlama yakalanmaz."""
    said, kept, before = set(_words(message)), set(_words(rewritten)), set(_words(previous))
    dropped = {
        word for word in said - kept - _FILLER_WORDS - _QUESTION_WORDS if not _same_stem(word, kept)
    }
    novel = {word for word in kept - said - before if not _same_stem(word, said | before)}
    return bool(dropped) and not novel


def _complete_on_its_own(message: str, deps: AskDeps) -> bool:
    """Kendi soru sözcüğü olan, belgeyi ya da ürünü kendisi adlandıran ve sorduğu alanı
    söyleyen mesaj takip değildir ("Bold 3 Stripes'ta SPI kaç olmalı?", günlük 2623). Belge
    adı: başlık, başlıktaki kod ya da model numarası, ya da başlıkta geçen 2-4 sözcüklük öbek.
    Alan: belge adı, soru sözcüğü ve dolgu dışında en az iki sözcük ("yüklem"in yaklaşığı).
    "Peki", "Ya" gibi bağlaçla başlayan ya da zamir, "aynı" taşıyan mesajı kullanıcı kendisi
    önceki soruya bağlar."""
    words = _words(message)
    opens = any(tuple(words[: len(opener)]) == opener for opener in _FOLLOW_UP_OPENERS)
    if opens or _REFERENCE_WORDS & set(words) or not _QUESTION_WORDS & set(words):
        return False
    allowed = deps.catalog.doc_ids()
    topical = set(topic_documents(message, allowed, deps.catalog, _MIN_NAME_CHARS))
    named = set(deps.catalog.mentioned_in(message, allowed)) | (
        topical if topical != set(allowed) else set()
    )
    title_words = {word for doc in named for word in _words(deps.catalog.title(doc))}
    fields = set(words) - title_words - _QUESTION_WORDS - _FILLER_WORDS
    return bool(named) and len(fields) >= _MIN_FIELD_WORDS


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
    if _complete_on_its_own(request.question, deps):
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
    if _drops_user_word(request.question, rewrite.question, context.question):
        # Kullanıcının sorusu kendi başına tamdır; konunun belgelerinde olduğu gibi aranır.
        logger.info("Tamamlama kullanıcının bir sözcüğünü attı ya da değiştirdi")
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

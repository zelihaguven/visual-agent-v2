"""Netleştirme adayı belgeler aynı cevabı veriyorsa sormadan cevaplanır.

Model birden çok belge arasında netleştirme isterse, en üst sıradaki aday belgenin
parçalarıyla bir kez daha cevap istenir. Cevap ancak şu durumda gösterilir: her cümlesi
doğrulanır ve her alıntısı (en az birkaç kelime) diğer her aday belgenin parçalarında da
birebir geçer. O zaman bütün aday belgeler kaynak olarak gösterilir. Emin olunamayan her
durumda (kısa alıntı, komut, şekil, eksik ya da farklı metin, servis hatası) netleştirme
sorusu kalır.
"""

import logging
from collections.abc import Awaitable, Callable, Sequence

from visual_agent.ask.deps import AskDeps
from visual_agent.domain.answer import AnswerKind, ModelItem, VerificationStatus
from visual_agent.domain.result import Answered, AnsweredItem, Citation, Hit
from visual_agent.generation.openrouter import ServiceUnavailable
from visual_agent.generation.sources import (
    ParseFailure,
    build_user_message,
    parse_answer,
    to_prompt_sources,
)
from visual_agent.verification.answer import verify_answer
from visual_agent.verification.qualifier import DocumentLabels
from visual_agent.verification.quote import quote_matches
from visual_agent.verification.text import contains_token, normalize

logger = logging.getLogger(__name__)

MIN_SHARED_QUOTE_WORDS = 3

Cite = Callable[[Hit], Citation]
LanguageOf = Callable[[str], str]
Approve = Callable[[Sequence[ModelItem], Sequence[Hit]], Awaitable[bool]]
"""Hakem (açıksa): ortak cevabın cümleleri ve dayandığı parçalar; biri geçmediyse False."""


def candidate_documents(hits: Sequence[Hit], option_numbers: Sequence[int]) -> list[str]:
    """Netleştirme seçeneklerinin belgeleri, arama sırasıyla."""
    chosen = {hits[number - 1].chunk.doc_id for number in option_numbers}
    return list(dict.fromkeys(hit.chunk.doc_id for hit in hits if hit.chunk.doc_id in chosen))


def _unreliable(quote: str, hit: Hit) -> bool:
    """Alıntıdaki değeri belirsiz okunmuş parça eşleşme sayılmaz: tek belgeden gelseydi cümle
    doğrulanmazdı (en çok uyarıyla gösterilirdi, 0068), burada netleştirme kalır."""
    text = normalize(quote)
    return any(contains_token(text, normalize(t)) for t in hit.chunk.ocr_uncertain)


def _shared_hit(quote: str, hits: Sequence[Hit], language_of: LanguageOf) -> Hit | None:
    if len(quote.split()) < MIN_SHARED_QUOTE_WORDS:
        return None
    return next(
        (
            hit
            for hit in hits
            if not _unreliable(quote, hit)
            and quote_matches(quote, hit.chunk.text, language_of(hit.chunk.doc_id))
        ),
        None,
    )


def _hits_elsewhere(
    item: ModelItem, others: Sequence[Sequence[Hit]], language_of: LanguageOf
) -> list[Hit] | None:
    """Öğenin her alıntısı her diğer belgede geçiyorsa o belgelerdeki parçalar; yoksa None."""
    found: list[Hit] = []
    for hits in others:
        for quote in item.quotes:
            hit = _shared_hit(quote.text, hits, language_of)
            if hit is None:
                return None
            found.append(hit)
    return found


def shared_answer(
    content: str,
    finish: str | None,
    first: Sequence[Hit],
    others: Sequence[Sequence[Hit]],
    cite: Cite,
    language: str,
    language_of: LanguageOf,
    asked: str = "",
    previous: str = "",
    document_labels: DocumentLabels | None = None,
) -> Answered | None:
    """İlk belgeden gelen cevap bütün aday belgelerde birebir geçiyorsa cevap; yoksa None.
    document_labels: ilk belgenin bütün tablo satırı etiketleri (Kural E).

    Eşleşen parçalardan biri taramadan okunduysa cevap, tek belgeden gelseydi olacağı gibi,
    kısmen doğrulanmış kalır (rozet "Taramadan okundu")."""
    parsed = parse_answer(content, finish)
    if isinstance(parsed, ParseFailure) or parsed.kind is not AnswerKind.ANSWER:
        return None
    verification = verify_answer(
        parsed, to_prompt_sources(first, language_of), language, asked, previous, document_labels
    )
    if verification.status is not VerificationStatus.VERIFIED:
        return None
    if any(check.assumed for check in verification.items):
        # Varsayımlı cevap (sorudaki kod kaynakta yok) bu yolda uyarı ve not taşımaz; netleştirme
        # sorusu kalır (kararlar 0076).
        return None
    items = []
    for item, check in zip(parsed.items, verification.items, strict=True):
        if item.code_source_no is not None or not item.quotes:
            return None
        elsewhere = _hits_elsewhere(item, others, language_of)
        if elsewhere is None:
            return None
        own = [first[number - 1] for number in check.source_numbers]
        unique = {hit.chunk.chunk_id: cite(hit) for hit in [*own, *elsewhere]}
        items.append(
            AnsweredItem(
                text=item.text,
                citations=tuple(unique.values()),
                verified=True,
                from_ocr=any(hit.chunk.from_ocr for hit in elsewhere),
            )
        )
    scanned = any(item.from_ocr for item in items)
    status = VerificationStatus.PARTIAL if scanned else VerificationStatus.VERIFIED
    return Answered(status=status, items=tuple(items))


async def agreed_answer(
    question: str,
    language: str,
    hits: Sequence[Hit],
    documents: Sequence[str],
    deps: AskDeps,
    cite: Cite,
    asked: str = "",
    previous: str = "",
    approve: Approve | None = None,
) -> tuple[Answered | None, float]:
    """Aday belgeler aynı cevabı veriyorsa cevap ve ek isteğin maliyeti; vermiyorsa None."""
    first = [hit for hit in hits if hit.chunk.doc_id == documents[0]]
    others = [[hit for hit in hits if hit.chunk.doc_id == doc] for doc in documents[1:]]
    messages = [
        {"role": "system", "content": deps.system_prompt},
        {"role": "user", "content": build_user_message(first, question, language)},
    ]
    try:
        stream = await deps.answer_client.stream(messages)
    except ServiceUnavailable:
        logger.warning("Aday belgelerin cevabı karşılaştırılamadı; netleştirme soruluyor")
        return None, 0.0
    if stream.incomplete:
        return None, stream.cost_usd
    shared = shared_answer(
        stream.content,
        stream.finish,
        first,
        others,
        cite,
        language,
        deps.catalog.language,
        asked,
        previous,
        deps.identifiers.document_labels(hit.chunk for hit in first),
    )
    if shared is not None and approve is not None:
        parsed = parse_answer(stream.content, stream.finish)
        assert not isinstance(parsed, ParseFailure)
        if not await approve(parsed.items, first):
            return None, stream.cost_usd  # hakem geçirmedi: netleştirme sorusu kalır
    return shared, stream.cost_usd

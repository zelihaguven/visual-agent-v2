"""Soru hattının adımları. Her adım yeni bir durum döndürür."""

import asyncio
import logging
import re
import time
from collections.abc import Callable, Iterable, Sequence
from dataclasses import dataclass, field, replace

import httpx

from visual_agent.ask.agreement import agreed_answer, candidate_documents
from visual_agent.ask.deps import AskDeps, AskRequest
from visual_agent.ask.language import detect_language
from visual_agent.ask.streaming import StreamAssembler, judgeable
from visual_agent.domain.answer import (
    AnswerKind,
    ItemCheck,
    ModelAnswer,
    ModelItem,
    VerificationStatus,
)
from visual_agent.domain.document import Chunk, ChunkKind
from visual_agent.domain.messages import Message, hidden_notice, localized
from visual_agent.domain.result import (
    JUDGE_PREFIX,
    JUDGE_VETO,
    Answered,
    AnsweredItem,
    AskResult,
    Citation,
    Clarify,
    ClarifyChoice,
    Failed,
    Hit,
    Judgement,
    NotFound,
    Redirect,
)
from visual_agent.generation.helpers import Judge
from visual_agent.generation.openrouter import AttemptRecord, ServiceUnavailable, StreamCallbacks
from visual_agent.generation.sources import (
    ParseFailure,
    build_user_message,
    distinct_names,
    parse_answer,
    to_prompt_sources,
)
from visual_agent.verification.answer import (
    ABSENCE_CLAIM,
    Sources,
    answer_assumption,
    code_source_number,
    safe_clarify_question,
    verify_answer,
    warn_assumed,
)
from visual_agent.verification.qualifier import DocumentLabels
from visual_agent.verification.text import identifiers_in, marked_tokens, normalize

logger = logging.getLogger(__name__)

_MAX_EXACT_CHUNKS_PER_IDENTIFIER = 2
_MIN_CLARIFY_DOCUMENTS = 2
_MAX_CLARIFY_DOCUMENTS = 4
"""Netleştirmede en çok bu kadar belge düğmesi; sorudaki kod da en çok bu kadar belgeye daraltır
(kapsam netleştirilebilir kalır)."""


Translation = tuple[str, bool, str | None]
"""BM25 sorgusu, çevirinin denenip denenmediği ve düştüyse nedeni (`_translation_error`)."""


@dataclass
class JudgeRun:
    """Bir cevabın hakem çağrıları: cümle hazır olur olmaz başlar; akış ve doğrulama adımı aynı
    kararı kullanır. Aynı cümle (yazımı normalleştirilmiş) bir kez sorulur, ilk alıntılarıyla:
    cümle bir alıntıyla veto edilip başka alıntıyla gösterilemez."""

    judge: Judge
    question: str
    hits: Sequence[Hit]
    tasks: dict[str, "asyncio.Task[Judgement]"] = field(default_factory=dict)

    def start(self, item: ModelItem) -> "asyncio.Task[Judgement]":
        key = normalize(item.text)
        if key not in self.tasks or self.tasks[key].cancelled():
            call = self.judge(self.question, item, self.hits)
            self.tasks[key] = asyncio.ensure_future(call)
        return self.tasks[key]

    def cancel_pending(self) -> None:
        """Cevap bitti ya da istek kesildi: kararı beklenmeyen çağrılar (sıfırlanan denemenin
        cümleleri, kopan istemci) sürmez; kayda da girmez."""
        for task in self.tasks.values():
            task.cancel()

    def judgements(self) -> tuple[Judgement, ...]:
        done = (task for task in self.tasks.values() if task.done() and not task.cancelled())
        return tuple(task.result() for task in done)


@dataclass(frozen=True)
class AskState:
    request: AskRequest
    language: str = "tr"
    allowed: tuple[str, ...] = ()
    scope: tuple[str, ...] | None = None
    exact_chunks: tuple[Chunk, ...] = ()
    hits: tuple[Hit, ...] = ()
    answer: ModelAnswer | None = None
    cost_usd: float = 0.0
    provider: str | None = None
    first_verified_seconds: float | None = None
    result: AskResult | None = None
    resolved_question: str | None = None
    inherited_doc_ids: tuple[str, ...] = ()
    scope_inherited: bool = False
    scope_narrowed: bool = False
    context_resolved: bool = True
    translation: "asyncio.Task[Translation] | None" = None
    """Niyet adımında erken başlatılan sorgu çevirisi; arama adımı sonucunu bekler."""
    translate_seconds: float | None = None
    """Aramanın çeviriyi beklediği süre (çeviri erken başladıysa çağrının tamamı değil)."""
    translation_failed: bool = False
    translation_error: str | None = None
    bm25_query: str | None = None
    """BM25'e giden sorgu (çeviri yapıldıysa çevrilmiş hali); teşhis için kayda girer."""
    ranking_query: tuple[str, str] | None = None
    """Belge düğmesinde öbekleri çıkarılmış sıralama sorguları (yoğun, BM25); teşhis için."""
    model_question: str | None = None
    """Cevap modeline giden soru metni (çeviri değil, özgün ya da tamamlanmış soru)."""
    raw_output: str | None = None
    """Cevap modelinin ham çıktısı, alıntılar dahil; teşhis için kayda girer."""
    provider_attempts: int = 0
    provider_seconds: float = 0.0
    provider_errors: tuple[tuple[str, str], ...] = ()
    judge_runs: tuple[JudgeRun, ...] = ()
    """Hakem açıksa bu sorunun hakem çağrıları; ilki modele giden kaynaklarla."""

    @property
    def question(self) -> str:
        return self.resolved_question or self.request.question


def _citation(hit: Hit) -> Citation:
    """Sayfalı parçada bölüm yolu konumda değil parçadadır (PDF); arayüz konumdan okur."""
    chunk = hit.chunk
    location = chunk.location
    if location.section is None and chunk.section:
        location = location.model_copy(update={"section": chunk.section})
    return Citation(
        chunk_id=chunk.chunk_id, doc_id=chunk.doc_id, title=chunk.title, location=location
    )


def _search_domain(state: AskState) -> tuple[str, ...]:
    return state.scope if state.scope is not None else state.allowed


def _exact_chunks(identifiers: Sequence[str], state: AskState, deps: AskDeps) -> tuple[Chunk, ...]:
    """Kodu kendi metninde taşıyan parçalar kaynakların başına eklenir.

    Başlıkta ya da bölüm adında geçen kod ("PNT-1162 ölçü tablosu"), metninde kod geçmeyen
    satırları öne geçirmez; kodun hangi belgede olduğu kararı ise başlık dahil verilir. Aranan
    belgelerden birinin adı olan kod yalnız kapsamı belirler.
    """
    domain = _search_domain(state)
    chunks: dict[str, Chunk] = {}
    for identifier in identifiers:
        if deps.catalog.is_document_name(identifier, domain):
            continue
        found = deps.identifiers.chunks_naming(identifier, domain)
        ordered = sorted(found, key=lambda chunk: chunk.kind is not ChunkKind.TABLE_ROW)
        for chunk in ordered[:_MAX_EXACT_CHUNKS_PER_IDENTIFIER]:
            chunks.setdefault(chunk.chunk_id, chunk)
    return tuple(chunks.values())


def _code_not_found(missing: Sequence[str], state: AskState, deps: AskDeps) -> NotFound:
    suggested = tuple(
        dict.fromkeys(
            doc_id
            for identifier in missing
            for doc_id in deps.identifiers.documents_with(identifier)
            if doc_id in state.allowed
        )
    )
    codes = ", ".join(item.upper() for item in missing)
    choices = _choices(suggested[:_MAX_CLARIFY_DOCUMENTS], suggested, deps)
    if suggested and state.scope_inherited:
        # Kod başka belgede var; arayüz "bu belgede yok" der ve "Tüm belgelerde ara" önerir.
        return NotFound(reason="", suggestions=choices)
    # Kod kapsam dışındaki bir belgede varsa (seçilen, adı geçen ya da önceki turun belgesi)
    # "belgelerde geçmiyor" denmez; o belge düğme olarak önerilir.
    message = Message.CODE_NOT_IN_SELECTED if suggested else Message.CODE_NOT_FOUND
    return NotFound(reason=localized(message, state.language, codes=codes), suggestions=choices)


def _context_documents_gone(
    state: AskState, deps: AskDeps, allowed: Sequence[str], explicit: Sequence[str]
) -> bool:
    """Takip sorusunun belgelerinin hepsi gitti ve kullanıcı yeni belge ya da kod söylemedi.

    Tamamlanan soru kodu bağlamdan taşıdığı için yalnız kullanıcının kendi mesajına bakılır.
    """
    if not state.inherited_doc_ids or explicit:
        return False
    if any(doc in allowed for doc in state.inherited_doc_ids):
        return False
    own = state.request.question
    if deps.catalog.mentioned_in(own, allowed):
        return False
    return not (identifiers_in(own) or deps.identifiers.codes_in_speech(own))


async def resolve_scope(state: AskState, deps: AskDeps) -> AskState:
    """Kapsamı belirler; kod hiçbir yerde yoksa arama ve model çalışmadan durur."""
    request = state.request
    allowed = deps.catalog.doc_ids()
    mentioned = deps.catalog.mentioned_in(state.question, allowed)
    explicit = tuple(doc for doc in request.doc_ids or () if doc in allowed)
    inherited = tuple(doc for doc in state.inherited_doc_ids if doc in allowed)
    scope = explicit or mentioned or inherited or None
    if _context_documents_gone(state, deps, allowed, explicit):
        return replace(
            state,
            allowed=allowed,
            scope=state.inherited_doc_ids,
            result=Clarify(
                question=localized(Message.CONTEXT_GONE, detect_language(state.question))
            ),
        )
    current = replace(
        state,
        language=detect_language(state.question),
        allowed=allowed,
        scope=scope,
        scope_inherited=bool(inherited) and not explicit and not mentioned,
    )
    identifiers = sorted(
        identifiers_in(state.question) | deps.identifiers.codes_in_speech(state.question)
    )
    domain = _search_domain(current)
    missing = [item for item in identifiers if not deps.identifiers.lookup(item, domain)]
    if missing and len(missing) == len(identifiers):
        return replace(current, result=_code_not_found(missing, current, deps))
    if scope is None and not request.all_documents:
        narrowed = _code_documents(identifiers, allowed, deps)
        current = replace(current, scope=narrowed, scope_narrowed=narrowed is not None)
    return replace(current, exact_chunks=_exact_chunks(identifiers, current, deps))


def _code_documents(
    identifiers: Sequence[str], allowed: Sequence[str], deps: AskDeps
) -> tuple[str, ...] | None:
    """Sorudaki kodların geçtiği belgeler: arama bunlara daralır.

    Netleştirme düğmesi sınırından çok belgede geçen kod (ortak bileşen kodu, ör. bütün tech
    pack'lerdeki iplik) daraltmaz; daraltan kodların belgeleri birleşir, birleşim de sınırı
    aşarsa ya da hiçbir kod daraltmıyorsa kapsam bütün belgeler kalır (None).
    """
    found: set[str] = set()
    for identifier in identifiers:
        having = {doc for doc in deps.identifiers.documents_with(identifier) if doc in allowed}
        if len(having) <= _MAX_CLARIFY_DOCUMENTS:
            found |= having
    documents = tuple(doc for doc in allowed if doc in found)  # katalog sırası
    return documents if 0 < len(documents) <= _MAX_CLARIFY_DOCUMENTS else None


async def _bm25_query(state: AskState, deps: AskDeps) -> Translation:
    """Çeviri yalnız soru dili ile belge dilleri farklıysa yapılır; denenip denenmediği ve
    düşüp düşmediği ayrıca döner. Düşen çeviride arama özgün soruyla yapılır: başka dildeki
    belgede zayıflar."""
    question = state.question
    targets = deps.catalog.languages(_search_domain(state))
    if deps.translator is None or all(target == state.language for target in targets):
        return question, False, None
    try:
        translated = await asyncio.wait_for(
            deps.translator(question, state.language, targets), deps.translation_limit_seconds
        )
    except Exception as error:
        logger.warning("Sorgu çevirisi kullanılamadı; özgün soruyla aranıyor", exc_info=True)
        return question, True, _translation_error(error, deps.translation_limit_seconds)
    return translated, True, None


_MAX_ERROR_CHARS = 200


def _translation_error(error: Exception, limit: float) -> str:
    """Soru günlüğü için düşme nedeni: zaman aşımı ya da istisna sınıfı ve kısa mesajı; HTTP
    hatasında durum kodu ve OpenRouter'ın bildirdiği sağlayıcı."""
    if isinstance(error, TimeoutError):
        return f"zaman aşımı ({limit:g} sn)"
    text = f"{type(error).__name__}: {error}"
    if isinstance(error, httpx.HTTPStatusError):
        try:
            metadata = error.response.json().get("error", {}).get("metadata") or {}
        except ValueError:
            metadata = {}
        if provider := metadata.get("provider_name"):
            text += f" (sağlayıcı: {provider})"
    return text[:_MAX_ERROR_CHARS]


def start_translation(state: AskState, deps: AskDeps) -> "asyncio.Task[Translation]":
    """Çeviriyi beklemeden başlatır: niyet sınıflandırıcısı da yardımcı modele ayrı bir çağrıdır
    ve ikisi art arda beklenince cevap gecikir."""
    return asyncio.create_task(_bm25_query(state, deps))


def _with_exact_chunks(state: AskState, found: Sequence[Hit], top_k: int) -> tuple[Hit, ...]:
    exact = [Hit(chunk=chunk, score=1.0) for chunk in state.exact_chunks]
    known = {hit.chunk.chunk_id for hit in exact}
    return tuple([*exact, *(hit for hit in found if hit.chunk.chunk_id not in known)][:top_k])


_RELATIVE_RE = re.compile(
    r"\b(increments?|incremental|delta|deltas|differences?|fark(?:lar|ı|i)?|artış(?:lar|ı)?)\b",
    re.IGNORECASE,
)
"""Tablo notu değerlerin bir başka değere göre fark olduğunu söylüyor ("Grade Rule Display:
Increment"). Bu satırların sayısı ölçü değil, bedenler arası farktır. Yalnız tablo notuna bakılır:
"Incremental Updates" gibi bir başlığın altındaki metin fark değildir."""


_FILTER_CANDIDATES = 20
"""Fark filtresi kaynaklar 8'e kesilmeden önce bu kadar adaya uygulanır: ayıklanan satırın
yerine sıradaki parça girer. Hibrit aramanın birleştirdiği parça sayısıyla aynı
(`hybrid._FUSED_K`); filtre bir şey ayıklamazsa ilk 8 eskisiyle birebir aynıdır."""

ChunkOf = Callable[[str], Chunk | None]


def _same_table(row: Chunk, other: Chunk | None) -> bool:
    """Sayfadaki tablo satırları tablonun kutusunu taşır: aynı sayfa ve aynı ilk kutu aynı
    tablodur."""
    return (
        other is not None
        and other.kind is ChunkKind.TABLE_ROW
        and other.location.page == row.location.page
        and other.location.boxes[:1] == row.location.boxes[:1]
    )


def _is_note_row(last: Chunk, previous: Chunk | None, row: Chunk) -> bool:
    """Fark ifadesi yalnız son satırdaysa o satır nottur. Önceki satırda da geçiyorsa ifade bir
    sütun adıdır ("Fark: 2" her satırda yazılı): tablo fark tablosu sayılmaz. Tek satırlı tabloda
    not satırı ayırt edilemez."""
    return (
        previous is not None
        and _same_table(row, previous)
        and bool(_RELATIVE_RE.search(last.text))
        and not _RELATIVE_RE.search(previous.text)
    )


def _table_note(row: Chunk, chunk_of: ChunkOf) -> str:
    """Satırın tablo notu. Boşsa ve satır sayfada bir tablodaysa not komşu parçadan okunur: sayfa
    okuyucusu notu tablonun son satırı ya da tablodan hemen sonra aynı sayfada ayrı bir metin
    olarak verebiliyor. Okuyucu notu satıra yazdığında bu arama devreden çıkar.

    Parça kimliği "belge:sıra"dır; sonraki parça sıra + 1'dir.
    """
    if row.table_note or row.kind is not ChunkKind.TABLE_ROW:
        return row.table_note
    doc_id, _, position = row.chunk_id.rpartition(":")
    if row.location.page is None or not row.location.boxes or not position.isdigit():
        return ""
    index, last = int(position), row
    while (following := chunk_of(f"{doc_id}:{index + 1}")) is not None and _same_table(
        row, following
    ):
        index, last = index + 1, following
    if _is_note_row(last, chunk_of(f"{doc_id}:{index - 1}"), row):
        return last.text
    after = chunk_of(f"{doc_id}:{index + 1}")
    if (
        after is not None
        and after.kind is ChunkKind.TEXT
        and after.location.page == row.location.page
    ):
        return after.text
    return ""


def _without_relative_tables(
    question: str, hits: Sequence[Hit], chunk_of: ChunkOf
) -> tuple[Hit, ...]:
    """Fark tablosunun satırları, soru farkı sormuyorsa kaynak olmaz: model farkı değer diye
    verebiliyor ve alıntı kaynakta birebir olduğu için doğrulama bunu yakalayamıyor (karar
    0006)."""
    if _RELATIVE_RE.search(question):
        return tuple(hits)
    return tuple(hit for hit in hits if not _RELATIVE_RE.search(_table_note(hit.chunk, chunk_of)))


async def retrieve(state: AskState, deps: AskDeps) -> AskState:
    """Arama daima kapsamla sınırlıdır: katalogda yalnız hazır belgeler vardır."""
    domain = _search_domain(state)
    if not domain:
        return replace(state, result=NotFound())
    started = time.perf_counter()
    bm25_query, tried, error = await (state.translation or _bm25_query(state, deps))
    waited = time.perf_counter() - started if tried else None
    state = replace(
        state,
        translate_seconds=waited,
        translation_failed=error is not None,
        translation_error=error,
        bm25_query=bm25_query,
    )
    query, ranked_bm25 = state.question, bm25_query
    if state.request.doc_ids and len(domain) == 1:
        # Belge düğmeyle seçildi: ürün adı ve sayfa üst bilgisi belge içinde ayırt edici değil.
        query = deps.identifiers.without_repeated_phrases(query, domain[0])
        ranked_bm25 = deps.identifiers.without_repeated_phrases(bm25_query, domain[0])
        if (query, ranked_bm25) != (state.question, bm25_query):
            state = replace(state, ranking_query=(query, ranked_bm25))
    candidates = max(deps.top_k, _FILTER_CANDIDATES)
    found = await deps.retriever.search(query, ranked_bm25, domain, candidates)
    hits = _without_relative_tables(
        state.question, _with_exact_chunks(state, found, candidates), deps.identifiers.chunk
    )[: deps.top_k]
    if not hits:
        return replace(state, result=NotFound())
    if state.request.on_event is not None:
        sources = [_citation(hit).model_dump(mode="json") for hit in hits]
        state.request.on_event({"type": "sources", "sources": sources})
    return replace(state, hits=hits)


def user_text(state: AskState) -> tuple[str, str]:
    """Kullanıcının kendi metni: bu turun sorusu ve önceki turdan yalnız kullanıcıdan geldiği
    denetlenmiş sözcükler (kod, sayı, beden; is_grounded). Modelin tamamladığı soru girmez."""
    context = state.request.context
    previous = sorted(marked_tokens(context.question)) if context is not None else []
    return state.request.question, " ".join(previous)


def document_labels(hits: Sequence[Hit], deps: AskDeps) -> DocumentLabels:
    """Kaynakların belgelerindeki bütün tablo satırı etiketleri: Kural E öneksiz etiketi
    ("Size Range") modele gitmeyen satırda da bulur."""
    return deps.identifiers.document_labels(hit.chunk for hit in hits)


def _stream_callbacks(
    state: AskState, sources: Sources, deps: AskDeps
) -> tuple[StreamAssembler | None, StreamCallbacks | None]:
    if state.request.on_event is None:
        return None, None
    assembler = StreamAssembler(
        sources,
        state.language,
        state.request.on_event,
        *user_text(state),
        document_labels=document_labels(state.hits, deps),
        judging=state.judge_runs[0].start if state.judge_runs else None,
    )
    return assembler, StreamCallbacks(
        on_delta=assembler.feed, may_retry=assembler.may_retry, on_reset=assembler.reset
    )


def _partial_result(
    assembler: StreamAssembler, hits: Sequence[Hit], sources: Sources, language: str
) -> Answered:
    return Answered(
        status=VerificationStatus.PARTIAL,
        items=tuple(
            _answered_item(item, check, hits, sources, language)
            for item, check in assembler.verified
        ),
        problems=(localized(Message.INCOMPLETE, language),),
    )


def _with_attempts(state: AskState, attempts: Sequence[AttemptRecord]) -> AskState:
    """Sağlayıcı yedeğine düşüldü mü, hangi sağlayıcı neden düştü, toplam ne kadar bekletti."""
    return replace(
        state,
        provider_attempts=len(attempts),
        provider_seconds=sum(attempt.seconds for attempt in attempts),
        provider_errors=tuple((attempt.provider, attempt.error) for attempt in attempts),
    )


async def generate(state: AskState, deps: AskDeps) -> AskState:
    state = replace(state, model_question=state.question)
    if deps.judge is not None:
        state = replace(state, judge_runs=(JudgeRun(deps.judge, state.question, state.hits),))
    citations = tuple(_citation(hit) for hit in state.hits)
    messages = [
        {"role": "system", "content": deps.system_prompt},
        {
            "role": "user",
            "content": build_user_message(state.hits, state.question, state.language),
        },
    ]
    sources = to_prompt_sources(state.hits, deps.catalog.language)
    assembler, callbacks = _stream_callbacks(state, sources, deps)
    try:
        stream = await deps.answer_client.stream(messages, callbacks)
        if assembler is not None:
            await assembler.settle()
    except ServiceUnavailable as error:
        logger.exception("Cevap servisine ulaşılamadı")
        return replace(
            _with_attempts(state, error.attempts),
            result=Failed(
                reason=localized(Message.SERVICE_DOWN, state.language), citations=citations
            ),
        )
    finally:
        for run in state.judge_runs:
            run.cancel_pending()
    current = replace(
        _with_attempts(state, stream.attempts),
        cost_usd=stream.cost_usd,
        provider=stream.provider,
        first_verified_seconds=assembler.first_verified_seconds if assembler else None,
        raw_output=stream.content,
    )
    if stream.incomplete and assembler is not None:
        assembler.interrupted()
        return replace(
            current, result=_partial_result(assembler, state.hits, sources, state.language)
        )
    parsed = parse_answer(stream.content, stream.finish)
    if isinstance(parsed, ParseFailure):
        logger.warning("Model çıktısı okunamadı: %s %s", parsed.reason, parsed.detail)
        failed = Failed(reason=localized(Message.MODEL_FAILED, state.language), citations=citations)
        return replace(current, result=failed)
    return replace(current, answer=parsed)


def _hit_at(number: int, hits: Sequence[Hit]) -> Hit | None:
    return hits[number - 1] if 1 <= number <= len(hits) else None


def _answered_item(
    item: ModelItem, check: ItemCheck, hits: Sequence[Hit], sources: Sources, language: str
) -> AnsweredItem:
    numbers = [n for n in check.source_numbers if 1 <= n <= len(hits)]
    number = code_source_number(item, sources)
    code_hit = _hit_at(number, hits) if number is not None else None
    return AnsweredItem(
        text=item.text,
        citations=tuple(_citation(hits[number - 1]) for number in dict.fromkeys(numbers)),
        verified=check.ok,
        from_ocr=check.from_ocr,
        code=code_hit.chunk.text if check.ok and code_hit is not None else None,
        problems=check.problems,
        source_quote=check.quote,
        notice=""
        if check.ok
        else hidden_notice(language, bool(numbers), check.from_ocr, check.warned),
        warned=check.warned,
    )


def _relevant_documents(documents: Sequence[str], state: AskState, deps: AskDeps) -> list[str]:
    """Soruda bir kod ya da belge adı geçiyorsa yalnız onu taşıyan aday belgeler seçenek olur:
    model, soruda adı geçmeyen bir ürünün kaynağını da seçenek gösterebiliyor. Soru hiçbir
    adayı adlandırmıyorsa adayların hepsi kalır."""
    codes = identifiers_in(state.question) | deps.identifiers.codes_in_speech(state.question)
    named = set(deps.catalog.mentioned_in(state.question, documents))
    named.update(doc for doc in documents for code in codes if deps.identifiers.lookup(code, [doc]))
    return [doc for doc in documents if doc in named] or list(documents)


def _clarification(
    answer: ModelAnswer, documents: Sequence[str], state: AskState, deps: AskDeps
) -> Clarify:
    """Aday belgeler (en az iki; azı `_answer_without_asking`) düğme olur: kapsam kullanıcı
    tarafından seçilmemişse. Üst sınır yok; aday sayısı arama sonucu sayısıyla sınırlıdır."""
    show_choices = not state.request.doc_ids
    return Clarify(
        question=safe_clarify_question(
            answer.clarify.question if answer.clarify else "", state.question, state.language
        ),
        options=_choices(documents, [hit.chunk.doc_id for hit in state.hits], deps)
        if show_choices
        else (),
    )


def _choices(
    documents: Sequence[str], ordered: Sequence[str], deps: AskDeps
) -> tuple[ClarifyChoice, ...]:
    """Düğme etiketi modele giden adla aynı kuraldan: aynı adlı belgeler "Föy", "Föy (2)";
    numara `ordered` sırasından (kaynaklar ya da öneriler), model kaynakları bu sırayla görür."""
    names = distinct_names((doc_id, deps.catalog.title(doc_id)) for doc_id in ordered)
    return tuple(
        ClarifyChoice(doc_id=doc_id, label=names.get(doc_id, deps.catalog.title(doc_id)))
        for doc_id in documents
    )


def _without_repeats(items: Iterable[AnsweredItem]) -> tuple[AnsweredItem, ...]:
    """Model aynı doğrulanmış cümleyi tekrar yazarsa bir kez gösterilir; kaynakları birleşir.
    Tekrar cevabı başarısız saymaz: cümle doğrulanmıştır."""
    kept: list[AnsweredItem] = []
    first: dict[str, int] = {}
    for item in items:
        key = normalize(item.text)
        if not item.verified or key not in first:
            if item.verified:
                first[key] = len(kept)
            kept.append(item)
            continue
        earlier = kept[first[key]]
        known = {citation.chunk_id for citation in earlier.citations}
        added = tuple(c for c in item.citations if c.chunk_id not in known)
        kept[first[key]] = earlier.model_copy(update={"citations": (*earlier.citations, *added)})
    return tuple(kept)


def _hidden_by_judge(check: ItemCheck, judgement: Judgement) -> ItemCheck:
    source = f" (kaynak {judgement.source_no})" if judgement.source_no else ""
    kind = JUDGE_VETO if judgement.status == "veto" else JUDGE_PREFIX + judgement.status
    detail = f"{judgement.reason}{source}".strip()
    problem = f"{kind}: {detail}" if detail else kind
    return check.model_copy(update={"ok": False, "problems": (*check.problems, problem)})


async def _judged(
    run: JudgeRun, items: Sequence[ModelItem], checks: Sequence[ItemCheck]
) -> tuple[ItemCheck, ...]:
    """Doğrulayıcıdan geçen ve tek sorunu belirsiz okuma olan cümleler hakeme paralel gider;
    başka sorunla gizlenen cümleye istek gitmez. Hakemin geçirmediği cümle gizlenir: veto, süre
    aşımı ve hata. Belirsiz okunan cümle hakemden geçerse uyarıyla gösterilir (0068)."""
    sent = [index for index, check in enumerate(checks) if judgeable(items[index], check)]
    judgements = await asyncio.gather(*(run.start(items[index]) for index in sent))
    judged = list(checks)
    for index, judgement in zip(sent, judgements, strict=True):
        if judgement.hides:
            judged[index] = _hidden_by_judge(checks[index], judgement)
        elif not checks[index].ok:
            judged[index] = checks[index].model_copy(update={"warned": True})
    return tuple(judged)


# İstem "değerler farklıysa sor" der, ikinci çağrının şeması sormaya izin vermez; talimatsız model
# "bulunamadı" seçiyordu (V3 6i). İstem dosyası ve ilk çağrı değişmez.
_NO_CLARIFY_NOTE = (
    "<not>Bu çağrıda netleştirme sorulamaz. Değerler koşula göre (ürün, marka grubu, seviye, "
    "sayfa) farklıysa her değeri kendi koşuluyla birlikte ayrı bir cümlede yaz. Kaynakta "
    "olmayanı yazma.</not>"
)


async def _answer_without_asking(state: AskState, deps: AskDeps) -> AskState:
    """Seçenekleri tek belgeye düşen netleştirme gösterilmez (düğmesi olmaz; kararlar 0070). Aynı
    kaynaklarla, şemasında netleştirme türü olmayan istemciye bir kez daha sorulur; cevap
    herkesinki gibi doğrulanır. Cevap çıkmazsa sonuç "bulunamadı" değil yönlendirmedir:
    kullanıcı soruyu daraltıp yeniden sorar. Kullanıcının elle seçtiği tek belgede de böyledir."""
    redirect = Redirect(question=localized(Message.REDIRECT, state.language))
    if deps.answer_only_client is None:
        return replace(state, result=redirect)
    user = build_user_message(state.hits, state.question, state.language)
    messages = [
        {"role": "system", "content": deps.system_prompt},
        {"role": "user", "content": f"{user}\n\n{_NO_CLARIFY_NOTE}"},
    ]
    try:
        stream = await deps.answer_only_client.stream(messages)
    except ServiceUnavailable:
        logger.warning("Netleştirme yerine cevap istenemedi; yönlendirme")
        return replace(state, result=redirect)
    state = replace(
        state,
        cost_usd=state.cost_usd + stream.cost_usd,
        raw_output=f"{state.raw_output}\n{stream.content}",
    )
    parsed = parse_answer(stream.content, stream.finish)
    if stream.incomplete or isinstance(parsed, ParseFailure) or parsed.kind is AnswerKind.CLARIFY:
        return replace(state, result=redirect)
    final = await verify(replace(state, answer=parsed), deps)
    return replace(final, result=redirect) if isinstance(final.result, NotFound) else final


async def verify(state: AskState, deps: AskDeps) -> AskState:
    assert state.answer is not None
    answer = state.answer
    sources = to_prompt_sources(state.hits, deps.catalog.language)
    verification = verify_answer(
        answer,
        sources,
        state.language,
        *user_text(state),
        document_labels=document_labels(state.hits, deps),
    )
    if verification.status is VerificationStatus.NOT_FOUND:
        return replace(state, result=NotFound())
    if verification.status is VerificationStatus.CLARIFY:
        documents = _relevant_documents(
            candidate_documents(state.hits, verification.clarify_options), state, deps
        )
        if len(documents) < _MIN_CLARIFY_DOCUMENTS:
            return await _answer_without_asking(state, deps)
        asked, previous = user_text(state)
        runs: list[JudgeRun] = []

        async def approve(items: Sequence[ModelItem], hits: Sequence[Hit]) -> bool:
            assert deps.judge is not None
            runs.append(JudgeRun(deps.judge, state.question, hits))
            judgements = await asyncio.gather(*(runs[-1].start(item) for item in items))
            return not any(judgement.hides for judgement in judgements)

        agreed, cost = await agreed_answer(
            state.question,
            state.language,
            state.hits,
            documents,
            deps,
            _citation,
            asked=asked,
            previous=previous,
            approve=approve if deps.judge is not None else None,
        )
        result = agreed or _clarification(answer, documents, state, deps)
        return replace(
            state,
            result=result,
            cost_usd=state.cost_usd + cost,
            judge_runs=(*state.judge_runs, *runs),
        )
    if answer.kind is not AnswerKind.ANSWER:
        citations = tuple(_citation(hit) for hit in state.hits)
        failed = Failed(reason=localized(Message.MODEL_FAILED, state.language), citations=citations)
        return replace(state, result=failed)
    checks = verification.items
    if checks and all(ABSENCE_CLAIM in check.problems for check in checks):
        # Cevabın tamamı "belgede yok" diyor: bu iddia yalnız "bulunamadı" olarak verilir.
        problems = tuple(dict.fromkeys(p for check in checks for p in check.problems))
        return replace(state, result=NotFound(problems=problems))
    if state.judge_runs:
        checks = await _judged(state.judge_runs[0], answer.items, checks)
    checks = tuple(warn_assumed(check) for check in checks)
    by_judge = tuple(p for check in checks for p in check.problems if p.startswith(JUDGE_PREFIX))
    items = _without_repeats(
        _answered_item(item, check, state.hits, sources, state.language)
        for item, check in zip(answer.items, checks, strict=True)
    )
    shown = [check for check in checks if check.ok or check.warned]
    # Gösterilen cümle yoksa uyarılacak cevap da yoktur.
    assumption = answer_assumption(
        (code for check in shown for code in check.assumed), state.language
    )
    status = VerificationStatus.FAILED if by_judge else verification.status
    result = Answered(
        # Varsayımla verilen cevap "doğrulandı" rozeti almaz; varsayımlı cümle uyarıyla gösterilir.
        status=VerificationStatus.PARTIAL
        if assumption and status is VerificationStatus.VERIFIED
        else status,
        items=items,
        has_conflict=answer.has_conflict,
        problems=(*verification.problems, *by_judge),
        assumption=assumption,
    )
    return replace(state, result=result)

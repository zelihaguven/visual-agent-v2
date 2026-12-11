"""Netleştirme adayları aynı cevabı veriyorsa sormadan cevaplanır; emin olunamazsa sorulur."""

import asyncio
import json
from collections.abc import Sequence
from dataclasses import dataclass, field, replace

from apps.api.main import _log_kind, _result_payload
from tests.test_ask_pipeline import FakeRetriever, ask, chunk, make_deps
from visual_agent.ask.clients import without_clarify
from visual_agent.ask.deps import AskRequest
from visual_agent.ask.orchestrator import answer_question
from visual_agent.catalog.identifiers import build_identifier_index
from visual_agent.domain.answer import ModelItem
from visual_agent.domain.document import Chunk, ChunkKind, DocumentMeta
from visual_agent.domain.result import Answered, Clarify, Hit, Judgement, Redirect
from visual_agent.generation.openrouter import ServiceUnavailable, StreamCallbacks, StreamResult
from visual_agent.generation.prompts import load_answer_schema

SHARED = "Right click on the order and select Change delivery date."
CLARIFY = {
    "tur": "netlestirme",
    "netlestirme": {"soru": "Hangisi?", "secenekler": [{"kaynak_no": 1}, {"kaynak_no": 2}]},
    "cevap": [],
}


def _answer(quote: str, text: str = "Siparişe sağ tıklayıp Change delivery date seçilir.") -> dict:  # type: ignore[type-arg]
    return {
        "tur": "cevap",
        "cevap": [{"alintilar": [{"kaynak_no": 1, "metin": quote}], "metin": text}],
        "celiski_var": False,
    }


@dataclass
class SequenceClient:
    """Her çağrıda sıradaki cevabı döndürür; hata nesnesi gelirse onu fırlatır."""

    replies: list[object]
    calls: list[Sequence[dict[str, str]]] = field(default_factory=list)

    async def stream(
        self, messages: Sequence[dict[str, str]], callbacks: StreamCallbacks | None = None
    ) -> StreamResult:
        self.calls.append(messages)
        reply = self.replies[min(len(self.calls), len(self.replies)) - 1]
        if isinstance(reply, Exception):
            raise reply
        if isinstance(reply, StreamResult):
            return reply
        return StreamResult(
            content=json.dumps(reply),
            provider="p",
            finish="stop",
            cost_usd=0.001,
            attempts=(),
        )


def _text(chunk_id: str, doc_id: str, text: str) -> Chunk:
    return chunk(chunk_id, doc_id, text, ChunkKind.TEXT)


def _ask(client: SequenceClient, hits: list[Chunk]):  # type: ignore[no-untyped-def]
    deps = make_deps(client, FakeRetriever(hits=hits))  # type: ignore[arg-type]
    for doc_id in "de":
        deps.catalog.add(DocumentMeta(doc_id=doc_id, title=f"Belge {doc_id}"))
    return ask(deps, "Teslim tarihini nasıl değiştiririm?")


TWO_SAME = [
    _text("a:1", "a", f"Planning board. {SHARED}"),
    _text("b:1", "b", f"Low level board. {SHARED}"),
]


def test_candidate_read_from_a_scan_keeps_the_answer_partially_verified() -> None:
    """Diğer belgede eşleşen parça sayfa okuyucusundan (taramadan) geldiyse cevap verilir ama
    "doğrulandı" olmaz: taranmış kaynağın durumu ve rozeti korunur. Dijital eşleşme (aşağıdaki
    test) "doğrulandı" kalır."""
    scanned = TWO_SAME[1].model_copy(update={"from_ocr": True})

    outcome = _ask(SequenceClient([CLARIFY, _answer(SHARED)]), [TWO_SAME[0], scanned])

    assert isinstance(outcome.result, Answered)
    assert outcome.result.status.value == "partial"
    item = outcome.result.items[0]
    assert item.verified and item.from_ocr and not outcome.result.problems
    assert [c.doc_id for c in item.citations] == ["a", "b"]


def test_scanned_candidate_with_an_uncertain_value_in_the_quote_is_not_a_match() -> None:
    """Okuyucunun emin olmadığı değer alıntıdaysa o aday aynı cevabı veriyor sayılmaz (tek
    belgede cümle gizlenirdi); alıntıda geçmeyen belirsiz değer eşleşmeyi bozmaz."""
    quoted = TWO_SAME[1].model_copy(update={"from_ocr": True, "ocr_uncertain": ("delivery",)})
    elsewhere = TWO_SAME[1].model_copy(update={"from_ocr": True, "ocr_uncertain": ("Low",)})

    hidden = _ask(SequenceClient([CLARIFY, _answer(SHARED)]), [TWO_SAME[0], quoted])
    shown = _ask(SequenceClient([CLARIFY, _answer(SHARED)]), [TWO_SAME[0], elsewhere])

    assert isinstance(hidden.result, Clarify)
    assert isinstance(shown.result, Answered) and shown.result.status.value == "partial"


def test_scanned_first_candidate_still_asks() -> None:
    """İlk adayın cevabı tam doğrulanmış olmalı; taranmışsa netleştirme sorulur."""
    scanned = TWO_SAME[0].model_copy(update={"from_ocr": True})

    outcome = _ask(SequenceClient([CLARIFY, _answer(SHARED)]), [scanned, TWO_SAME[1]])

    assert isinstance(outcome.result, Clarify)


def test_same_answer_in_every_candidate_is_given_with_all_sources() -> None:
    client = SequenceClient([CLARIFY, _answer(SHARED)])

    outcome = _ask(client, TWO_SAME)

    assert isinstance(outcome.result, Answered)
    assert outcome.result.status.value == "verified"
    assert [c.doc_id for c in outcome.result.items[0].citations] == ["a", "b"]
    assert outcome.cost_usd == 0.002


def test_second_request_sees_only_the_first_candidate() -> None:
    client = SequenceClient([CLARIFY, _answer(SHARED)])

    _ask(client, TWO_SAME)

    second = client.calls[1][1]["content"]
    assert "Planning board." in second
    assert "Low level board." not in second


def test_different_values_keep_the_clarification() -> None:
    hits = [
        _text("a:1", "a", "Bel ölçüsü toplam: 72 cm"),
        _text("b:1", "b", "Bel ölçüsü toplam: 74 cm"),
    ]
    client = SequenceClient([CLARIFY, _answer("Bel ölçüsü toplam: 72 cm", "Bel 72 cm.")])

    result = _ask(client, hits).result

    assert isinstance(result, Clarify)
    assert [option.doc_id for option in result.options] == ["a", "b"]


def test_short_shared_quote_is_not_enough() -> None:
    hits = [_text("a:1", "a", "Bel: 72 | Kalça: 90"), _text("b:1", "b", "Bel: 72 | Kalça: 94")]
    client = SequenceClient([CLARIFY, _answer("Bel: 72", "Bel 72.")])

    assert isinstance(_ask(client, hits).result, Clarify)


def test_agreed_answer_without_the_asked_code_keeps_the_clarification() -> None:
    """Sorudaki kod ("SS27") ortak cevabın kaynağında yoksa cevap varsayımlıdır (kararlar 0076):
    ortak cevap yolu uyarı ve not taşımadığı için netleştirme sorusu kalır."""
    seasons = [_text("a:2", "a", "Season | SS27"), _text("b:2", "b", "Season | SS27")]
    # Kodun geçtiği parça kaynak 1'e sabitlenir; cevap kodsuz kaynak 2'den alıntı yapar.
    answer = _answer(SHARED)
    answer["cevap"][0]["alintilar"][0]["kaynak_no"] = 2
    deps = replace(
        make_deps(SequenceClient([CLARIFY, answer]), FakeRetriever(hits=TWO_SAME)),  # type: ignore[arg-type]
        identifiers=build_identifier_index([*TWO_SAME, *seasons]),
    )

    outcome = ask(deps, "SS27'de teslim tarihini nasıl değiştiririm?")

    assert isinstance(outcome.result, Clarify)


def test_unverified_or_unclear_second_answer_keeps_the_clarification() -> None:
    for reply in (
        CLARIFY,
        {"tur": "bulunamadi", "cevap": [], "celiski_var": False},
        _answer("Bu cümle kaynakta yok ama uzun."),
        ServiceUnavailable("yok", ()),
    ):
        client = SequenceClient([CLARIFY, reply])

        assert isinstance(_ask(client, TWO_SAME).result, Clarify), reply


ONE_DOCUMENT = [_text("a:1", "a", f"S beden. {SHARED}"), _text("a:2", "a", f"M beden. {SHARED}")]


def _ask_one_document(second: object, hits: list[Chunk] = ONE_DOCUMENT):  # type: ignore[no-untyped-def]
    """Model tek belgenin parçaları arasında netleştirme ister; ikinci çağrı `second` döner."""
    first, answer_only = SequenceClient([CLARIFY]), SequenceClient([second])
    deps = make_deps(first, FakeRetriever(hits=hits))  # type: ignore[arg-type]
    outcome = ask(
        replace(deps, answer_only_client=answer_only), "Teslim tarihini nasıl değiştiririm?"
    )
    return outcome, first, answer_only


def test_clarification_within_one_document_is_answered_instead() -> None:
    """Seçenekleri tek belgeye düşen netleştirmenin düğmesi olmaz; soru gösterilmez, netleştirme
    türü olmayan istemciye aynı kaynaklarla bir kez daha sorulur (kararlar 0070); kullanıcı
    mesajının sonunda yalnız "sorma, koşuluyla yaz" talimatı vardır (V3 6i)."""
    outcome, first, answer_only = _ask_one_document(_answer(SHARED))

    assert isinstance(outcome.result, Answered) and outcome.result.items[0].verified
    assert len(first.calls) == 1 and len(answer_only.calls) == 1
    (system, user), (second_system, second_user) = first.calls[0], answer_only.calls[0]
    assert second_system == system
    assert "netleştirme sorulamaz" not in user["content"]
    assert second_user["content"].startswith(user["content"])
    note = second_user["content"].removeprefix(user["content"])
    assert "netleştirme sorulamaz" in note and "kendi koşuluyla" in note
    assert outcome.cost_usd == 0.002


def test_document_picked_by_the_user_is_answered_the_same_way() -> None:
    """Kullanıcı tek belge seçmişse (ya da netleştirme düğmesine basmışsa) da düğmesiz soru
    gösterilmez; İngilizce soruda yönlendirme İngilizcedir."""
    deps = make_deps(SequenceClient([CLARIFY]), FakeRetriever(hits=ONE_DOCUMENT))  # type: ignore[arg-type]
    answered = replace(deps, answer_only_client=SequenceClient([_answer(SHARED)]))
    stuck = replace(deps, answer_only_client=SequenceClient([CLARIFY]))

    assert isinstance(ask(answered, "Teslim tarihi?", doc_ids=("a",)).result, Answered)
    redirect = ask(stuck, "How do I change the delivery date?", doc_ids=("a",)).result
    assert isinstance(redirect, Redirect)
    assert redirect.question.startswith("I could not work out a clear answer to this question.")


def test_second_answer_within_one_document_is_verified_like_any_other() -> None:
    outcome, _, _ = _ask_one_document(_answer("Bu cümle kaynakta yok ama uzun."))

    assert isinstance(outcome.result, Answered)
    assert not outcome.result.items[0].verified


def test_no_second_answer_within_one_document_redirects_instead_of_not_found() -> None:
    """ "Bulunamadı" denmez, bilginin var olduğu da iddia edilmez: kullanıcı soruyu daraltmaya
    yönlendirilir. Günlükte ayrı türdür; arayüze düğmesiz netleştirme olarak gider."""
    cut = StreamResult(
        content="{", provider="p", finish=None, cost_usd=0, attempts=(), incomplete=True
    )
    for reply in (
        CLARIFY,
        {"tur": "bulunamadi", "cevap": [], "celiski_var": False},
        "json değil",
        cut,
        ServiceUnavailable("yok", ()),
    ):
        outcome, _, answer_only = _ask_one_document(reply)

        assert isinstance(outcome.result, Redirect), reply
        assert outcome.result.question.startswith("Bu soruya net bir cevap çıkaramadım.")
        assert len(answer_only.calls) == 1
        assert _log_kind(outcome.result) == "redirect"
        assert _result_payload(outcome.result)["kind"] == "clarify"


def test_second_answer_within_one_document_goes_through_the_judge() -> None:
    """İkinci cevap da hakemden geçer (kural 1): hakemin geçirmediği cümle gösterilmez."""
    asked: list[int] = []

    def run(status: str):  # type: ignore[no-untyped-def]
        async def judge(question: str, item: ModelItem, hits: Sequence[Hit]) -> Judgement:
            asked.append(len(hits))
            return Judgement(text=item.text, status=status)

        deps = make_deps(SequenceClient([CLARIFY]), FakeRetriever(hits=ONE_DOCUMENT))  # type: ignore[arg-type]
        deps = replace(deps, judge=judge, answer_only_client=SequenceClient([_answer(SHARED)]))
        request = AskRequest(
            question="Teslim tarihini nasıl değiştiririm?", on_event=lambda _: None
        )
        return asyncio.run(answer_question(request, deps)).result

    for status in ("veto", "süre aşımı", "hata"):
        hidden = run(status)
        assert isinstance(hidden, Answered) and not hidden.items[0].verified, status
        assert hidden.items[0].problems[0].startswith("hakem")
    passed = run("geçti")
    assert isinstance(passed, Answered) and passed.items[0].verified
    assert asked == [2] * 4


def _many(texts: Sequence[str]) -> list[Chunk]:
    return [_text(f"{doc}:1", doc, text) for doc, text in zip("abcde", texts, strict=True)]


def _clarify_all(count: int) -> dict:  # type: ignore[type-arg]
    options = [{"kaynak_no": number} for number in range(1, count + 1)]
    return {"tur": "netlestirme", "netlestirme": {"soru": "Hangisi?", "secenekler": options}}


def test_more_than_four_candidates_are_listed_too() -> None:
    """Eskiden dörtten fazla aday düğmesiz kalıyordu (sınır setinde D3)."""
    hits = _many([f"Model {n}: bel {70 + n} cm ve kalça değeri" for n in range(5)])
    client = SequenceClient([_clarify_all(5), _answer("Model 0: bel 70 cm", "Bel 70 cm.")])

    result = _ask(client, hits).result

    assert isinstance(result, Clarify)
    assert len(result.options) == 5


def test_four_candidates_are_still_listed() -> None:
    hits = _many([f"Model {n}: bel {70 + n} cm" for n in range(4)] + ["Başka metin"])
    client = SequenceClient([_clarify_all(4), CLARIFY])

    result = _ask(client, hits).result

    assert isinstance(result, Clarify)
    assert [option.doc_id for option in result.options] == ["a", "b", "c", "d"]


def test_agreed_template_range_is_not_shown_as_the_size_range() -> None:
    """İnceleme: iki föyde birebir aynı şablon satırı uzlaşma yoluyla "beden aralığı" diye
    doğrulanamaz; öneksiz "Size Range" satırı kaynaklarda olmasa da belgede vardır (#2598)."""
    chart = "Chart | Chart Size Range | Apparel (XS-5XL)"
    retrieved = [chunk("d:2", "d", chart), chunk("e:2", "e", chart)]
    everything = [*retrieved, chunk("d:1", "d", "Sub Category | Sportstyle | Size Range | XS-4XL")]
    answer = _answer("Chart Size Range | Apparel (XS-5XL)", "Beden aralığı XS-5XL'dir.")
    deps = replace(
        make_deps(SequenceClient([CLARIFY, answer]), FakeRetriever(hits=retrieved)),  # type: ignore[arg-type]
        identifiers=build_identifier_index(everything),
    )
    for doc_id in "de":
        deps.catalog.add(DocumentMeta(doc_id=doc_id, title=f"Belge {doc_id}"))

    outcome = ask(deps, "Beden aralığı nedir?")

    assert isinstance(outcome.result, Clarify)


def test_judge_veto_on_the_agreed_answer_keeps_the_clarification() -> None:
    """Ortak cevabın cümleleri de hakemden geçer (kararlar 0058, 0061): hakemin geçirmediği ortak
    cevap (veto, süre aşımı, hata) gösterilmez, netleştirme sorusu kalır; geçen cevap gösterilir."""
    asked: list[tuple[str, int]] = []

    def judge(status: str):  # type: ignore[no-untyped-def]
        async def call(question: str, item: ModelItem, hits: Sequence[Hit]) -> Judgement:
            asked.append((item.text, len(hits)))
            return Judgement(text=item.text, status=status)

        return call

    def run(status: str):  # type: ignore[no-untyped-def]
        client = SequenceClient([CLARIFY, _answer(SHARED)])
        deps = make_deps(client, FakeRetriever(hits=TWO_SAME))  # type: ignore[arg-type]
        return ask(replace(deps, judge=judge(status)), "Teslim tarihini nasıl değiştiririm?")

    vetoed, passed = run("veto"), run("geçti")

    assert isinstance(vetoed.result, Clarify)
    assert [j.status for j in vetoed.judgements] == ["veto"]
    assert isinstance(run("süre aşımı").result, Clarify)
    assert isinstance(run("hata").result, Clarify)
    assert isinstance(passed.result, Answered) and passed.result.items[0].verified
    # Hakem ortak cevabı, cevabın üretildiği ilk belgenin parçalarıyla görür.
    assert asked == [("Siparişe sağ tıklayıp Change delivery date seçilir.", 1)] * 4


def test_answer_only_schema_has_no_clarification_kind() -> None:
    schema = without_clarify(load_answer_schema())

    assert schema["properties"]["tur"]["enum"] == ["cevap", "bulunamadi"]
    assert "netlestirme" not in schema["properties"] and "cevap" in schema["properties"]

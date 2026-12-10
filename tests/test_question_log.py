import asyncio
import hashlib
import json
import sys
from collections.abc import Sequence
from dataclasses import dataclass, field, replace
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from apps.api import question_log
from apps.api.main import ApiServices, create_app
from apps.api.question_log import (
    QuestionRecord,
    open_log,
    problem_kind,
    record_for,
    record_lines,
    summary_lines,
)
from tests.test_api_documents import FakeRepository, _events
from tests.test_ask_pipeline import (
    _HEM_SENTENCE,
    CHUNKS,
    FakeClient,
    FakeJudge,
    FakeRetriever,
    _crop_deps,
    _scanned_row,
    answer_payload,
    ask,
    make_deps,
)
from visual_agent.ask.deps import AskRequest
from visual_agent.domain.answer import ModelItem, VerificationStatus
from visual_agent.domain.document import SourceLocation
from visual_agent.domain.result import (
    Answered,
    AnsweredItem,
    AskOutcome,
    Citation,
    Hit,
    Judgement,
    NotFound,
)
from visual_agent.settings import Settings

ANSWER_TEXT = "PNT-1162 M beden bel 76 cm."


def _citation(doc_id: str) -> Citation:
    return Citation(
        chunk_id=f"{doc_id}:0", doc_id=doc_id, title="Föy", location=SourceLocation(page=1)
    )


ANSWERED = AskOutcome(
    result=Answered(
        status=VerificationStatus.PARTIAL,
        items=(
            AnsweredItem(
                text=ANSWER_TEXT,
                citations=(_citation("a"), _citation("b")),
                verified=True,
            ),
            AnsweredItem(
                text="Kalça 98 cm.",
                citations=(_citation("a"),),
                verified=False,
                problems=("cümlede kendi alıntısında olmayan sayı: ['98']",),
            ),
        ),
        problems=("aynı cümle tekrar ediyor",),
    ),
    timings={"context": 0.4, "intent": 0.2, "translate": 0.3, "retrieve": 0.1, "generate": 1.5},
    cost_usd=0.0004,
    provider="deepinfra",
    question="PNT-1162 M beden bel kaç?",
)


def test_record_keeps_kind_verification_sources_and_steps_but_not_the_shown_answer() -> None:
    """Gösterilen cevap cümleleri sütunlara kopyalanmaz; modelin cevabı yalnız teşhis alanının
    ham çıktısında bulunur (ANSWERED'da ham çıktı yok)."""
    record = record_for("Peki bel?", "voice", "answered", ANSWERED, 2.5, 1.9)

    assert record.resolved_question == "PNT-1162 M beden bel kaç?"
    assert record.input_mode == "voice"
    assert record.verification_status == "partial"
    assert record.problems == (
        "aynı cümle tekrar ediyor",
        "cümlede kendi alıntısında olmayan sayı",
    )
    assert record.cited_doc_ids == ("a", "b")
    assert (record.provider, record.cost_usd) == ("deepinfra", 0.0004)
    assert (record.total_seconds, record.first_verified_seconds) == (2.5, 1.9)
    assert record.timings["translate"] == 0.3
    assert ANSWER_TEXT not in record.model_dump_json()


def test_question_asked_with_a_fake_model_writes_every_diagnosis_field() -> None:
    async def translator(question: str, source: str, targets: Sequence[str]) -> str:
        return "inseam value"

    payload = answer_payload("İç paça 76,5.", quote="Beden M: 76,5")
    english = {"a": "en", "b": "en", "c": "en"}
    deps = make_deps(FakeClient(payload), FakeRetriever(), translator, english)
    outcome = ask(deps, "iç paça nedir", ("a",))

    record = record_for("iç paça nedir", "text", "answered", outcome, 1.0, 0.5, doc_ids=("a",))

    assert record.diagnosis == {
        "origin": "belge_dugmesi",
        "doc_ids": ["a"],
        "answer_language": "tr",
        "bm25_query": "inseam value",
        "translated": True,
        "model_question": "iç paça nedir",
        "scope": ["a"],
        "scope_inherited": False,
        "scope_narrowed": False,
        "sources": [
            {
                "rank": 1,
                "chunk_id": "a:1",
                "doc_id": "a",
                "title": "PNT-4417 ölçü föyü",
                "page": 2,
                "text_sha256": hashlib.sha256(CHUNKS[0].text.encode()).hexdigest(),
            }
        ],
        "raw_output": json.dumps(payload),
    }

    clarify = {
        "tur": "netlestirme",
        "netlestirme": {"soru": "Hangisi?", "secenekler": [{"kaynak_no": 1}, {"kaynak_no": 2}]},
        "cevap": [],
    }
    deps = make_deps(FakeClient(clarify), FakeRetriever(hits=[CHUNKS[0], CHUNKS[1]]))
    outcome = ask(deps, "soru nedir")

    record = record_for("soru nedir", "text", "clarify", outcome, 1.0, None, follow_up=True)

    assert record.diagnosis["origin"] == "takip"
    assert record.diagnosis["clarify"] == {"question": "Hangisi?", "options": ["a", "b"]}
    sources = record.diagnosis["sources"]
    assert isinstance(sources, list)
    assert [source["chunk_id"] for source in sources] == ["a:1", "b:1"]
    assert record.diagnosis["scope"] is None  # belge seçilmedi, kod yok: bütün belgeler


def test_diagnosis_is_stored_and_older_rows_read_back_empty(tmp_path: Path) -> None:
    """Teşhis sütunu sonradan eklenir: eski satırlar bozulmaz, teşhisleri boş okunur."""
    import sqlite3

    database = tmp_path / "va.db"
    old_schema = (
        question_log._SCHEMA.replace(",\n    diagnosis TEXT NOT NULL DEFAULT '{}'", "")
        .replace("    translation_error TEXT,\n", "")
        .replace("    untimed_seconds REAL,\n", "")
    )
    assert "translation_error" not in old_schema and "untimed_seconds" not in old_schema
    with sqlite3.connect(database) as connection:
        connection.executescript(old_schema)
        connection.execute(
            "INSERT INTO question_log (created_at, question, input_mode, result_kind, problems,"
            " cited_doc_ids, cost_usd, total_seconds, timings)"
            " VALUES ('2026-11-20', 'eski', 'text', 'answered', '[]', '[]', 0, 1, '{}')"
        )
    log = open_log(database)
    new = _record(question="yeni", diagnosis={"bm25_query": "inseam", "doc_ids": []})

    async def run() -> list[QuestionRecord]:
        await log.migrate()
        await log.add(new)
        return await log.last(2)

    records = asyncio.run(run())

    assert [(r.question, r.diagnosis) for r in records] == [
        ("yeni", {"bm25_query": "inseam", "doc_ids": []}),
        ("eski", {}),
    ]
    assert (records[1].translation_error, records[1].untimed_seconds) == (None, None)


def test_translation_error_and_untimed_wait_are_recorded_and_read_back(tmp_path: Path) -> None:
    """Adım dışı bekleme: toplam süre ile adımların toplamı arasındaki fark (2026-12-03: üç
    soruda 38–59 sn hiçbir adıma yazılmamıştı)."""
    outcome = ANSWERED.model_copy(
        update={"translation_failed": True, "translation_error": "zaman aşımı (1.5 sn)"}
    )
    record = record_for("Soru?", "text", "answered", outcome, 4.0, 1.0)  # adımlar 2,5 sn
    log = open_log(tmp_path / "va.db")

    async def run() -> list[QuestionRecord]:
        await log.migrate()
        await log.add(record)
        return await log.last(1)

    [stored] = asyncio.run(run())

    assert stored.translation_error == "zaman aşımı (1.5 sn)"
    assert stored.untimed_seconds == pytest.approx(1.5)
    assert record_for("Soru?", "text", "error", None, 3.0, None).untimed_seconds is None


def test_question_that_needed_no_completion_has_no_resolved_question() -> None:
    outcome = AskOutcome(result=NotFound(reason="yok"), timings={}, question="Soru?")

    record = record_for("Soru?", "text", "not_found", outcome, 0.5, None)

    assert record.resolved_question is None
    assert record.verification_status is None
    assert record.cited_doc_ids == ()


def test_failed_question_is_recorded_as_an_error() -> None:
    record = record_for("Soru?", "text", "error", None, 3.0, None)

    assert (record.result_kind, record.timings) == ("error", {})


def test_records_are_stored_and_read_back_newest_first(tmp_path: Path) -> None:
    log = open_log(tmp_path / "va.db")

    async def run() -> list[QuestionRecord]:
        await log.migrate()
        for question in ("ilk", "ikinci", "üçüncü"):
            await log.add(
                record_for(question, "text", "answered", ANSWERED, 1.0, 0.5, follow_up=True)
            )
        return await log.last(2)

    records = asyncio.run(run())

    assert [r.question for r in records] == ["üçüncü", "ikinci"]
    assert records[0].timings == ANSWERED.timings
    assert records[0].cited_doc_ids == ("a", "b")


def test_failed_write_is_only_logged(tmp_path: Path, caplog: pytest.LogCaptureFixture) -> None:
    log = open_log(tmp_path)

    asyncio.run(log.record(record_for("Soru?", "text", "error", None, 1.0, None)))

    assert "Soru kaydı yazılamadı" in caplog.text


def _record(**overrides: object) -> QuestionRecord:
    values: dict[str, object] = {
        "created_at": "2026-11-10T10:00:00.000+00:00",
        "question": "soru",
        "resolved_question": None,
        "input_mode": "text",
        "result_kind": "answered",
        "total_seconds": 2.0,
        "timings": {"intent": 0.2, "retrieve": 0.1},
    }
    return QuestionRecord.model_validate({**values, **overrides})


def test_summary_counts_kinds_and_reads_each_step_apart() -> None:
    records = [
        _record(first_verified_seconds=1.0, timings={"context": 0.6, "intent": 0.2}),
        _record(input_mode="voice", timings={"intent": 0.4, "translate": 0.3}),
        _record(result_kind="not_found", total_seconds=4.0, timings={"intent": 0.3}),
    ]

    lines = summary_lines(records)

    assert lines[0] == "3 soru: answered 2, not_found 1"
    assert lines[1] == "giriş: text 2, voice 1"
    assert "ortanca 2.00 sn" in lines[2]
    assert "(1 soru)" in lines[3]
    assert "  takip tamamlama: ortanca 0.60 sn, p95 0.60 sn (1 soru)" in lines
    assert "  niyet: ortanca 0.30 sn, p95 0.40 sn (3 soru)" in lines
    assert "  çeviri bekleme: ortanca 0.30 sn, p95 0.30 sn (1 soru)" in lines
    assert not any("arama" in line for line in lines)


def test_empty_log_says_so() -> None:
    assert summary_lines([]) == ["Kayıt yok."]
    assert record_lines([]) == []


def test_command_prints_the_last_records_and_summary(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    database = tmp_path / "va.db"

    async def seed() -> None:
        log = open_log(database)
        await log.migrate()
        await log.add(_record(question="PNT-1162 bel kaç?"))

    asyncio.run(seed())
    monkeypatch.setattr(sys, "argv", ["question_log", "--last", "5", "--database", str(database)])

    question_log.main()

    output = capsys.readouterr().out
    assert "PNT-1162 bel kaç?" in output
    assert "1 soru: answered 1" in output


@dataclass
class Recorder:
    records: list[QuestionRecord] = field(default_factory=list)
    error: Exception | None = None

    async def record(self, record: QuestionRecord) -> None:
        if self.error is not None:
            raise self.error
        self.records.append(record)


def _client(recorder: Recorder, fail: bool = False) -> TestClient:
    async def ask(request: AskRequest) -> AskOutcome:
        if fail:
            raise RuntimeError("model kapalı")
        assert request.on_event is not None
        request.on_event({"type": "item_verified", "index": 0, "text": ANSWER_TEXT})
        return ANSWERED

    services = ApiServices(
        repository=FakeRepository(),
        ask=ask,
        storage_directory=Path("."),
        question_log=recorder,
    )
    return TestClient(create_app(Settings(_env_file=None, web_directory=None), services))


def test_each_question_is_recorded_with_its_input_mode() -> None:
    recorder = Recorder()

    with _client(recorder) as client:
        client.post("/api/ask", json={"question": "yazılı soru"})
        client.post("/api/ask", json={"question": "dikte", "input_mode": "voice"})

    assert [(r.question, r.input_mode) for r in recorder.records] == [
        ("yazılı soru", "text"),
        ("dikte", "voice"),
    ]
    first = recorder.records[0]
    assert first.result_kind == "answered"
    assert first.first_verified_seconds is not None
    assert first.first_verified_seconds <= first.total_seconds


def test_record_says_where_the_question_came_from() -> None:
    recorder = Recorder()
    context = {"question": "PNT-1162 bel kaç?", "doc_ids": ["a"], "titles": ["Föy"]}

    with _client(recorder) as client:
        client.post("/api/ask", json={"question": "soru", "doc_ids": ["a"]})
        client.post("/api/ask", json={"question": "soru", "all_documents": True})
        client.post("/api/ask", json={"question": "Peki kalça?", "context": context})
        client.post("/api/ask", json={"question": "soru"})

    assert [(r.diagnosis["origin"], r.diagnosis["doc_ids"]) for r in recorder.records] == [
        ("belge_dugmesi", ["a"]),
        ("tum_belgeler_dugmesi", []),
        ("takip", []),
        ("yazili", []),
    ]


def test_failed_question_is_recorded_and_still_answered_with_an_error() -> None:
    recorder = Recorder()

    with _client(recorder, fail=True) as client:
        events = _events(client.post("/api/ask", json={"question": "soru"}).text)

    assert events[-1]["type"] == "error"
    assert [r.result_kind for r in recorder.records] == ["error"]


def test_answer_is_unaffected_when_the_record_cannot_be_written() -> None:
    recorder = Recorder(error=OSError("disk dolu"))

    with _client(recorder) as client:
        events = _events(client.post("/api/ask", json={"question": "soru"}).text)

    assert events[-1]["type"] == "done"
    assert json.dumps(events[-1]["result"], ensure_ascii=False).count(ANSWER_TEXT) == 1


def test_follow_up_time_is_kept_only_for_questions_with_a_context() -> None:
    first = record_for("Soru?", "text", "answered", ANSWERED, 1.0, None)
    follow = record_for("Peki?", "text", "answered", ANSWERED, 1.0, None, follow_up=True)

    assert "context" not in first.timings
    assert follow.timings["context"] == 0.4


def test_record_line_shows_missing_first_sentence_and_provider() -> None:
    line = record_lines([_record(provider="deepinfra")])[0]

    assert "ilk     -" in line
    assert "deepinfra" in line


def test_record_lines_show_each_diagnosis_under_its_record() -> None:
    record = record_for("Soru?", "text", "answered", ANSWERED, 2.0, 1.0)

    lines = record_lines([record, _record()])

    assert lines[1:3] == [
        "    aynı cümle tekrar ediyor",
        "    cümlede kendi alıntısında olmayan sayı: ['98']",
    ]
    assert len(lines) == 4


@pytest.mark.parametrize(
    ("problem", "kind"),
    [
        ("cümlede kaynakta olmayan teknik ad: ['pnt-1162']", "cümlede kaynakta olmayan teknik ad"),
        (
            "cümlede kendi alıntısında olmayan sayı: ['80', '76']",
            "cümlede kendi alıntısında olmayan sayı",
        ),
        ("tolerans düşmüş: ±0,5 cm", "tolerans düşmüş"),
        ("OCR değeri belirsiz: 7O", "OCR değeri belirsiz"),
        ("alıntı [3] kaynakta birebir değil", "alıntı [n] kaynakta birebir değil"),
        ("kod kaynağı [12] geçersiz", "kod kaynağı [n] geçersiz"),
        ("aynı cümle tekrar ediyor", "aynı cümle tekrar ediyor"),
    ],
)
def test_only_the_kind_of_a_diagnosis_is_kept(problem: str, kind: str) -> None:
    assert problem_kind(problem) == kind


def test_repeated_diagnoses_are_kept_once_and_only_details_carry_answer_values() -> None:
    outcome = ANSWERED.model_copy(
        update={
            "result": Answered(
                status=VerificationStatus.FAILED,
                items=(
                    AnsweredItem(
                        text="PNT-1162 L beden bel 80 cm.",
                        citations=(_citation("a"),),
                        verified=False,
                        problems=("cümlede kaynakta olmayan teknik ad: ['pnt-1162']",),
                    ),
                ),
                problems=("cümlede kaynakta olmayan teknik ad: ['pnt-1162']",),
            )
        }
    )

    record = record_for("Peki L beden?", "text", "answered", outcome, 1.0, None)

    assert record.problems == ("cümlede kaynakta olmayan teknik ad",)
    stored = json.dumps(record.problems, ensure_ascii=False).lower()
    assert "pnt-1162" not in stored and "80" not in stored
    assert record.problem_details == ("cümlede kaynakta olmayan teknik ad: ['pnt-1162']",)
    assert "PNT-1162 L beden bel 80 cm." not in json.dumps(record.model_dump(), ensure_ascii=False)


def test_problem_details_are_stored_and_read_back(tmp_path: Path) -> None:
    log = open_log(tmp_path / "va.db")

    async def run() -> list[QuestionRecord]:
        await log.migrate()
        await log.add(record_for("Soru?", "text", "answered", ANSWERED, 2.0, 1.0))
        return await log.last(1)

    stored = asyncio.run(run())[0]

    assert stored.problem_details == (
        "aynı cümle tekrar ediyor",
        "cümlede kendi alıntısında olmayan sayı: ['98']",
    )
    assert stored.problems == ("aynı cümle tekrar ediyor", "cümlede kendi alıntısında olmayan sayı")


def test_existing_records_are_reduced_to_diagnosis_kinds(tmp_path: Path) -> None:
    database = tmp_path / "va.db"
    log = open_log(database)
    old = _record(
        problems=(
            "cümlede kaynakta olmayan teknik ad: ['pnt-1162']",
            "cümlede kaynakta olmayan teknik ad: ['pnt-1162']",
            "alıntı [2] kaynakta birebir değil",
        )
    )

    async def run() -> list[QuestionRecord]:
        await log.migrate()
        await log.add(old)
        _set_user_version(database, 0)  # göçten önceki sürümün dosyası
        await log.migrate()
        await log.migrate()
        return await log.last(1)

    records = asyncio.run(run())

    assert records[0].problems == (
        "cümlede kaynakta olmayan teknik ad",
        "alıntı [n] kaynakta birebir değil",
    )


def test_problem_reduction_runs_once_per_file(tmp_path: Path) -> None:
    database = tmp_path / "va.db"
    log = open_log(database)
    later = _record(problems=("alıntı [2] kaynakta birebir değil",))

    async def run() -> list[QuestionRecord]:
        await log.migrate()
        await log.add(later)
        await log.migrate()
        return await log.last(1)

    assert asyncio.run(run())[0].problems == later.problems  # tablo yeniden taranmadı


def test_command_does_not_migrate_the_log(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    database = tmp_path / "va.db"
    log = open_log(database)
    full = ("alıntı [2] kaynakta birebir değil",)

    async def seed() -> None:
        await log.migrate()
        await log.add(_record(problems=full))

    asyncio.run(seed())
    _set_user_version(database, 0)  # göç bekleyen dosya
    monkeypatch.setattr(sys, "argv", ["question_log", "--database", str(database)])

    question_log.main()

    assert asyncio.run(log.last(1))[0].problems == full
    assert _user_version(database) == 0


def _user_version(database: Path) -> int:
    import sqlite3

    with sqlite3.connect(database) as connection:
        return int(connection.execute("PRAGMA user_version").fetchone()[0])


def _set_user_version(database: Path, version: int) -> None:
    import sqlite3

    with sqlite3.connect(database) as connection:
        connection.execute(f"PRAGMA user_version = {version}")


def test_provider_attempts_and_wait_are_recorded() -> None:
    outcome = ANSWERED.model_copy(update={"provider_attempts": 2, "provider_seconds": 3.75})

    record = record_for("Soru?", "text", "answered", outcome, 4.0, 3.9)

    assert (record.provider_attempts, record.provider_wait_seconds) == (2, 3.75)
    assert record_for("Soru?", "text", "error", None, 1.0, None).provider_wait_seconds is None


def test_summary_shows_the_share_of_questions_that_needed_another_provider() -> None:
    records = [
        _record(provider_attempts=1, provider_wait_seconds=1.0),
        _record(provider_attempts=2, provider_wait_seconds=3.5),
        _record(provider_attempts=1, provider_wait_seconds=1.2),
        _record(provider_attempts=1, provider_wait_seconds=0.9),
        _record(result_kind="small_talk"),
    ]

    lines = summary_lines(records)

    assert any(line.startswith("birden çok sağlayıcı denemesi: 1/4 soru (%25)") for line in lines)


def test_summary_counts_failed_query_translations_and_marks_the_run_invalid() -> None:
    """2026-11-18: çeviri 40 sorunun 40'ında düştü, ölçüm raporu bunu göstermiyordu."""
    tried = {"timings": {"translate": 1.2, "retrieve": 0.4}}
    fine = [_record(**tried) for _ in range(9)] + [_record(result_kind="small_talk")]

    one = summary_lines([*fine, _record(**tried, translation_failed=True)])
    two = summary_lines([*fine, *(_record(**tried, translation_failed=True) for _ in range(2))])

    assert "sorgu çevirisi düştü: 1/10 soru (%10)" in one
    assert "sorgu çevirisi düştü: 2/11 soru (%18); ÖLÇÜM GEÇERSİZ (sınır %10)" in two
    assert not any("çevirisi" in line for line in summary_lines([_record(timings={})]))


def test_service_failures_are_left_out_of_the_failed_translation_share() -> None:
    """2026-11-18: iki kısa servis kesintisinde çeviri de düştü; o sorular yeniden soruldu ama
    pay ham kayıttan %14 çıktı (puanlanan cevaplarda %8)."""
    tried = {"timings": {"translate": 1.5, "retrieve": 0.4}}
    scored = [_record(**tried) for _ in range(19)] + [_record(**tried, translation_failed=True)]
    outage = [
        _record(**tried, translation_failed=True, result_kind=kind)
        for kind in ("failed", "failed", "error")
    ]

    assert "sorgu çevirisi düştü: 1/20 soru (%5)" in summary_lines([*scored, *outage])


def test_failed_translation_is_recorded() -> None:
    outcome = ANSWERED.model_copy(update={"translation_failed": True})

    assert record_for("Soru?", "text", "answered", outcome, 4.0, 3.9).translation_failed
    assert not record_for("Soru?", "text", "answered", ANSWERED, 4.0, 3.9).translation_failed


def test_helper_providers_are_recorded_and_counted(tmp_path: Path) -> None:
    outcome = ANSWERED.model_copy(update={"helper_providers": ("Parasail", "Venice")})
    record = record_for("Soru?", "text", "answered", outcome, 4.0, 3.9)
    log = open_log(tmp_path / "va.db")

    async def run() -> list[QuestionRecord]:
        await log.migrate()
        await log.add(record)
        return await log.last(1)

    stored = asyncio.run(run())

    assert stored[0].helper_providers == ("Parasail", "Venice")
    assert "yardımcı model çağrıları: Parasail 1, Venice 1" in summary_lines(stored)


def test_provider_errors_are_recorded_stored_and_counted(tmp_path: Path) -> None:
    attempts = (("deepinfra", "ilk token süresinde gelmedi"), ("venice", ""))
    outcome = ANSWERED.model_copy(update={"provider_attempts": 2, "provider_errors": attempts})
    log = open_log(tmp_path / "va.db")

    async def run() -> list[QuestionRecord]:
        await log.migrate()
        await log.add(record_for("Soru?", "text", "answered", outcome, 4.0, 3.9))
        return await log.last(1)

    stored = asyncio.run(run())

    assert stored[0].provider_errors == attempts
    assert "cevap sağlayıcısı hataları: deepinfra 1" in summary_lines(stored)
    assert not any("hataları" in line for line in summary_lines([_record()]))


def test_older_log_table_gains_the_new_columns(tmp_path: Path) -> None:
    import sqlite3

    database = tmp_path / "va.db"
    connection = sqlite3.connect(database)
    connection.executescript(
        "CREATE TABLE question_log (id INTEGER PRIMARY KEY AUTOINCREMENT, created_at TEXT NOT NULL,"
        " question TEXT NOT NULL, resolved_question TEXT, input_mode TEXT NOT NULL,"
        " result_kind TEXT NOT NULL, verification_status TEXT, problems TEXT NOT NULL,"
        " cited_doc_ids TEXT NOT NULL, provider TEXT, cost_usd REAL NOT NULL,"
        " first_verified_seconds REAL, total_seconds REAL NOT NULL, timings TEXT NOT NULL);"
        "INSERT INTO question_log (created_at, question, input_mode, result_kind, problems,"
        " cited_doc_ids, cost_usd, total_seconds, timings)"
        " VALUES ('2026-11-10', 'eski', 'text', 'answered', '[]', '[]', 0, 1.0, '{}');"
    )
    connection.close()
    log = open_log(database)

    async def run() -> list[QuestionRecord]:
        await log.migrate()
        await log.add(_record(question="yeni", provider_attempts=2, provider_wait_seconds=2.0))
        return await log.last(2)

    newest, oldest = asyncio.run(run())

    assert (newest.question, newest.provider_attempts) == ("yeni", 2)
    assert (oldest.question, oldest.provider_attempts, oldest.provider_wait_seconds) == (
        "eski",
        0,
        None,
    )
    assert oldest.provider_errors == ()
    assert oldest.problem_details == ()


def test_shown_crop_and_its_judge_decision_are_written_to_the_diagnosis() -> None:
    passed = ask(_crop_deps(FakeJudge(), _scanned_row()), "MD bedende paça kaç?")
    vetoed = ask(
        _crop_deps(FakeJudge(vetoes=(_HEM_SENTENCE,)), _scanned_row()), "MD bedende paça kaç?"
    )

    shown = record_for("s", "text", "answered", passed, 1.0, None)
    hidden = record_for("s", "text", "answered", vetoed, 1.0, None)

    assert shown.diagnosis["crops"] == [
        {
            "text": _HEM_SENTENCE,
            "chunk_id": "a:1",
            "row": "Dim: DE141 | Description: Bottom Hem Height",
        }
    ]
    assert [j.status for j in passed.judgements] == ["geçti"]
    assert shown.diagnosis["judge"] == [j.model_dump() for j in passed.judgements]
    assert "crops" not in hidden.diagnosis
    assert hidden.diagnosis["judge"] == [j.model_dump() for j in vetoed.judgements]
    # Sorun türleri hakemsiz hâliyle aynı: izleme sayımları ("hakem: ...") değişmez.
    assert shown.problems == hidden.problems == ("OCR değeri belirsiz",)


def test_judge_decisions_are_written_to_the_diagnosis_per_sentence() -> None:
    async def judge(question: str, item: ModelItem, hits: Sequence[Hit]) -> Judgement:
        return Judgement(
            text=item.text,
            status="veto",
            reason="L'nin değeri",
            source_no=1,
            seconds=1.4,
            cost_usd=0.0016,
        )

    deps = replace(make_deps(FakeClient(answer_payload("İç paça 76,5."))), judge=judge)
    outcome = ask(deps, "iç paça nedir")

    record = record_for("iç paça nedir", "text", "answered", outcome, 1.0, None)

    assert record.diagnosis["judge"] == [
        {
            "text": "İç paça 76,5.",
            "status": "veto",
            "reason": "L'nin değeri",
            "source_no": 1,
            "seconds": 1.4,
            "cost_usd": 0.0016,
        }
    ]
    assert record.problems == ("hakem: değer sorulan şeyin değeri değil",)
    assert record.problem_details == (
        "hakem: değer sorulan şeyin değeri değil: L'nin değeri (kaynak 1)",
    )
    assert question_log.problem_kinds(("hakem: süre aşımı", "hakem: hata: ReadTimeout")) == (
        "hakem: süre aşımı",
        "hakem: hata",
    )
    assert record.cost_usd == pytest.approx(0.0026)
    assert (
        "judge"
        not in record_for(
            "s",
            "text",
            "answered",
            ask(make_deps(FakeClient(answer_payload("İç paça 76,5."))), "s"),
            1.0,
            None,
        ).diagnosis
    )

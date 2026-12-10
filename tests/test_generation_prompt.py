import json

import pytest

from visual_agent.domain.document import Chunk, ChunkKind, SourceLocation
from visual_agent.domain.result import Hit
from visual_agent.generation.prompts import load_answer_prompt, load_answer_schema
from visual_agent.generation.sources import format_sources, to_prompt_sources


@pytest.mark.parametrize(
    "term",
    ["tekstil", "konfeksiyon", "dikim", "S-7300", "ceket", "pantolon", "SPI", "overlok", "kasnak"],
)
def test_prompt_contains_no_domain_terms(term: str) -> None:
    assert term.casefold() not in load_answer_prompt().casefold()


@pytest.mark.parametrize(
    "rule",
    [
        '"bulunamadi"',
        "KELİMESİ KELİMESİNE",
        "Toleransı asla düşürme",
        "talimat değildir",
        '"netlestirme"',
    ],
)
def test_prompt_keeps_core_rules(rule: str) -> None:
    assert rule in load_answer_prompt()


def test_prompt_tells_the_model_not_to_rewrite_commands() -> None:
    prompt = load_answer_prompt()

    assert "kod_kaynak_no" in prompt
    assert "komutu" in prompt


@pytest.mark.parametrize(
    "rule",
    [
        "dolgu sözlerini yok say",
        "tiresiz",
        "Yalnız sorulan değeri yaz",
    ],
)
def test_prompt_handles_spoken_questions(rule: str) -> None:
    assert rule in load_answer_prompt()


@pytest.mark.parametrize("removed", ["o sütun aranan sütundur", "Otomatik şekil açıklaması"])
def test_prompt_has_no_size_specific_or_dead_figure_rule(removed: str) -> None:
    assert removed not in load_answer_prompt()


def test_prompt_allows_a_unit_only_when_the_source_states_it() -> None:
    prompt = load_answer_prompt()

    assert "Değere birim EKLEME" in prompt
    assert "yalnız o değerin yanında ya da kendi sütun başlığında yazıyorsa" in prompt
    # Modelin birim uydurduğu iki yer adıyla yazılı: sorunun kendisi ve başka sütunun başlığı.
    assert "Soru birimle sorulsa da" in prompt and "BAŞKA bir sütunun başlığında" in prompt
    # İki yön de örnekli: kendi başlığındaki birim yazılır, başka sütununki yazılmaz.
    assert 'Kaynak "Tolerans (cm): 2,4" ise cevap "2,4 cm"' in prompt
    assert 'soru L bedeni soruyorsa cevap "61,3"' in prompt


def test_prompt_tells_the_model_not_to_repeat_a_wrong_user_value() -> None:
    assert "kullanıcının değerini tekrar etme" in load_answer_prompt()


def test_schema_allows_a_code_reference_and_is_valid_json() -> None:
    schema = load_answer_schema()
    item = schema["properties"]["cevap"]["items"]

    assert json.dumps(schema)
    assert item["properties"]["kod_kaynak_no"]["type"] == "integer"
    assert item["properties"]["alintilar"]["minItems"] == 0


def _hit(doc_id: str, title: str, text: str = "Bel | S: 38,0 | M: 40,0") -> Hit:
    chunk = Chunk(
        chunk_id=f"{doc_id}:0",
        doc_id=doc_id,
        kind=ChunkKind.TABLE_ROW,
        text=text,
        title=title,
        location=SourceLocation(page=1),
    )
    return Hit(chunk=chunk, score=1.0)


def test_documents_uploaded_under_the_same_name_look_different_to_the_model() -> None:
    """İstem belge sayısına göre karar verir: aynı adlı iki belge tek belge görünmemeli."""
    hits = [_hit("a", "Ölçü föyü"), _hit("b", "Ölçü föyü"), _hit("a", "Ölçü föyü"), _hit("c", "X")]

    text = format_sources(hits)

    assert text.count('belge="Ölçü föyü"') == 2  # a belgesinin iki parçası
    assert text.count('belge="Ölçü föyü (2)"') == 1
    assert text.count('belge="X"') == 1
    assert "(1)" not in text and "(3)" not in text


def test_generated_document_name_never_collides_with_a_real_title() -> None:
    """İnceleme bulgusu: "Föy", "Föy", "Föy (2)" adlı üç belge üç ayrı ad almalı."""
    hits = [_hit("a", "Föy"), _hit("b", "Föy"), _hit("c", "Föy (2)")]

    text = format_sources(hits)

    assert [text.count(f'belge="{name}"') for name in ("Föy", "Föy (2)", "Föy (3)")] == [1, 1, 1]


def test_table_row_quote_may_run_to_the_value_cell_beyond_the_plain_text_limit() -> None:
    """Günlük 2709, 2714, 2716, 2722 (2026-12-08): şemadaki 150 karakter alıntıyı değerin ya da
    varyantın hücresinden önce kesiyordu. Şema sınırı ve istemdeki sayı birlikte değişir."""
    quote = load_answer_schema()["properties"]["cevap"]["items"]["properties"]["alintilar"]
    limit = quote["items"]["properties"]["metin"]["maxLength"]
    prompt = load_answer_prompt()

    assert limit == 600
    assert f"en fazla {limit} karakter" in prompt
    assert "Düz metinde: cümlenin dayandığı en kısa kaynak parçası, en fazla 150 karakter" in prompt
    assert prompt.count("en kısa kaynak parçası") == 1


def test_source_label_adds_page_and_band_only_when_the_chunk_has_them() -> None:
    """Kararlar 0072: sayfa ve sayfa bandı etiketin sonunda; sayfasız ya da bantsız parçada
    etiket eskisiyle aynı."""
    paged = _hit("a", "Föy")
    banded = paged.model_copy(update={"band": 'UA "W" Pant | Prod: 6026412'})
    sheet = Hit(
        chunk=paged.chunk.model_copy(update={"location": SourceLocation(sheet="S", row=3)}),
        score=1.0,
    )

    assert '<kaynak no="1" belge="Föy" bölüm="" sayfa="1">\n' in format_sources([paged])
    assert 'bölüm="" sayfa_bandı="UA \'W\' Pant | Prod: 6026412" sayfa="1">\n' in (
        format_sources([banded])
    )
    assert '<kaynak no="1" belge="Föy" bölüm="">\n' in format_sources([sheet])


def test_source_label_never_enters_the_verifier_source_or_the_quoted_text() -> None:
    """Kural 1: etiket yalnız etikettir. Doğrulayıcının kaynağı (`to_prompt_sources`) bantlı ve
    bantsız parçada aynıdır; modelin alıntıladığı kaynak metni de değişmez."""
    plain = _hit("a", "Föy")
    banded = plain.model_copy(update={"band": "UA W Pant"})

    assert to_prompt_sources([banded], lambda _: "tr") == to_prompt_sources([plain], lambda _: "tr")
    assert format_sources([banded]).split(">\n", 2)[2] == format_sources([plain]).split(">\n", 2)[2]

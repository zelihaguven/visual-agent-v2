"""Cevap modelinin girdisi ve çıktısı: bulunan parçalar modele verilecek kaynaklara çevrilir,
model çıktısı güvenli biçimde tipli cevaba çevrilir (hiçbir çıktı istisna fırlatmaz)."""

import json
import re
from collections.abc import Callable, Iterable, Sequence
from dataclasses import dataclass
from enum import StrEnum

from pydantic import ValidationError

from visual_agent.domain.answer import ModelAnswer, PromptSource
from visual_agent.domain.document import ChunkKind
from visual_agent.domain.result import Hit

_PART_LABELS = {ChunkKind.FIGURE: "şekil", ChunkKind.CODE: "kod"}
_CLOSING_TAG = "</kaynak"
_NEUTRAL_CLOSING_TAG = "< /kaynak"


def to_prompt_sources(
    hits: Sequence[Hit], language_of: Callable[[str], str]
) -> dict[int, PromptSource]:
    """language_of: belge kimliğinden katalogdaki dili."""
    return {
        number: PromptSource(
            number=number,
            text=hit.chunk.text,
            context=f"{hit.chunk.title} {hit.chunk.section}".strip(),
            ocr_uncertain=hit.chunk.ocr_uncertain,
            is_code=hit.chunk.kind is ChunkKind.CODE,
            is_table_row=hit.chunk.kind is ChunkKind.TABLE_ROW,
            from_ocr=hit.chunk.from_ocr,
            language=language_of(hit.chunk.doc_id),
            title=hit.chunk.title,
        )
        for number, hit in enumerate(hits, start=1)
    }


def _attribute(value: str) -> str:
    return value.replace('"', "'")


def distinct_names(documents: Iterable[tuple[str, str]]) -> dict[str, str]:
    """Belgenin modele ve netleştirme düğmesine görünen adı; `documents` (belge, başlık) çiftleri
    sırayla. Aynı adla yüklenmiş farklı belgeler ayırt edilir ("Föy", "Föy (2)"): model belge
    sayısına göre karar verir (istem, 7. kural) ve aynı adlı iki belgeyi tek belge sanmamalı.
    Üretilen ad başka bir belgenin gerçek adıyla çakışmaz."""
    titles = dict(documents)
    names: dict[str, str] = {}
    used = set(titles.values())
    seen: set[str] = set()
    for doc_id, title in titles.items():
        name, number = title, 1
        while name in seen or (number > 1 and name in used):
            number += 1
            name = f"{title} ({number})"
        seen.add(name)
        names[doc_id] = name
    return names


def _document_names(hits: Sequence[Hit]) -> dict[str, str]:
    return distinct_names((hit.chunk.doc_id, hit.chunk.title) for hit in hits)


def label_fields(hit: Hit) -> list[tuple[str, str]]:
    """Kaynak etiketinin belge adı ve bölümden sonraki alanları; cevap modeli ve hakem aynısını
    görür (kararlar 0072). Yalnız etikettir: alıntı metnine ve doğrulayıcının kaynağına
    (`to_prompt_sources`) girmez."""
    page = hit.chunk.location.page
    fields = [("sayfa_bandı", hit.band), ("sayfa", "" if page is None else str(page))]
    return [(name, value) for name, value in fields if value]


def format_sources(hits: Sequence[Hit]) -> str:
    parts = []
    names = _document_names(hits)
    for number, hit in enumerate(hits, start=1):
        chunk = hit.chunk
        label = _PART_LABELS.get(chunk.kind)
        part = f' parça="{label}"' if label else ""
        text = chunk.text.replace(_CLOSING_TAG, _NEUTRAL_CLOSING_TAG)
        extra = "".join(f' {name}="{_attribute(value)}"' for name, value in label_fields(hit))
        parts.append(
            f'<kaynak no="{number}" belge="{_attribute(names[chunk.doc_id])}"{part} '
            f'bölüm="{_attribute(chunk.section)}"{extra}>\n{text}\n</kaynak>'
        )
    return "<kaynaklar>\n" + "\n".join(parts) + "\n</kaynaklar>"


def build_user_message(hits: Sequence[Hit], question: str, language: str) -> str:
    return (
        f"{format_sources(hits)}\n\n<cevap_dili>{language.upper()}</cevap_dili>\n\n"
        f"<soru>\n{question}\n</soru>"
    )


# --- parse ---------------------------------------------------------------------------------------
# Model çıktısını güvenli biçimde tipli cevaba çevirir; hiçbir çıktı istisna fırlatmaz.

_THOUGHT_RE = re.compile(
    r"^\s*(?:<think>.*?</think>|<thought>.*?</thought>|"
    r"<\|?channel\|?>[^{]*?<\|?channel\|?>|<\|?channel\|?>thought[^{]*)\s*",
    re.DOTALL,
)
_OBJECT_RE = re.compile(r"\{.*\}", re.DOTALL)
_LENGTH_FINISH = "length"


class ParseFailureReason(StrEnum):
    EMPTY = "empty"
    TRUNCATED = "truncated"
    INVALID_JSON = "invalid_json"
    SCHEMA = "schema"


@dataclass(frozen=True)
class ParseFailure:
    reason: ParseFailureReason
    detail: str = ""


def parse_answer(content: str, finish: str | None) -> ModelAnswer | ParseFailure:
    text = _THOUGHT_RE.sub("", content or "", count=1).strip()
    if not text:
        return ParseFailure(ParseFailureReason.EMPTY)
    match = _OBJECT_RE.search(text)
    try:
        payload = json.loads(match.group(0) if match else text, strict=False)
    except json.JSONDecodeError as error:
        reason = (
            ParseFailureReason.TRUNCATED
            if finish == _LENGTH_FINISH
            else ParseFailureReason.INVALID_JSON
        )
        return ParseFailure(reason, f"{error.msg} (konum {error.pos})")
    try:
        return ModelAnswer.model_validate(payload)
    except ValidationError as error:
        return ParseFailure(ParseFailureReason.SCHEMA, str(error.errors()[0]["msg"]))

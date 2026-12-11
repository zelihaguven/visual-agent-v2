"""Model akışını güvenli olaylara çevirir: değerler doğrulanana kadar ekrana çıkmaz."""

import asyncio
import json
import re
import time
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field

from pydantic import ValidationError

from visual_agent.domain.answer import ItemCheck, ModelItem, PromptSource
from visual_agent.domain.messages import Message, hidden_notice, localized
from visual_agent.domain.result import Judgement
from visual_agent.verification.answer import answer_assumption, code_source_number, verify_item
from visual_agent.verification.qualifier import DocumentLabels, build_qualifiers
from visual_agent.verification.text import (
    UNIT_PATTERN,
    identifier_spans,
    normalize,
    word_number_spans,
)

Event = dict[str, object]
EventSink = Callable[[Event], None]
Judging = Callable[[ModelItem], "asyncio.Task[Judgement]"]
"""Cümlenin hakem çağrısı; aynı cümle için aynı görevi döndürür (`steps.JudgeRun.start`)."""

_HIDDEN = "▒▒▒"
_ANSWER_KEY = '"cevap"'
_TEXT_KEY = "metin"
_MAX_ESCAPE_TAIL = 7
_DIGIT_LIKE = r"\d±①-⓿❶-➓¼-¾⅐-⅟²³¹"
_NUMBER_TOKEN_RE = re.compile(
    rf"[^\s]*[{_DIGIT_LIKE}][^\s]*(?:\s+(?:{UNIT_PATTERN})(?!\w))?", re.IGNORECASE
)


def _hidden_spans(text: str, language: str) -> list[tuple[int, int]]:
    spans = sorted(
        [
            *(match.span() for match in _NUMBER_TOKEN_RE.finditer(text)),
            *word_number_spans(text, language),
            *identifier_spans(text),
        ]
    )
    merged: list[tuple[int, int]] = []
    for start, end in spans:
        if merged and start <= merged[-1][1]:
            merged[-1] = (merged[-1][0], max(merged[-1][1], end))
        else:
            merged.append((start, end))
    return merged


def mask_values(text: str, language: str) -> str:
    """Sayı, kod ve teknik adları gizler; kalan metin hemen gösterilebilir."""
    parts: list[str] = []
    last = 0
    for start, end in _hidden_spans(text, language):
        parts += [text[last:start], _HIDDEN]
        last = end
    return "".join([*parts, text[last:]])


_ANSWER_KEY_RE = re.compile(r'"cevap"\s*:')
_ASSUMPTION_RE = re.compile(r'"varsayim"\s*:\s*"((?:[^"\\]|\\.)*)"')


def model_assumption(content: str) -> str:
    """Modelin "varsayim" alanı, "cevap" listesinden önce yazıldıysa; sonra yazılanı yalnız son
    cevap işler (cümleler o sırada açılmış olabilir)."""
    match = _ASSUMPTION_RE.search(content)
    answer = _ANSWER_KEY_RE.search(content)  # "tur": "cevap" değeri anahtar değildir
    if match is None or (answer is not None and answer.start() < match.start()):
        return ""
    return _decode_partial(match.group(1))


def _string_end(content: str, start: int) -> int:
    """Açılış tırnağından sonra kapanış tırnağının konumu; yoksa metnin sonu."""
    escaped = False
    for position in range(start, len(content)):
        character = content[position]
        if escaped:
            escaped = False
        elif character == "\\":
            escaped = True
        elif character == '"':
            return position
    return len(content)


def _answer_array_start(content: str) -> int:
    key = content.find(_ANSWER_KEY)
    return content.find("[", key) if key >= 0 else -1


@dataclass
class _TextScanner:
    """Yarım JSON içinde öğe düzeyindeki "metin" alanlarını izler."""

    stack: list[str] = field(default_factory=lambda: ["["])
    last_key: str = ""
    expect_value: bool = False
    spans: list[tuple[int, int]] = field(default_factory=list)

    def read_string(self, content: str, position: int) -> int:
        end = _string_end(content, position + 1)
        if self.expect_value:
            at_item_level = len(self.stack) == 2 and self.stack[-1] == "{"
            if at_item_level and self.last_key == _TEXT_KEY:
                self.spans.append((position + 1, end))
            self.expect_value = False
        elif content[end + 1 : end + 4].lstrip().startswith(":"):
            self.last_key = content[position + 1 : end]
        return end + 1

    def read_structure(self, character: str) -> None:
        if character == ":":
            self.expect_value = True
            return
        if character in "{[":
            self.stack.append(character)
        elif character in "}]":
            self.stack.pop()
        if character in "{[}],":
            self.expect_value = False


def item_text_spans(content: str) -> list[tuple[int, int]]:
    """Öğelerin kendi "metin" değerlerinin konumları; alıntıların metni hariç."""
    array = _answer_array_start(content)
    if array < 0:
        return []
    scanner = _TextScanner()
    position = array + 1
    while position < len(content) and scanner.stack:
        if content[position] == '"':
            position = scanner.read_string(content, position)
        else:
            scanner.read_structure(content[position])
            position += 1
    return scanner.spans


def closed_item_bounds(content: str) -> list[tuple[int, int]]:
    array = _answer_array_start(content)
    if array < 0:
        return []
    bounds: list[tuple[int, int]] = []
    depth = 0
    start = 0
    position = array + 1
    while position < len(content):
        character = content[position]
        if character == '"':
            position = _string_end(content, position + 1)
        elif character == "{":
            start = position if depth == 0 else start
            depth += 1
        elif character == "}":
            depth -= 1
            if depth == 0:
                bounds.append((start, position + 1))
        elif character == "]" and depth == 0:
            break
        position += 1
    return bounds


def _decode_partial(raw: str) -> str:
    """Yarım kaçış dizisiyle bitebilen JSON dizesini çözer."""
    for cut in range(_MAX_ESCAPE_TAIL):
        try:
            decoded: str = json.loads(f'"{raw[: len(raw) - cut]}"', strict=False)
            return decoded
        except ValueError:
            continue
    return ""


def _complete_words(text: str, is_open: bool) -> str:
    if not is_open:
        return text
    last_space = text.rfind(" ")
    return text[:last_space] if last_space >= 0 else ""


def judgeable(item: ModelItem | None, check: ItemCheck | None) -> bool:
    """Hakeme giden cümle: doğrulanan ya da tek sorunu belirsiz okuma olan; boş cümle gitmez."""
    if item is None or check is None:
        return False
    return check.ok or (check.only_uncertain and bool(item.text.strip()))


class StreamAssembler:
    """Metin hemen akar; öğeler sırayla ve yalnız doğrulandıktan sonra açılır.

    Hakem açıksa (judging) doğrulanan cümle hakemin kararını da bekler: çağrılar cümle kapanır
    kapanmaz paralel başlar, açılış sırası korunur. Hakemin geçirmediği cümle gizlenir. Tek sorunu
    belirsiz okuma olan cümle de hakeme gider; geçerse `item_unverified` olayında metni ve
    uyarısıyla açılır (doğrulanmış sayılmaz, seslendirilmez), hakem kapalıysa gizli kalır."""

    def __init__(
        self,
        sources: Mapping[int, PromptSource],
        language: str,
        emit: EventSink,
        asked: str = "",
        previous: str = "",
        document_labels: DocumentLabels | None = None,
        judging: Judging | None = None,
    ) -> None:
        self._judging = judging
        self._clock = (0.0, time.perf_counter())
        self._sources = sources
        self._qualifiers = build_qualifiers(sources, asked, previous, document_labels)
        self._language = language
        self._asked = asked
        self._emit = emit
        self.first_verified_seconds: float | None = None
        self._clear()

    def _clear(self) -> None:
        self._shown: dict[int, str] = {}
        self._said: set[str] = set()
        self._checked: list[tuple[ModelItem | None, ItemCheck | None]] = []
        self._cursor = 0
        self.verified: list[tuple[ModelItem, ItemCheck]] = []
        self._model_assumption = ""
        self._assumption_sent = False

    def feed(self, content: str, seconds: float) -> None:
        self._clock = (seconds, time.perf_counter())
        self._model_assumption = model_assumption(content)
        self._stream_text(content)
        self._check_closed_items(content)
        self._reveal(seconds)

    def _stream_text(self, content: str) -> None:
        closed = len(closed_item_bounds(content))
        for index, (start, end) in enumerate(item_text_spans(content)):
            if index < self._cursor:
                continue
            is_open = index >= closed and end >= len(content)
            text = _complete_words(_decode_partial(content[start:end]), is_open)
            masked = mask_values(text, self._language)
            if masked and masked != self._shown.get(index):
                self._shown[index] = masked
                self._emit({"type": "item_stream", "index": index, "text": masked})

    def _parse_item(self, raw: str) -> ModelItem | None:
        try:
            return ModelItem.model_validate(json.loads(raw, strict=False))
        except (ValueError, ValidationError):
            return None

    def _check_closed_items(self, content: str) -> None:
        bounds = closed_item_bounds(content)
        while len(self._checked) < len(bounds):
            start, end = bounds[len(self._checked)]
            item = self._parse_item(content[start:end])
            check = (
                verify_item(item, self._sources, self._language, self._qualifiers)
                if item is not None
                else None
            )
            self._checked.append((item, check))
            if self._judging is not None and item is not None and judgeable(item, check):
                self._judging(item).add_done_callback(self._judged)

    def _judged(self, task: "asyncio.Task[Judgement]") -> None:
        """Hakem akış sürerken ya da bittikten sonra cevap verir; süre son parçadan sayılır."""
        if not task.cancelled():
            seconds, at = self._clock
            self._reveal(seconds + time.perf_counter() - at)

    async def settle(self) -> None:
        """Akış bitti: bekleyen hakem kararları gelir (her biri kendi süre sınırıyla) ve kalan
        cümleler açılır."""
        if self._judging is None:
            return
        pending = [
            self._judging(item)
            for item, check in self._checked
            if item is not None and judgeable(item, check)
        ]
        if pending:
            await asyncio.gather(*pending)
            seconds, at = self._clock
            self._reveal(seconds + time.perf_counter() - at)

    def _reveal(self, seconds: float) -> None:
        while self._cursor < len(self._checked):
            index = self._cursor
            item, check = self._checked[index]
            passed = shown = item is not None and check is not None and check.ok
            if self._judging is not None and item is not None and judgeable(item, check):
                judgement = self._judging(item)
                if not judgement.done():
                    return
                shown = not judgement.result().hides
                passed = passed and shown
            # Hakemin geçirdiği belirsiz okuma: doğrulanmış sayılmaz, uyarıyla gösterilir (0068).
            warned = shown and not passed
            if shown and check is not None:
                self._announce_assumption(check)
            if item is not None and check is not None and passed and self._repeats(item):
                # Son cevapta da bir kez gösterilir (steps._without_repeats); akışta tekrar
                # ekrandan kalkar, seslendirilmez.
                self._emit({"type": "item_repeat", "index": index})
            elif item is not None and check is not None and passed:
                self._said.add(normalize(item.text))
                self.verified.append((item, check))
                if self.first_verified_seconds is None:
                    self.first_verified_seconds = seconds
                self._emit(
                    {
                        "type": "item_verified",
                        "index": index,
                        "text": item.text,
                        "source_numbers": list(check.source_numbers),
                        "from_ocr": check.from_ocr,
                        "has_code": code_source_number(item, self._sources) is not None,
                    }
                )
            else:
                numbers = list(check.source_numbers) if check is not None else []
                self._emit(
                    {
                        "type": "item_unverified",
                        "index": index,
                        "source_numbers": numbers,
                        "quote": check.quote if check is not None else None,
                        "notice": hidden_notice(
                            self._language,
                            any(number in self._sources for number in numbers),
                            check is not None and check.from_ocr,
                            warned,
                        ),
                        **({"text": item.text} if warned and item is not None else {}),
                    }
                )
            self._cursor += 1

    def _announce_assumption(self, check: ItemCheck) -> None:
        """Varsayım uyarısı gösterilen ilk cümleden önce bir kez gider; ses onu önce okur."""
        if self._assumption_sent:
            return
        notice = answer_assumption(
            self._model_assumption, check.assumed, self._asked, self._language
        )
        if notice:
            self._assumption_sent = True
            self._emit({"type": "assumption", "text": notice})

    def _repeats(self, item: ModelItem) -> bool:
        return normalize(item.text) in self._said

    def may_retry(self) -> bool:
        """Doğrulanmış içerik gösterildiyse başka sağlayıcıya geçilmez."""
        return not self.verified

    def reset(self) -> None:
        self._clear()
        self._emit({"type": "reset"})

    def interrupted(self) -> None:
        self._emit({"type": "incomplete", "message": localized(Message.INCOMPLETE, self._language)})

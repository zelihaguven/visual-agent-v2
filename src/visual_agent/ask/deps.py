"""Soru hattının girdisi ve dış bağımlılıkları."""

from collections.abc import Sequence
from dataclasses import dataclass
from typing import Protocol

from visual_agent.ask.streaming import EventSink
from visual_agent.catalog.identifiers import IdentifierIndex
from visual_agent.catalog.memory import DocumentCatalog
from visual_agent.domain.result import ConversationContext, Hit
from visual_agent.generation.helpers import IntentClassifier, Judge, Rewriter, Translator
from visual_agent.generation.openrouter import StreamCallbacks, StreamResult
from visual_agent.settings import (
    DEFAULT_INTENT_LIMIT_SECONDS,
    DEFAULT_REWRITE_LIMIT_SECONDS,
    DEFAULT_TOP_K,
    DEFAULT_TRANSLATION_LIMIT_SECONDS,
)


class Retriever(Protocol):
    async def search(
        self,
        query: str,
        bm25_query: str,
        doc_ids: Sequence[str] | None,
        top_k: int,
    ) -> list[Hit]: ...


class AnswerStreamer(Protocol):
    async def stream(
        self, messages: Sequence[dict[str, str]], callbacks: StreamCallbacks | None = None
    ) -> StreamResult: ...


@dataclass(frozen=True)
class AskRequest:
    question: str
    doc_ids: tuple[str, ...] | None = None
    on_event: EventSink | None = None
    context: ConversationContext | None = None
    all_documents: bool = False
    """Sorudaki kod aramayı kodun belgelerine daraltmaz ("Tüm belgelerde ara")."""


@dataclass(frozen=True)
class AskDeps:
    catalog: DocumentCatalog
    identifiers: IdentifierIndex
    retriever: Retriever
    answer_client: AnswerStreamer
    system_prompt: str
    translator: Translator | None = None
    answer_only_client: AnswerStreamer | None = None
    """Şemasında netleştirme türü olmayan cevap istemcisi: seçenekleri tek belgeye düşen
    netleştirmede bir kez daha sorulur (kararlar 0070); yoksa o soru "bulunamadı" olur."""
    top_k: int = DEFAULT_TOP_K
    translation_limit_seconds: float = DEFAULT_TRANSLATION_LIMIT_SECONDS
    rewriter: Rewriter | None = None
    rewrite_limit_seconds: float = DEFAULT_REWRITE_LIMIT_SECONDS
    intent_classifier: IntentClassifier | None = None
    intent_limit_seconds: float = DEFAULT_INTENT_LIMIT_SECONDS
    judge: Judge | None = None
    """Hakem (pilot); None ise kapalıdır ve hiçbir hakem isteği gitmez."""

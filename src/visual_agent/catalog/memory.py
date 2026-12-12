"""Bellekteki belge kataloğu: hazır belgelerin adı, dili ve kodları (SQLite kaydından kurulur)."""

import re
from collections.abc import Iterable

from visual_agent.domain.document import UNDETECTED_LANGUAGE, DocumentMeta
from visual_agent.verification.text import identifiers_in, model_numbers, turkish_lower

_MIN_TITLE_WORDS_FOR_MATCH = 2
_SQUASH_RE = re.compile(r"[\s\-_.]+")
_TITLE_PART_RE = re.compile(r"[\W_]+")


def _is_code_part(part: str) -> bool:
    return any(char.isdigit() for char in part) and any(char.isalpha() for char in part)


def squash(text: str) -> str:
    """Boşluk, tire ve nokta farklarını yok sayan karşılaştırma biçimi."""
    return _SQUASH_RE.sub("", turkish_lower(text, merge_dotless_i=True))


class DocumentCatalog:
    def __init__(self) -> None:
        self._documents: dict[str, DocumentMeta] = {}

    def add(self, meta: DocumentMeta) -> None:
        self._documents = {**self._documents, meta.doc_id: meta}

    def title(self, doc_id: str) -> str:
        return self._documents[doc_id].title

    def find_title(self, doc_id: str) -> str | None:
        """Silinmiş belgede None."""
        meta = self._documents.get(doc_id)
        return meta.title if meta is not None else None

    def doc_ids(self) -> tuple[str, ...]:
        return tuple(self._documents)

    def language(self, doc_id: str) -> str:
        meta = self._documents.get(doc_id)
        return meta.language if meta is not None else UNDETECTED_LANGUAGE

    def languages(self, doc_ids: Iterable[str]) -> list[str]:
        return list(dict.fromkeys(self._documents[doc_id].language for doc_id in doc_ids))

    def _names(self, meta: DocumentMeta) -> list[str]:
        names = [*identifiers_in(meta.title)]
        if len(meta.title.split()) >= _MIN_TITLE_WORDS_FOR_MATCH:
            names.append(meta.title)
        return names

    def mentioned_in(self, question: str, allowed: Iterable[str]) -> tuple[str, ...]:
        """Soruda başlığı, başlığındaki kodu ya da başlığındaki sayısal model numarası (harfsiz,
        en az 5 haneli; ör. dosya adındaki "6013448") birebir geçen belgeler."""
        target = squash(question)
        numbers = model_numbers(question)
        return tuple(
            doc_id
            for doc_id in allowed
            if any(squash(name) in target for name in self._names(self._documents[doc_id]))
            or numbers & model_numbers(self._documents[doc_id].title)
        )

    def is_document_name(self, identifier: str, doc_ids: Iterable[str]) -> bool:
        """Kod, verilen belgelerden birinin başlığındaki kod ya da başlığın harf ve rakam
        taşıyan bir bölümü mü ("6029278-SS27-…" başlığında "SS27"). Bölümler harf ve rakam
        dışındaki her işaretten ayrılır; yalnız harf ya da yalnız rakam olan bölüm ("en",
        "2024") kod sayılmaz."""
        target = squash(identifier)
        for doc_id in doc_ids:
            title = self._documents[doc_id].title
            parts = [part for part in _TITLE_PART_RE.split(title) if _is_code_part(part)]
            known = [*identifiers_in(title), *parts]
            if any(target == squash(name) for name in known):
                return True
        return False

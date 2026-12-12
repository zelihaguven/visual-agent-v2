"""Belgelerin biçimden bağımsız temsili."""

from enum import StrEnum

from pydantic import BaseModel, ConfigDict


class FrozenModel(BaseModel):
    model_config = ConfigDict(frozen=True)


class ChunkKind(StrEnum):
    TEXT = "text"
    TABLE_ROW = "table_row"
    CODE = "code"
    FIGURE = "figure"


class Box(FrozenModel):
    """Sayfa üzerinde sol-üst orijinli konum (point)."""

    page: int
    left: float
    top: float
    right: float
    bottom: float
    page_width: float
    page_height: float


class SourceLocation(FrozenModel):
    """PDF'te sayfa ve kutular, Excel'de sayfa adı ve satır; sayfasız metinde bölüm yolu."""

    page: int | None = None
    boxes: tuple[Box, ...] = ()
    sheet: str | None = None
    row: int | None = None
    section: str | None = None


UNDETECTED_LANGUAGE = ""
"""Yüklemede belgenin dili bilinmez; belge işlenince parçalarından okunur."""


class DocumentMeta(FrozenModel):
    doc_id: str
    title: str
    language: str = "tr"


class Chunk(FrozenModel):
    chunk_id: str
    doc_id: str
    kind: ChunkKind
    text: str
    title: str
    section: str = ""
    location: SourceLocation
    ocr_uncertain: tuple[str, ...] = ()
    from_ocr: bool = False
    table_note: str = ""
    """Tablo satırının bağlı olduğu tablo notu ve bölüm etiketi (bölüm adında da geçer)."""
    context_header: str = ""
    """Bağlam başlığı: bir LLM'in yazdığı, değerin tablosu, sütunları ve kapsamı. Etiketlerin her
    biri aynı sayfanın metninde birebir geçer (`ingest/context_header.py`); etiketin o değere ait
    olduğu doğrulanmamıştır. Yalnız aramaya girer; cevap modeline, hakeme ve doğrulayıcıya
    gitmez."""

    @property
    def embed_text(self) -> str:
        heading = f"{self.title} | {self.section}" if self.section else self.title
        if self.context_header:
            heading = f"{heading}\n{self.context_header}"
        return f"{heading}\n{self.text}"

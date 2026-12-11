"""Modelin cevabı, modele verilen kaynaklar ve doğrulama sonucu."""

from enum import StrEnum
from typing import Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

MIN_CLARIFY_OPTIONS = 1


class AnswerKind(StrEnum):
    ANSWER = "cevap"
    CLARIFY = "netlestirme"
    NOT_FOUND = "bulunamadi"


class VerificationStatus(StrEnum):
    VERIFIED = "verified"
    PARTIAL = "partial"
    FAILED = "failed"
    NOT_FOUND = "not_found"
    CLARIFY = "clarify"


class _Frozen(BaseModel):
    model_config = ConfigDict(frozen=True, populate_by_name=True)


class Quote(_Frozen):
    source_no: int = Field(alias="kaynak_no")
    text: str = Field(alias="metin")


class ModelItem(_Frozen):
    text: str = Field(alias="metin")
    quotes: tuple[Quote, ...] = Field(default=(), alias="alintilar")
    code_source_no: int | None = Field(default=None, alias="kod_kaynak_no")

    @model_validator(mode="after")
    def require_evidence(self) -> Self:
        if not self.quotes and self.code_source_no is None:
            raise ValueError("öğenin alıntısı ya da kod kaynağı olmalı")
        return self


class ClarifyOption(_Frozen):
    source_no: int = Field(alias="kaynak_no")


class ClarifyRequest(_Frozen):
    question: str = Field(alias="soru")
    options: tuple[ClarifyOption, ...] = Field(alias="secenekler")


class ModelAnswer(_Frozen):
    kind: AnswerKind = Field(alias="tur")
    items: tuple[ModelItem, ...] = Field(default=(), alias="cevap")
    clarify: ClarifyRequest | None = Field(default=None, alias="netlestirme")
    has_conflict: bool = Field(default=False, alias="celiski_var")
    assumption: str = Field(default="", alias="varsayim")
    """Sorudaki, cevabın kaynağında yazmayan niteleyici; cevap uyarıyla gösterilir."""

    @model_validator(mode="after")
    def require_consistent_kind(self) -> Self:
        if self.kind is AnswerKind.NOT_FOUND and self.items:
            raise ValueError("bulunamadı cevabı boş olmalı")
        if self.kind is AnswerKind.CLARIFY:
            enough = self.clarify is not None and len(self.clarify.options) >= MIN_CLARIFY_OPTIONS
            if not enough or self.items:
                raise ValueError(
                    f"netleştirme en az {MIN_CLARIFY_OPTIONS} seçenek ister ve cevap içeremez"
                )
        return self


class PromptSource(_Frozen):
    number: int
    text: str
    context: str = ""
    ocr_uncertain: tuple[str, ...] = ()
    is_code: bool = False
    is_table_row: bool = False
    """Tablo satırı tek bir ölçüye aittir; satırdaki kod o satırın değerini tanımlar."""
    from_ocr: bool = False
    language: str = ""
    """Belgenin katalogdaki dili; kaynaktaki yazıyla sayılar bu dile göre okunur."""
    title: str = ""
    """Belgenin adı; adındaki model numarası kullanıcı da söylediyse cümlede geçebilir."""


OCR_UNCERTAIN = "OCR değeri belirsiz"
"""Belirsiz okunan değerin sorunu bununla başlar; değer kaynakta yazıyor, iki okuma aynı değil."""


class ItemCheck(_Frozen):
    ok: bool
    from_ocr: bool
    problems: tuple[str, ...]
    source_numbers: tuple[int, ...]
    quote: str | None = None
    """Cümle yalnız kaynakta yazmayan birim yüzünden geçemediyse doğrulanmış alıntısı."""
    warned: bool = False
    """Doğrulanamadı ama hakem geçirdi: cümle uyarıyla gösterilir (kural 1, kararlar 0068)."""
    assumed: tuple[str, ...] = ()
    """Sorudaki, cümlenin kaynaklarında yazmayan kodlar: cevap varsayım uyarısıyla gösterilir."""

    @property
    def only_uncertain(self) -> bool:
        """Tek sorun belirsiz okuma: cümle hakeme gider, geçerse uyarıyla gösterilir. Kaynakta
        yazmayan değer ihtimali taşıyan her başka sorun cümleyi hakemsiz gizler."""
        return bool(self.problems) and all(p.startswith(OCR_UNCERTAIN) for p in self.problems)


class AnswerVerification(_Frozen):
    status: VerificationStatus
    items: tuple[ItemCheck, ...] = ()
    problems: tuple[str, ...] = ()
    clarify_options: tuple[int, ...] = ()

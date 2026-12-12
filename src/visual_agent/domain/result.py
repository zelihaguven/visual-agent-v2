"""Bir sorunun olası sonuçları: her çıkış kendi tipindedir."""

from typing import Literal

from pydantic import Field

from visual_agent.domain.answer import VerificationStatus
from visual_agent.domain.document import Chunk, FrozenModel, SourceLocation

# Sohbetin sonraki tura taşıdığı bağlam.
MAX_QUESTION_CHARS = 2000
_MAX_CONTEXT_DOCUMENTS = 20


class ConversationContext(FrozenModel):
    """Bağlam yalnız sorudur; önceki cevabın değerleri bilerek taşınmaz."""

    question: str = Field(min_length=1, max_length=MAX_QUESTION_CHARS)
    doc_ids: tuple[str, ...] = Field(default=(), max_length=_MAX_CONTEXT_DOCUMENTS)
    titles: tuple[str, ...] = Field(default=(), max_length=_MAX_CONTEXT_DOCUMENTS)


class Hit(FrozenModel):
    chunk: Chunk
    score: float


class Citation(FrozenModel):
    chunk_id: str
    doc_id: str
    title: str
    location: SourceLocation


class AnsweredItem(FrozenModel):
    text: str
    citations: tuple[Citation, ...]
    verified: bool
    from_ocr: bool = False
    code: str | None = None
    problems: tuple[str, ...] = ()
    source_quote: str | None = None
    """Cümle yalnız birim yüzünden gizlendiyse yerine gösterilen kaynak alıntısı."""
    notice: str = ""
    """Gizlenen cümlenin yerindeki ya da uyarılı cümlenin yanındaki metin, cevabın dilinde
    (`domain.messages`)."""
    warned: bool = False
    """Doğrulanamadı ama hakem geçirdi: metin uyarıyla gösterilir, seslendirilmez (0068)."""


class Answered(FrozenModel):
    status: VerificationStatus
    items: tuple[AnsweredItem, ...]
    has_conflict: bool = False
    problems: tuple[str, ...] = ()
    assumption: str = ""
    """Varsayım uyarısı, cevabın dilinde: sorudaki niteleyici cevabın kaynağında yazmıyor."""


class ClarifyChoice(FrozenModel):
    """Kullanıcının tek tıkla o belgede yeniden sorabileceği belge."""

    doc_id: str
    label: str


class Clarify(FrozenModel):
    question: str
    options: tuple[ClarifyChoice, ...] = ()


class Redirect(Clarify):
    """Yönlendirme: model belge içinde sormak istedi, düğme yok ve net cevap çıkmadı; kullanıcı
    soruyu daraltıp yeniden sorar (kararlar 0070). Metin bilginin belgede olduğunu iddia etmez.
    Arayüzde düğmesiz netleştirme gibi görünür, günlükte ve ölçümde ayrı türdür ("redirect")."""


class NotFound(FrozenModel):
    reason: str = ""
    suggestions: tuple[ClarifyChoice, ...] = ()
    """Sorulan kodu içeren, kapsam dışındaki belgeler; arayüz bunları düğme olarak gösterir."""
    problems: tuple[str, ...] = Field(default=(), exclude=True)
    """Cevap doğrulamada "bulunamadı"ya döndüyse cümlelerin sorunları; yalnız soru kaydına
    girer, arayüze gitmez."""


class Failed(FrozenModel):
    reason: str
    citations: tuple[Citation, ...] = ()


class InventoryDocument(FrozenModel):
    doc_id: str
    title: str
    codes: tuple[str, ...] = ()
    code_count: int = 0


class Inventory(FrozenModel):
    """Sayılar kayıtlardan gelir; liste uzunsa kesilir, sayı yine doğrudur."""

    documents: tuple[InventoryDocument, ...]
    document_count: int
    code_count: int


class SmallTalk(FrozenModel):
    """Selamlaşmaya verilen sabit cevap; model metni içermez."""

    text: str


AskResult = Answered | Clarify | Redirect | NotFound | Failed | Inventory | SmallTalk


JUDGE_PREFIX = "hakem: "
"""Hakemin gizlediği cümlenin sorunu bununla başlar: veto, "süre aşımı" ya da "hata"."""
JUDGE_VETO = JUDGE_PREFIX + "değer sorulan şeyin değeri değil"
"""Veto sorun türü; ardından gerekçe ve hakemin gösterdiği kaynak."""


class Judgement(FrozenModel):
    """Hakemin bir cümle için kararı ve çağrının kaydı (soru günlüğüne girer)."""

    text: str
    status: Literal["geçti", "veto", "süre aşımı", "hata"]
    reason: str = ""
    source_no: int | None = None
    """Hakemin gösterdiği, andığı şeyin doğru değerinin yazdığı kaynak."""
    seconds: float = 0.0
    cost_usd: float = 0.0

    @property
    def hides(self) -> bool:
        """Hakem geçirmediyse cümle gösterilmez: veto, süre aşımı ve hata (kararlar 0061)."""
        return self.status != "geçti"


class AskOutcome(FrozenModel):
    result: AskResult
    hits: tuple[Hit, ...] = ()
    timings: dict[str, float]
    cost_usd: float = 0.0
    provider: str | None = None
    first_verified_seconds: float | None = None
    provider_attempts: int = 0
    provider_seconds: float = 0.0
    provider_errors: tuple[tuple[str, str], ...] = ()
    """Cevap sağlayıcısı denemeleri sırayla: (sağlayıcı, hata metni; başarılıysa boş)."""
    question: str = ""
    context: ConversationContext | None = None
    scope: tuple[str, ...] | None = None
    """Aramanın yapıldığı belgeler; None bütün belgeler. Teşhis için kayda girer."""
    scope_inherited: bool = False
    scope_narrowed: bool = False
    """Arama sorudaki kodun belgelerine daraltıldı; bulunamadıysa tüm belgelerde aranabilir."""
    translation_failed: bool = False
    """Sorgu çevirisi gerekti ama süresinde gelmedi; arama özgün soruyla yapıldı."""
    translation_error: str | None = None
    """Çevirinin düşme nedeni: zaman aşımı ya da istisna sınıfı, kısa mesaj, sağlayıcı."""
    helper_providers: tuple[str, ...] = ()
    """Yardımcı model çağrılarına cevap veren sağlayıcılar, çağrı sırasıyla."""
    # Teşhis alanları (soru kaydı): cevap dili, BM25 sorgusu, modele giden soru, ham çıktı.
    answer_language: str = ""
    bm25_query: str | None = None
    ranking_query: tuple[str, str] | None = None
    """Belge düğmesinde öbekleri çıkarılmış sıralama sorguları (yoğun, BM25)."""
    model_question: str | None = None
    raw_output: str | None = None
    judgements: tuple[Judgement, ...] = ()
    """Hakem açıksa cümle başına karar, gerekçe, süre, maliyet."""

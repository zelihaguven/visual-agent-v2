"""Kullanıcıya giden sunucu metinleri, cevabın dilinde (Türkçe ya da İngilizce).

Arayüzün kendi metinleri (düğmeler, rozetler, panel başlıkları) Türkçe kalır; burada yalnız
sunucunun cevap yerine ya da cevapla birlikte gönderdiği metinler durur. Bilinmeyen dilde
Türkçe metin kullanılır.
"""

from collections.abc import Sequence
from enum import StrEnum

DEFAULT_LANGUAGE = "tr"


class Message(StrEnum):
    SERVICE_DOWN = "service_down"
    MODEL_FAILED = "model_failed"
    NO_ANSWER = "no_answer"
    INCOMPLETE = "incomplete"
    CANNOT_COMPLETE = "cannot_complete"
    CONTEXT_GONE = "context_gone"
    SAFE_CLARIFY = "safe_clarify"
    RELATED_LEAD = "related_lead"
    REDIRECT = "redirect"
    REDIRECT_LEAD = "redirect_lead"
    CODE_NOT_IN_SELECTED = "code_not_in_selected"
    CODE_NOT_FOUND = "code_not_found"
    HIDDEN = "hidden"
    HIDDEN_SEE_SOURCE = "hidden_see_source"
    HIDDEN_OCR = "hidden_ocr"
    UNCONFIRMED = "unconfirmed"
    ASSUMPTION = "assumption"
    ASSUMPTION_TERMS = "assumption_terms"
    MISSING_KEY = "missing_key"
    GENERIC_ERROR = "generic_error"


_TEXTS: dict[Message, dict[str, str]] = {
    Message.MISSING_KEY: {
        "tr": "Cevap servisi yapılandırılmamış. OpenRouter anahtarını ekleyin.",
        "en": "The answer service is not configured. Add the OpenRouter key.",
    },
    Message.GENERIC_ERROR: {
        "tr": "Cevap hazırlanırken bir sorun oluştu. Lütfen yeniden deneyin.",
        "en": "Something went wrong while preparing the answer. Please try again.",
    },
    Message.SERVICE_DOWN: {
        "tr": "Cevap servisi şu an kullanılamıyor. Bulunan kaynak sayfaları aşağıda.",
        "en": "The answer service is not available right now. The source pages found are below.",
    },
    Message.MODEL_FAILED: {
        "tr": "Model güvenilir bir cevap üretemedi. Değeri kaynaktan kontrol edin.",
        "en": "The model could not produce a reliable answer. Check the value in the source.",
    },
    Message.NO_ANSWER: {"tr": "Cevap üretilemedi.", "en": "No answer could be produced."},
    Message.INCOMPLETE: {
        "tr": "Cevap tamamlanamadı, kaynağa bakın.",
        "en": "The answer could not be completed; see the source.",
    },
    Message.CANNOT_COMPLETE: {
        "tr": "Soruyu önceki konuşmayla birleştiremedim. Model ya da konuyu da yazarak yeniden "
        "sorar mısınız?",
        "en": "I could not connect the question to the earlier conversation. Could you ask "
        "again with the model or topic?",
    },
    Message.CONTEXT_GONE: {
        "tr": "Önceki belge silinmiş ya da şu an yeniden işleniyor. Hangi belgeden soruyorsunuz?",
        "en": "The earlier document was deleted or is being reprocessed. Which document are "
        "you asking about?",
    },
    Message.SAFE_CLARIFY: {"tr": "Hangisi için soruyorsunuz?", "en": "Which one do you mean?"},
    Message.RELATED_LEAD: {
        "tr": "Doğrudan cevap bulunamadı. Aramada en yakın çıkan başlıklar: ",
        "en": "No direct answer was found. Closest headings in the search: ",
    },
    Message.REDIRECT: {
        "tr": "Bu soruya net bir cevap çıkaramadım. Sorunuzu ürün, beden ya da bölüm "
        "belirterek yeniden sorun.",
        "en": "I could not work out a clear answer to this question. Ask again naming the "
        "product, size or section.",
    },
    Message.REDIRECT_LEAD: {
        "tr": " En yakın bölüm başlıkları: ",
        "en": " Closest section headings: ",
    },
    Message.CODE_NOT_IN_SELECTED: {
        "tr": "{codes} seçilen belgelerde geçmiyor.",
        "en": "{codes} does not appear in the selected documents.",
    },
    Message.CODE_NOT_FOUND: {
        "tr": "{codes} belgelerde geçmiyor.",
        "en": "{codes} does not appear in the documents.",
    },
    Message.HIDDEN: {
        "tr": "Bu cümle kaynakla doğrulanamadığı için gösterilmiyor.",
        "en": "This sentence is not shown because it could not be verified against the source.",
    },
    Message.HIDDEN_SEE_SOURCE: {
        "tr": "Bu cümle kaynakla doğrulanamadığı için gösterilmiyor. Kaynağa bakın.",
        "en": "This sentence is not shown because it could not be verified against the source. "
        "See the source.",
    },
    Message.HIDDEN_OCR: {
        "tr": "Bu değeri doğrulayamadım. Kaynağı aşağıda; değeri oradan okuyun.",
        "en": "I could not verify this value. The source is below; read the value there.",
    },
    Message.ASSUMPTION: {
        "tr": "Sorudaki bir ayrıntı bu kaynakta geçmiyor; cevap en yakın kaynaktan, kontrol edin.",
        "en": "A detail of the question is not in this source; the answer is from the closest "
        "source, check it.",
    },
    Message.ASSUMPTION_TERMS: {
        "tr": "Sorudaki {terms} bu kaynakta geçmiyor; cevap en yakın kaynaktan, kontrol edin.",
        "en": "{terms} from the question is not in this source; the answer is from the closest "
        "source, check it.",
    },
    Message.UNCONFIRMED: {
        "tr": "Doğrulanamadı, kaynaktan kontrol edin.",
        "en": "Not verified, check it in the source.",
    },
}

VOICE_NOTICES: dict[str, dict[str, str]] = {
    "tr": {
        "clarify": "Netleştirmem gereken bir nokta var, ekrana bakın.",
        "not_found": (
            "Bu bilgi belgelerde bulunamadı. Soruyu başka sözcüklerle sorarsanız yeniden bakarım."
        ),
        "failed": "Cevap doğrulanamadı, ekrana bakın.",
        "partial": "Bazı değerler doğrulanamadı, ekrana bakın.",
        "from_ocr": "Bu cevap görsel ya da taramadan okundu, kaynağı ekrandan kontrol edin.",
        "ocr_hidden": "Bu değeri doğrulayamadım; değeri ekrandaki kaynaktan okuyun.",
        "incomplete": "Cevap tamamlanamadı, ekrana bakın.",
        "source_line": "Kaynaktaki satır ekranda gösteriliyor.",
    },
    "en": {
        "clarify": "I need to clarify something, please check the screen.",
        "not_found": "Not found in the documents. Ask in other words and I will look again.",
        "failed": "The answer could not be verified, please check the screen.",
        "partial": "Some values could not be verified, please check the screen.",
        "from_ocr": (
            "This answer was read from an image or scan, please check the source on screen."
        ),
        "ocr_hidden": "I could not verify this value; please read it from the source on screen.",
        "incomplete": "The answer could not be completed, please check the screen.",
        "source_line": "The source line is shown on the screen.",
    },
}
"""Sesli modda cevabın yerine okunan kısa uyarılar; ayrıntı ekranda."""

SMALL_TALK_REPLIES: dict[str, dict[str, str]] = {
    "tr": {
        "greeting": "Merhaba, nasıl yardımcı olabilirim?",
        "how_are_you": "İyiyim, teşekkürler. Nasıl yardımcı olabilirim?",
        "thanks": "Rica ederim. Başka bir sorunuz var mı?",
        "goodbye": "Görüşmek üzere, iyi çalışmalar.",
        "about_to_ask": "Tabii, sorunuzu dinliyorum.",
    },
    "en": {
        "greeting": "Hello, how can I help?",
        "how_are_you": "I am well, thank you. How can I help?",
        "thanks": "You are welcome. Anything else?",
        "goodbye": "Goodbye, have a good day.",
        "about_to_ask": "Sure, go ahead.",
    },
}


def localized(message: Message, language: str, **values: str) -> str:
    texts = _TEXTS[message]
    return texts.get(language, texts[DEFAULT_LANGUAGE]).format(**values)


def all_texts(message: Message) -> frozenset[str]:
    """Metnin bütün dillerdeki hâli: sonuçta bu uyarının olup olmadığını dil bilmeden denetler."""
    return frozenset(_TEXTS[message].values())


def assumption_notice(language: str, terms: Sequence[str]) -> str:
    """Varsayım uyarısı; terms boşsa hangi ayrıntı olduğu söylenmez."""
    if not terms:
        return localized(Message.ASSUMPTION, language)
    quoted = ", ".join(f"“{term}”" for term in terms)
    return localized(Message.ASSUMPTION_TERMS, language, terms=quoted)


def hidden_notice(language: str, has_sources: bool, from_ocr: bool, warned: bool = False) -> str:
    """Gizlenen cümlenin yerindeki metin; taramadan okunan değerde kullanıcı kaynağa yönelir.
    warned: cümle gizlenmedi, uyarıyla gösteriliyor; metin cümlenin yanındaki uyarıdır."""
    if warned:
        return localized(Message.UNCONFIRMED, language)
    if has_sources and from_ocr:
        return localized(Message.HIDDEN_OCR, language)
    return localized(Message.HIDDEN_SEE_SOURCE if has_sources else Message.HIDDEN, language)

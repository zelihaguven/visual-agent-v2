import { createContext, useContext } from "react";

/* Arayüzün sabit yazıları, iki dilde. Cevabın dili arayüzden bağımsızdır: sorunun dilini izler
   (sunucu). Sunucudan gelen metinler (cevap, uyarı, belge raporu) burada çevrilmez. */

export type Language = "tr" | "en";

const tr = {
  language: "tr" as Language,
  /** Dil düğmesi öbür dili gösterir. */
  switchLanguage: { label: "EN", aria: "Switch to English" },

  askFailed: "Cevap alınamadı. Bağlantınızı kontrol edip yeniden deneyin.",
  askStopped: "Soru durduruldu.",
  speakFailed: "Cevap seslendirilemedi. Yeniden deneyin.",
  heroTitle: "Belgelerinize sorun.",
  heroText: "Cevap, kaynağıyla birlikte gelir.",
  questionLabel: "Sorunuz",
  questionPlaceholder: "Sorunuzu yazın…",
  talkMode: "Konuşma Modu",
  stop: "Durdur",
  ask: "Sor",
  documents: "Belgeler",
  documentsWithCount: (count: number) => `Belgeler (${count})`,
  source: "Kaynak",
  home: "Ana Sayfa",
  homeLabel: "Ana Sayfaya Dön",
  close: "Kapat",
  cancel: "Vazgeç",
  audioUnavailable: "Sesli okuma şu an kullanılamıyor; cevap ekranda.",

  stages: {
    context: "Soru tamamlanıyor",
    scope: "Belgeler belirleniyor",
    intent: "Hazırlanıyor",
    retrieve: "Kaynaklar aranıyor",
    generate: "Cevap yazılıyor",
    verify: "Kaynakla kontrol ediliyor",
  } as Record<string, string>,
  stagePreparing: "Hazırlanıyor",
  valueMasked: "doğrulanıyor",
  inventoryTotal: (documents: number, codes: number) => `${documents} belge, ${codes} kod`,
  inventoryHint: "Bir konu ya da belge adı yazarsanız ona göre ararım.",
  moreCodes: (count: number) => ` ve ${count} kod daha`,
  inventoryAsk: "Hangisini soruyorsunuz?",
  notFoundInDocument: "Bu bilgi bu belgede yok.",
  notFoundForCode: "Bu bilgi bu kodun geçtiği belgelerde yok.",
  notFound: "Bu bilgi belgelerde bulunamadı.",
  notFoundRetry: "Soruyu başka sözcüklerle sorarsanız yeniden bakarım.",
  searchAll: "Tüm Belgelerde Ara",
  rephrased: "Anlaşılan soru:",

  badges: {
    verified: "Doğrulandı",
    partial: "Kısmen doğrulandı",
    failed: "Doğrulanamadı",
  },
  ocrBadge: "Taramadan okundu · kaynaktan kontrol edin",
  hiddenBadge: (count: number) => `Kısmen doğrulandı · ${count} cümle gizlendi`,
  sourceLineSpoken: "Kaynaktaki satır ekranda gösteriliyor.",
  sourceQuoteLabel: "Kaynaktaki metin",
  conflict: "Kaynaklar birbiriyle çelişiyor.",
  speech: {
    idle: "Cevabı Seslendir",
    loading: "Ses hazırlanıyor",
    playing: "Seslendirmeyi Durdur",
  },

  citations: "Kaynaklar",
  page: "Sayfa",
  pageShort: "s.",
  row: "satır",
  sourcePageAlt: (title: string, page: number) => `${title}, sayfa ${page}: vurgulu kaynak sayfa`,
  sourceLoading: "Kaynak açılıyor",
  sourceFailed: "Kaynak açılamadı.",

  contextLabel: "Bağlam",
  newTopic: "Yeni Konu",

  mic: {
    idle: "Konuşarak Sor",
    recording: "Kaydı Bitir",
    transcribing: "Yazıya çevriliyor",
  },
  notUnderstood: "Konuşma anlaşılamadı. Yeniden deneyin.",
  transcribeFailed: "Ses yazıya çevrilemedi. Yeniden deneyin ya da yazarak sorun.",
  noMicrophone: "Mikrofona erişilemedi. Tarayıcı iznini kontrol edin.",

  talk: {
    status: {
      starting: "Mikrofon açılıyor",
      listening: "Dinliyorum",
      thinking: "Bakıyorum",
      speaking: "Konuşuyorum",
      "not-heard": "Anlayamadım",
    },
    hints: {
      starting: "Bir saniye.",
      listening:
        "Sorunuzu bekliyorum. Bitince halkaya basın. Kapatmak için \"kapat\" deyin ya da bir şey söylemeden halkaya basın.",
      thinking: "Kaynaklarda arıyorum. Vazgeçmek için halkaya basın.",
      speaking: "Araya girip konuşursanız ya da halkaya basarsanız susarım.",
      "not-heard": "Bir daha söyler misiniz? Kodları harf harf söylemek işe yarar.",
    },
    voiceFailed: "Ses servisine ulaşılamadı. \"Yazarak Sor\"a basıp yazarak sorabilirsiniz.",
    interrupt: "Sözünü Kes",
    finish: "Bitti, Gönder",
    stopped: "Sesli mod durdu",
    region: "Konuşma modu",
    title: "Sesli Mod",
    heard: "Duyduğum",
    notHeard: "Ses geldi ama sözcükler çıkarılamadı.",
    nothingHeard: "Henüz bir şey duymadım.",
    sayAgain: "Tekrar Söyleyeceğim",
    closeVoice: "Sesli Modu Kapat",
    write: "Yazarak Sor",
  },

  landing: {
    ready: (count: number) => `${count} belge hazır`,
    pending: (count: number) => `${count} işleniyor`,
    failed: (count: number) => `${count} hata`,
    openDocuments: "Belgeleri Aç",
    empty: "Henüz belge yok.",
    talkTitle: "Sesli Sor",
    talkText: "Konuşma modunu açın.",
    addTitle: "Belge Ekle",
    addText: "PDF, Word, Excel ya da görsel yükleyin.",
  },

  docs: {
    status: {
      queued: "Kuyrukta",
      processing: "İşleniyor",
      failed: "Hata",
      waiting_reader: "Okuyucu bekleniyor",
    },
    reprocessQuestion: (title: string) => `"${title}" yeniden işlensin mi?`,
    reprocessBody:
      "Belge baştan okunur; parçaları ve arama dizini yenilenir. Bitene kadar belge işleniyor " +
      "görünür. Taranmış belgelerde dakikalar sürebilir.",
    reprocess: "Yeniden İşle",
    deleteQuestion: (title: string) => `"${title}" silinsin mi?`,
    deleteBody: "Belge, parçaları ve dosyaları kalıcı olarak silinir.",
    delete: "Sil",
    warnings: (title: string) => `${title} uyarıları`,
    imagesSkipped: (pages: number, images: number) =>
      `${pages} sayfada ${images} küçük görsel okunmadı`,
    uncertain: (count: number) =>
      `${count} değer net okunamadı; cevapta gizlenir. Gerekirse belgeden kontrol edin.`,
    listFailed: "Belge listesi alınamadı.",
    uploadFailed: "Belge yüklenemedi.",
    actionFailed: "İşlem tamamlanamadı.",
    groupLabel: "Yeni belgenin ekleneceği grup",
    groupAuto: "Otomatik (konuya göre)",
    newGroup: "Yeni grup…",
    newGroupName: "Yeni grubun adı",
    uploading: "Yükleniyor",
    add: "Belge Ekle",
    upload: "Belge Yükle",
    empty: "Soru sormak için önce bir belge ekleyin.",
    duplicateTitle: "Bu içerikte bir belge zaten var. Yine de eklensin mi?",
    duplicateBody: (file: string, existing: string) =>
      `"${file}", yüklü "${existing}" ile aynı içerikte. Ayrı bir belge olarak eklenir; mevcut belge değişmez.`,
    addAnyway: "Yine de Ekle",
    phases: ["Hazırlanıyor", "Okunuyor", "Parçalanıyor", "İndeksleniyor"],
    stepPage: "Sayfa",
    stepText: "metin çıkarılıyor",
    stepImage: "Görsel",
    progress: "İşleme ilerlemesi",
    outdated: "Eski kural",
    reprocessDocument: (title: string) => `${title} Belgesini Yeniden İşle`,
    busyReprocess: "Belge işlenirken yeniden işlenemez.",
    deleteDocument: (title: string) => `${title} Belgesini Sil`,
    outdatedNote: "Eski okuma kuralıyla işlendi; güncel kuralla okunması için yeniden işleyin.",
    /** Dosya türüne göre grupların görünen adı (documentGroups.ts); konu grupları çevrilmez. */
    groupNames: {} as Record<string, string>,
  },
  uploadLimit: (megabytes: number) => `Dosya ${megabytes} MB sınırını aşıyor.`,
};

export type Strings = typeof tr;

const en: Strings = {
  language: "en",
  switchLanguage: { label: "TR", aria: "Türkçeye geç" },

  askFailed: "Could not get an answer. Check your connection and try again.",
  askStopped: "Question stopped.",
  speakFailed: "Could not read the answer aloud. Try again.",
  heroTitle: "Ask your documents.",
  heroText: "The answer comes with its source.",
  questionLabel: "Your question",
  questionPlaceholder: "Type your question…",
  talkMode: "Voice Mode",
  stop: "Stop",
  ask: "Ask",
  documents: "Documents",
  documentsWithCount: (count) => `Documents (${count})`,
  source: "Source",
  home: "Home",
  homeLabel: "Back to Home",
  close: "Close",
  cancel: "Cancel",
  audioUnavailable: "Reading aloud is not available right now; the answer is on screen.",

  stages: {
    context: "Completing the question",
    scope: "Choosing documents",
    intent: "Preparing",
    retrieve: "Searching sources",
    generate: "Writing the answer",
    verify: "Checking against the source",
  },
  stagePreparing: "Preparing",
  valueMasked: "verifying",
  inventoryTotal: (documents, codes) => `${documents} documents, ${codes} codes`,
  inventoryHint: "Type a topic or a document name and I will search for it.",
  moreCodes: (count) => ` and ${count} more codes`,
  inventoryAsk: "Which one are you asking about?",
  notFoundInDocument: "This information is not in this document.",
  notFoundForCode: "This information is not in the documents that mention this code.",
  notFound: "This information was not found in the documents.",
  notFoundRetry: "Ask in other words and I will look again.",
  searchAll: "Search All Documents",
  rephrased: "Understood question:",

  badges: {
    verified: "Verified",
    partial: "Partly verified",
    failed: "Not verified",
  },
  ocrBadge: "Read from a scan · check the source",
  hiddenBadge: (count) =>
    `Partly verified · ${count} ${count === 1 ? "sentence" : "sentences"} hidden`,
  // Sunucunun sesli uyarısıyla aynı (messages.py, VOICE_NOTICES "source_line"): sesi önbellekte.
  sourceLineSpoken: "The source line is shown on the screen.",
  sourceQuoteLabel: "Text in the source",
  conflict: "The sources contradict each other.",
  speech: {
    idle: "Read Answer Aloud",
    loading: "Preparing audio",
    playing: "Stop Reading",
  },

  citations: "Sources",
  page: "Page",
  pageShort: "p.",
  row: "row",
  sourcePageAlt: (title, page) => `${title}, page ${page}: source page with highlight`,
  sourceLoading: "Opening source",
  sourceFailed: "Could not open the source.",

  contextLabel: "Context",
  newTopic: "New Topic",

  mic: {
    idle: "Ask by Voice",
    recording: "Stop Recording",
    transcribing: "Transcribing",
  },
  notUnderstood: "Could not understand the speech. Try again.",
  transcribeFailed: "Could not transcribe the audio. Try again or type your question.",
  noMicrophone: "Could not access the microphone. Check the browser permission.",

  talk: {
    status: {
      starting: "Opening microphone",
      listening: "Listening",
      thinking: "Looking",
      speaking: "Speaking",
      "not-heard": "Didn't catch that",
    },
    hints: {
      starting: "One moment.",
      listening:
        "Waiting for your question. Tap the ring when you finish. To close, say \"close\" or tap the ring without saying anything.",
      thinking: "Searching the sources. Tap the ring to cancel.",
      speaking: "If you start talking or tap the ring, I will stop.",
      "not-heard": "Could you say that again? Spelling codes letter by letter helps.",
    },
    voiceFailed: "Could not reach the voice service. Tap \"Type Instead\" to ask in writing.",
    interrupt: "Interrupt",
    finish: "Done, Send",
    stopped: "Voice mode stopped",
    region: "Voice mode",
    title: "Voice Mode",
    heard: "What I heard",
    notHeard: "Sound came through but no words could be made out.",
    nothingHeard: "I haven't heard anything yet.",
    sayAgain: "I'll Say It Again",
    closeVoice: "Close Voice Mode",
    write: "Type Instead",
  },

  landing: {
    ready: (count) => `${count} ${count === 1 ? "document" : "documents"} ready`,
    pending: (count) => `${count} processing`,
    failed: (count) => `${count} ${count === 1 ? "error" : "errors"}`,
    openDocuments: "Open Documents",
    empty: "No documents yet.",
    talkTitle: "Ask by Voice",
    talkText: "Open voice mode.",
    addTitle: "Add Document",
    addText: "Upload a PDF, Word, Excel file or an image.",
  },

  docs: {
    status: {
      queued: "Queued",
      processing: "Processing",
      failed: "Error",
      waiting_reader: "Waiting for reader",
    },
    reprocessQuestion: (title) => `Reprocess "${title}"?`,
    reprocessBody:
      "The document is read again from the start; its parts and search index are rebuilt. " +
      "It shows as processing until done. Scanned documents can take minutes.",
    reprocess: "Reprocess",
    deleteQuestion: (title) => `Delete "${title}"?`,
    deleteBody: "The document, its parts and its files are deleted permanently.",
    delete: "Delete",
    warnings: (title) => `${title} warnings`,
    imagesSkipped: (pages, images) =>
      `${images} small ${images === 1 ? "image" : "images"} not read on ${pages} ${pages === 1 ? "page" : "pages"}`,
    uncertain: (count) =>
      `${count} ${count === 1 ? "value" : "values"} could not be read clearly; hidden in answers. Check the document if needed.`,
    listFailed: "Could not load the document list.",
    uploadFailed: "Could not upload the document.",
    actionFailed: "The action could not be completed.",
    groupLabel: "Group for the new document",
    groupAuto: "Automatic (by topic)",
    newGroup: "New group…",
    newGroupName: "Name of the new group",
    uploading: "Uploading",
    add: "Add Document",
    upload: "Upload Document",
    empty: "Add a document first to ask questions.",
    duplicateTitle: "A document with this content already exists. Add it anyway?",
    duplicateBody: (file, existing) =>
      `"${file}" has the same content as the uploaded "${existing}". It is added as a separate document; the existing one does not change.`,
    addAnyway: "Add Anyway",
    phases: ["Preparing", "Reading", "Splitting", "Indexing"],
    stepPage: "Page",
    stepText: "extracting text",
    stepImage: "Image",
    progress: "Processing progress",
    outdated: "Old rule",
    reprocessDocument: (title) => `Reprocess ${title}`,
    busyReprocess: "A document cannot be reprocessed while it is processing.",
    deleteDocument: (title) => `Delete ${title}`,
    outdatedNote: "Processed with an old reading rule; reprocess it to read it with the current rule.",
    groupNames: { Görsel: "Image", Diğer: "Other" },
  },
  uploadLimit: (megabytes) => `The file exceeds the ${megabytes} MB limit.`,
};

export const STRINGS: Record<Language, Strings> = { tr, en };

const LanguageContext = createContext<Strings>(tr);

export const LanguageProvider = LanguageContext.Provider;

/** Bileşenin yazıları; sağlayıcı yoksa (tek bileşen testleri) Türkçe. */
export function useStrings(): Strings {
  return useContext(LanguageContext);
}

const STORAGE_KEY = "va-language";

/** Tarayıcıda saklanan seçim; okunamazsa Türkçe. */
export function storedLanguage(): Language {
  try {
    return window.localStorage.getItem(STORAGE_KEY) === "en" ? "en" : "tr";
  } catch {
    return "tr";
  }
}

export function storeLanguage(language: Language): void {
  try {
    window.localStorage.setItem(STORAGE_KEY, language);
  } catch {
    // Saklanamazsa seçim yalnız bu sayfa açıkken geçerli.
  }
}

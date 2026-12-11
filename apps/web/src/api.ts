export type Location = {
  page: number | null;
  sheet: string | null;
  row: number | null;
  section?: string | null;
};

export type Citation = {
  chunk_id: string;
  doc_id: string;
  title: string;
  location: Location;
};

export type AnsweredItem = {
  text: string;
  citations: Citation[];
  verified: boolean;
  from_ocr: boolean;
  code: string | null;
  source_quote?: string | null;
  /** Gizlenen cümlenin yerindeki ya da uyarılı cümlenin yanındaki metin; sunucudan. */
  notice?: string;
  /** Doğrulanamadı ama hakem geçirdi: metin uyarıyla gösterilir, seslendirilmez. */
  warned?: boolean;
};

/** Kullanıcının tek tıkla o belgede yeniden sorabileceği belge. */
export type DocumentChoice = { doc_id: string; label: string };

export type AskResult =
  | {
      kind: "answered";
      status: "verified" | "partial" | "failed";
      items: AnsweredItem[];
      has_conflict: boolean;
      /** Cevabın tanılarının türleri; akışı yarıda kalan cevapta "Cevap tamamlanamadı…". */
      problems: string[];
      /** Varsayım uyarısı: sorudaki bir ayrıntı cevabın kaynağında yazmıyor. */
      assumption?: string;
    }
  | { kind: "clarify"; question: string; options: DocumentChoice[] }
  | { kind: "not_found"; reason: string; suggestions: DocumentChoice[] }
  | { kind: "small_talk"; text: string }
  | {
      kind: "inventory";
      documents: { doc_id: string; title: string; codes: string[]; code_count: number }[];
      document_count: number;
      code_count: number;
    }
  | { kind: "failed"; reason: string; citations: Citation[] };

export type ConversationContext = {
  question: string;
  doc_ids: string[];
  titles: string[];
};

export type AskEvent =
  | { type: "status"; stage: string }
  | { type: "resolved"; question: string }
  | { type: "searching" }
  | { type: "sources"; sources: Citation[] }
  | { type: "item_stream"; index: number; text: string }
  | {
      type: "item_verified";
      index: number;
      text: string;
      source_numbers: number[];
      from_ocr: boolean;
      has_code: boolean;
    }
  /** Aynı doğrulanmış cümlenin tekrarı: akışta gösterilmez, seslendirilmez. */
  | { type: "item_repeat"; index: number }
  | { type: "item_audio"; index: number; audio: string; mime: string }
  | { type: "audio_unavailable" }
  | {
      type: "item_unverified";
      index: number;
      source_numbers: number[];
      quote?: string | null;
      notice?: string;
      /** Yalnız uyarıyla gösterilen cümlede gelir; gizlenen cümlenin metni cihaza gitmez. */
      text?: string;
    }
  /** Varsayım uyarısı; gösterilen ilk cümleden önce gelir. */
  | { type: "assumption"; text: string }
  | { type: "reset" }
  | { type: "incomplete"; message: string }
  | {
      type: "done";
      result: AskResult;
      scope_inherited: boolean;
      scope_narrowed: boolean;
      context: ConversationContext | null;
    }
  | { type: "error"; message: string };

export type DocumentStatus = "queued" | "processing" | "ready" | "failed" | "waiting_reader";

export type DocumentReport = {
  warnings: string[];
  uncertain_values: number;
};

export type DocumentInfo = {
  doc_id: string;
  title: string;
  filename: string;
  status: DocumentStatus;
  error: string | null;
  report: DocumentReport | null;
  outdated?: boolean;
  /** Belge grubu: yüklerken seçilen ya da sunucunun verdiği konu; belgeler buna göre gruplanır. */
  group?: string | null;
  /** İşlenen belgenin adımı; sayfa ve görsel okunurken işlenen ve toplam sayı. */
  progress?: ProcessingProgress | null;
};

export type ProcessingStep = "prepare" | "pages" | "text" | "images" | "chunks" | "index";

/** total 0 ise adımın sayısı bilinmiyor (dönüştürme, metin, parçalama, indeksleme). */
export type ProcessingProgress = { step: ProcessingStep; done: number; total: number };

export type SourceView =
  | { kind: "page"; page: number; title: string; image_url: string }
  | {
      kind: "sheet";
      sheet: string;
      title: string;
      highlight_row: number;
      rows: { row: number; text: string }[];
    }
  | { kind: "text"; text: string; section?: string | null };

export type PhraseAudio = { audio: string; mime: string };
export type VoicePhrases = { greeting: PhraseAudio; waiting: PhraseAudio[] };

const EVENT_SEPARATOR = "\n\n";
const DATA_PREFIX = "data: ";
const INCOMPLETE_STREAM = "Cevap akışı sonuç gelmeden kapandı.";

function parseEvent(block: string): AskEvent | null {
  return block.startsWith(DATA_PREFIX)
    ? (JSON.parse(block.slice(DATA_PREFIX.length)) as AskEvent)
    : null;
}

export async function askQuestion(
  question: string,
  docIds: string[] | null,
  context: ConversationContext | null,
  speak: boolean,
  onEvent: (event: AskEvent) => void,
  signal?: AbortSignal,
  dictated = false,
  allDocuments = false,
): Promise<void> {
  const response = await fetch("/api/ask", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    signal,
    body: JSON.stringify({
      question,
      ...(docIds ? { doc_ids: docIds } : {}),
      ...(context ? { context } : {}),
      ...(speak ? { speak } : {}),
      ...(dictated ? { input_mode: "voice" } : {}),
      ...(allDocuments ? { all_documents: true } : {}),
    }),
  });
  if (!response.ok || response.body === null) {
    throw new Error(`Soru gönderilemedi: ${response.status}`);
  }
  const reader = response.body.pipeThrough(new TextDecoderStream()).getReader();
  let buffer = "";
  let finished = false;
  const deliver = (block: string) => {
    const event = parseEvent(block);
    if (event !== null) {
      finished ||= event.type === "done" || event.type === "error";
      onEvent(event);
    }
  };
  for (;;) {
    const { done, value } = await reader.read();
    if (done) {
      break;
    }
    buffer += value;
    const blocks = buffer.split(EVENT_SEPARATOR);
    buffer = blocks.pop() ?? "";
    blocks.forEach(deliver);
  }
  deliver(buffer);
  // Sonuç ya da hata gelmeden kapanan akış sessiz kalmaz: çağıran hata gösterir.
  if (!finished) {
    throw new Error(INCOMPLETE_STREAM);
  }
}

async function readError(response: Response): Promise<string> {
  try {
    const body = (await response.json()) as { detail?: unknown };
    return typeof body.detail === "string" ? body.detail : "İşlem tamamlanamadı.";
  } catch {
    return "İşlem tamamlanamadı.";
  }
}

export async function listDocuments(signal?: AbortSignal): Promise<DocumentInfo[]> {
  const response = await fetch("/api/documents", { signal });
  if (!response.ok) {
    throw new Error(await readError(response));
  }
  return (await response.json()) as DocumentInfo[];
}

/** Aynı içerikte (SHA-256) bir belge yüklü: sunucu dosyayı saklamadı, kullanıcıya sorulur. */
export class DuplicateDocumentError extends Error {
  constructor(readonly existing: string) {
    super(`"${existing}" ile aynı içerikte bir belge zaten var.`);
  }
}

/** Grup boşsa sunucu belgeye konu adı verince grup o olur. */
export async function uploadDocument(file: File, group = "", allowDuplicate = false): Promise<void> {
  const form = new FormData();
  form.append("file", file);
  if (group.trim()) {
    form.append("group", group.trim());
  }
  if (allowDuplicate) {
    form.append("allow_duplicate", "true");
  }
  const response = await fetch("/api/documents", { method: "POST", body: form });
  if (response.status === 409) {
    const body = (await response.json().catch(() => ({}))) as { detail?: { duplicate_of?: unknown } };
    const existing = body.detail?.duplicate_of;
    if (typeof existing === "string") {
      throw new DuplicateDocumentError(existing);
    }
  }
  if (!response.ok) {
    throw new Error(await readError(response));
  }
}

export async function deleteDocument(docId: string): Promise<void> {
  const response = await fetch(`/api/documents/${encodeURIComponent(docId)}`, {
    method: "DELETE",
  });
  if (!response.ok) {
    throw new Error(await readError(response));
  }
}

export async function reprocessDocument(docId: string): Promise<void> {
  const response = await fetch(`/api/documents/${encodeURIComponent(docId)}/reprocess`, {
    method: "POST",
  });
  if (!response.ok) {
    throw new Error(await readError(response));
  }
}

export async function fetchSource(chunkId: string): Promise<SourceView> {
  const response = await fetch(`/api/chunks/${encodeURIComponent(chunkId)}/source`);
  if (!response.ok) {
    throw new Error(await readError(response));
  }
  return (await response.json()) as SourceView;
}

/** Türkçe sunucunun varsayılanı (ayardaki konuşma dili); yalnız İngilizce adreste söylenir. */
function languageQuery(language: "tr" | "en"): string {
  return language === "en" ? "?lang=en" : "";
}

/** Kayıt ham gövde olarak gider; sunucu onu yalnız bellekte okur (diske yazılmaz). */
export async function transcribeAudio(audio: Blob, language: "tr" | "en" = "tr"): Promise<string> {
  const response = await fetch(`/api/transcribe${languageQuery(language)}`, {
    method: "POST",
    body: audio,
    headers: { "Content-Type": audio.type },
  });
  if (!response.ok) {
    throw new Error(await readError(response));
  }
  return ((await response.json()) as { text: string }).text;
}

/** Sunucuda ses servisi yoksa (503) null; geçici hatalarda hata fırlatır. */
export async function fetchVoicePhrases(
  signal: AbortSignal,
  language: "tr" | "en" = "tr",
): Promise<VoicePhrases | null> {
  const response = await fetch(`/api/voice/phrases${languageQuery(language)}`, { signal });
  if (response.status === 503) {
    return null;
  }
  if (!response.ok) {
    throw new Error(await readError(response));
  }
  return (await response.json()) as VoicePhrases;
}

export type SpokenItem = { text: string; has_code: boolean };

export async function requestSpeech(
  items: SpokenItem[],
  question: string,
): Promise<PhraseAudio[]> {
  const response = await fetch("/api/speak", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ items, question }),
  });
  if (!response.ok) {
    throw new Error(await readError(response));
  }
  return ((await response.json()) as { audios: PhraseAudio[] }).audios;
}

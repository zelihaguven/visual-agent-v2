import type { AskEvent, AskResult, Citation } from "./api";
import { STRINGS } from "./i18n";

export type ItemState = "streaming" | "verified" | "unverified";

export type TurnItem = {
  state: ItemState;
  text: string;
  sourceNumbers: number[];
  quote?: string | null;
  notice?: string;
};

export type Turn = {
  id: string;
  question: string;
  resolvedQuestion: string | null;
  scopeInherited: boolean;
  /** Arama sorudaki kodun belgelerine daraltıldı. */
  scopeNarrowed: boolean;
  stage: string | null;
  sources: Citation[];
  items: Record<number, TurnItem>;
  result: AskResult | null;
  notice: string | null;
  /** Varsayım uyarısı: cevabın başında gösterilir. */
  assumption: string | null;
  error: string | null;
};

export function newTurn(id: string, question: string): Turn {
  return {
    id,
    question,
    resolvedQuestion: null,
    scopeInherited: false,
    scopeNarrowed: false,
    stage: null,
    sources: [],
    items: {},
    result: null,
    notice: null,
    assumption: null,
    error: null,
  };
}

function withItem(turn: Turn, index: number, item: TurnItem): Turn {
  return { ...turn, items: { ...turn.items, [index]: item } };
}

/** audioUnavailable: arayüzün dilinde, ses gelmeyince gösterilen not. */
export function applyEvent(
  turn: Turn,
  event: AskEvent,
  audioUnavailable = STRINGS.tr.audioUnavailable,
): Turn {
  switch (event.type) {
    case "status":
      return { ...turn, stage: event.stage };
    case "resolved":
      return { ...turn, resolvedQuestion: event.question };
    case "sources":
      return { ...turn, sources: event.sources };
    case "item_stream":
      if (turn.items[event.index]?.state === "verified") {
        return turn;
      }
      return withItem(turn, event.index, {
        state: "streaming",
        text: event.text,
        sourceNumbers: [],
      });
    case "item_verified":
      return withItem(turn, event.index, {
        state: "verified",
        text: event.text,
        sourceNumbers: event.source_numbers,
      });
    case "item_unverified":
      return withItem(turn, event.index, {
        state: "unverified",
        text: event.text ?? "",
        sourceNumbers: event.source_numbers,
        quote: event.quote ?? null,
        notice: event.notice ?? "",
      });
    case "item_repeat":
      return {
        ...turn,
        items: Object.fromEntries(
          Object.entries(turn.items).filter(([index]) => Number(index) !== event.index),
        ),
      };
    case "searching":
    case "item_audio":
      return turn;
    case "audio_unavailable":
      return { ...turn, notice: audioUnavailable };
    case "assumption":
      return { ...turn, assumption: event.text };
    case "reset":
      return { ...turn, items: {}, assumption: null };
    case "incomplete":
      return { ...turn, notice: event.message };
    case "done":
      return {
        ...turn,
        result: event.result,
        // Son cevap uyarının tam metnini taşır; model varsayımı geç yazdıysa ilk kez burada gelir.
        assumption: event.result.kind === "answered" ? event.result.assumption || null : null,
        scopeInherited: event.scope_inherited,
        scopeNarrowed: event.scope_narrowed,
        stage: null,
      };
    case "error":
      // Gelmiş cevap geri alınmaz; sonradan gelen hata yalnız uyarı olur.
      return turn.result !== null
        ? { ...turn, notice: event.message, stage: null }
        : { ...turn, error: event.message, stage: null };
  }
}

import type { CSSProperties } from "react";

import type { AskResult, SpokenItem } from "../api";
import { STRINGS, useStrings, type Strings } from "../i18n";
import { CitationList, type OpenSource } from "./Citations";

/* Bitmiş cevabın gösterimi: doğrulama rozeti, büyük değer, gizlenen cümleler ve seslendirme.
   "Yanlış değer doğrulanmış gibi gösterilmez" kuralının görünüm tarafı burada toplanır. */

type AnsweredResult = Extract<AskResult, { kind: "answered" }>;
type AnsweredItem = AnsweredResult["items"][number];

const BADGE_TONES = { verified: "ok", partial: "warn", failed: "bad" } as const;

type Badge = { label: string; tone: "ok" | "warn" | "bad" };

/** Kısmi durumun tek nedeni taranmış kaynak mı (gizlenen ya da eksik cümle yok). */
function isOnlyScanned(result: AnsweredResult): boolean {
  return (
    result.status === "partial" &&
    result.problems.length === 0 &&
    result.items.every((item) => item.verified) &&
    result.items.some((item) => item.from_ocr)
  );
}

/** Kısmi durumun tek nedeni taranmış kaynaksa rozet bunu söyler; akışı yarıda kalan cevap sorun
 * taşır ve "Kısmen doğrulandı" kalır. Doğrulanamayan cevapta en az bir cümle doğrulandıysa rozet
 * gizlenen cümle sayısını söyler (yalnız görünüm; durum aynı). Yalnız uyarılı cümlelerden oluşan
 * cevabın rozeti "Doğrulanamadı" kalır. */
function badgeFor(result: AnsweredResult, text: Strings): Badge {
  if (result.assumption && result.status === "partial") {
    // Varsayımla verilen cevap: değerler doğrulandı ama soru tam bu kaynağın sorusu değil.
    return { label: text.badges.partial, tone: "warn" };
  }
  if (isOnlyScanned(result)) {
    return { label: text.ocrBadge, tone: "warn" };
  }
  const hidden = result.items.filter((item) => !item.verified && !item.warned).length;
  if (result.status === "failed" && result.items.some((item) => item.verified)) {
    // Gizlenen yoksa doğrulanmayanların hepsi uyarıyla gösteriliyor.
    return hidden > 0
      ? { label: text.hiddenBadge(hidden), tone: "warn" }
      : { label: text.badges.partial, tone: "warn" };
  }
  return { label: text.badges[result.status], tone: BADGE_TONES[result.status] };
}

/** Düz sayı ("38,0", "1200"); işaretli, aralıklı, kesirli ya da ayraçlı yazım değil. */
const PLAIN_NUMBER = /^\d+(?:[.,]\d+)?$/;
/** Harfle başlayıp tire ya da alt çizgiyle bağlı kod: GML-6473, TT-100156, MUSTERI_KODU. */
const JOINED_CODE = /^\p{L}[\p{L}\d]*(?:[-_][\p{L}\d]+)+$/u;
/** Sözcüğün çevresindeki noktalama ve Türkçe ek ("94'tür", "(38,0)"). */
const WORD_EDGES = /^[("“'‘[]+|['’]\p{L}*[.,;:!?)"”\]]*$|[.,;:!?)"”\]]+$/gu;

/** Tek doğrulanmış cümlede tek düz sayı varsa büyük gösterilir. Tutucu: rakam taşıyan her sözcük
 * ya düz sayı ya kod olmalı; "1-5", "M8x1,25", "27½", "−5", "%15", "10x20" gibi bir yazım varsa
 * hiç büyük değer gösterilmez (sayının bir parçasını büyük göstermek yanlış değer olur).
 * Yalnız doğrulanmış dijital cevapta: taramadan okunan değer (iki okuyucu aynı yanlışı okuyabilir),
 * akışı yarıda kalan ya da kaynakları çelişen cevap büyümez; doğrulanmamış değer hiç büyümez. */
function headlineValue(result: AnsweredResult): string | null {
  const [only, ...rest] = result.items;
  if (result.status !== "verified" || result.has_conflict || only === undefined || rest.length > 0) {
    return null;
  }
  if (!only.verified || only.from_ocr || only.code !== null) {
    return null;
  }
  const values: string[] = [];
  for (const word of only.text.split(/\s+/)) {
    const core = word.replace(WORD_EDGES, "");
    if (!/\d/.test(word)) {
      continue;
    }
    if (PLAIN_NUMBER.test(core)) {
      values.push(core);
    } else if (!JOINED_CODE.test(core)) {
      return null;
    }
  }
  return values.length === 1 ? values[0] : null;
}

/** Alıntı birden çok bedenin değerini taşıyabilir; sesle okunmaz, ekranda olduğu söylenir. */
export const SOURCE_LINE_SPOKEN = STRINGS.tr.sourceLineSpoken;

/** Cümle yalnız kaynakta yazmayan birim yüzünden gizlendiyse kaynağın kendi yazdığı gösterilir. */
export const SOURCE_QUOTE_LABEL = STRINGS.tr.sourceQuoteLabel;

/** Kaynak alıntısı nötr metin; gizleme mesajı (sunucudan, cevabın dilinde) uyarı rengiyle.
 * text: uyarıyla gösterilen cümle; uyarı cümlenin önünde, kaynak bağlantısı hemen altında. */
export function HiddenText({
  quote,
  notice,
  text,
}: {
  quote?: string | null;
  notice?: string;
  text?: string;
}) {
  const strings = useStrings();
  return quote ? (
    <span className="source-quote">
      <span className="quote-label">{strings.sourceQuoteLabel}</span> <q>{quote}</q>
    </span>
  ) : (
    <>
      <span className="hidden-note">{notice}</span>
      {text}
    </>
  );
}

/** Art arda gelen, aynı uyarıyı taşıyan gizli cümleler tek satırda toplanır; kaynakları birleşir. */
function mergeHidden(items: AnsweredItem[]): AnsweredItem[] {
  const merged: AnsweredItem[] = [];
  for (const item of items) {
    const last = merged.at(-1);
    const repeats =
      last !== undefined &&
      !item.verified &&
      !last.verified &&
      !item.warned &&
      !last.warned &&
      !item.source_quote &&
      !last.source_quote &&
      item.notice === last.notice;
    if (!repeats) {
      merged.push(item);
      continue;
    }
    const known = new Set(last.citations.map((citation) => citation.chunk_id));
    const added = item.citations.filter((citation) => !known.has(citation.chunk_id));
    merged[merged.length - 1] = { ...last, citations: [...last.citations, ...added] };
  }
  return merged;
}

/** Sesle okunacaklar: doğrulanmış cümleler; alıntının yerine yalnız ekranda olduğu söylenir. */
function spokenItems(result: AnsweredResult, sourceLine: string): SpokenItem[] {
  return result.items.flatMap((item) => {
    if (item.verified) {
      return [{ text: item.text, has_code: item.code !== null }];
    }
    return item.source_quote ? [{ text: sourceLine, has_code: false }] : [];
  });
}

/** Cümle metni yalnız kod bloğunu ya da büyük değeri aynen tekrarlamıyorsa yazılır. */
function shouldShowText(item: AnsweredItem, value: string | null): boolean {
  return (
    item.verified &&
    item.text.trim() !== item.code?.trim() &&
    item.text.trim().replace(/\.$/, "") !== value
  );
}

/** Cümlenin görünüm sınıfı: doğrulanmış, uyarıyla gösterilen ya da gizlenen. */
function itemTone(item: AnsweredItem): string {
  if (item.verified) {
    return "is-verified";
  }
  return item.warned ? "is-unverified is-warned" : "is-unverified";
}

export type SpeechStatus = "idle" | "loading" | "playing";

function SpeakButton({ status, onClick }: { status: SpeechStatus; onClick: () => void }) {
  const label = useStrings().speech[status];
  return (
    <button
      type="button"
      className={`speak-button is-${status}`}
      aria-label={label}
      title={label}
      aria-pressed={status === "playing"}
      disabled={status === "loading"}
      onClick={onClick}
    >
      <svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true">
        <path
          fill="currentColor"
          d="M3 9v6h4l5 5V4L7 9H3Zm13.5 3A4.5 4.5 0 0 0 14 8v8a4.5 4.5 0 0 0 2.5-4Zm-2.5-9v2a7 7 0 0 1 0 14v2a9 9 0 0 0 0-18Z"
        />
      </svg>
    </button>
  );
}

export function FinalAnswer({
  result,
  onOpenSource,
  speechStatus = "idle",
  onSpeak,
}: {
  result: AnsweredResult;
  onOpenSource: OpenSource;
  speechStatus?: SpeechStatus;
  onSpeak?: (items: SpokenItem[]) => void;
}) {
  const text = useStrings();
  const badge = badgeFor(result, text);
  const value = headlineValue(result);
  const spoken = spokenItems(result, text.sourceLineSpoken);
  return (
    <>
      <div className="answer-head">
        <span className={`badge is-${badge.tone}`}>{badge.label}</span>
        {onSpeak && spoken.length > 0 && (
          <SpeakButton status={speechStatus} onClick={() => onSpeak(spoken)} />
        )}
      </div>
      {result.has_conflict && <p className="notice">{text.conflict}</p>}
      {value !== null && (
        // Uzunluk stile gider: yazı, değerin tamamı karta sığacak kadar küçülür (turn.css).
        <p className="answer-value" style={{ "--chars": value.length } as CSSProperties}>
          {value}
        </p>
      )}
      <ol className="answer-items">
        {mergeHidden(result.items).map((item, index) => (
          <li key={index} className={`answer-item ${itemTone(item)}`}>
            {!item.verified && (
              <HiddenText
                quote={item.source_quote}
                notice={item.notice}
                text={item.warned ? item.text : undefined}
              />
            )}
            {shouldShowText(item, value) && item.text}
            {item.code !== null && (
              <pre className="code-block">
                <code>{item.code}</code>
              </pre>
            )}
            <CitationList citations={item.citations} onOpenSource={onOpenSource} />
          </li>
        ))}
      </ol>
    </>
  );
}

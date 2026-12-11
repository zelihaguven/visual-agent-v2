import type { Citation } from "../api";
import { STRINGS, useStrings, type Strings } from "../i18n";

const SECTION_SEPARATOR = " · ";

/** Kaynağın belgedeki yeri; bölüm yolu belgenin adıyla başlıyorsa ad tekrarlanmaz. */
export function citationLocation(citation: Citation, text: Strings = STRINGS.tr): string {
  const { title, location } = citation;
  if (location.sheet !== null) {
    return `${location.sheet} · ${text.row} ${location.row ?? "?"}`;
  }
  const parts = location.section ? location.section.split(SECTION_SEPARATOR) : [];
  const path = (parts[0] === title ? parts.slice(1) : parts).join(SECTION_SEPARATOR);
  if (location.page !== null) {
    return path ? `${text.page} ${location.page} · ${path}` : `${text.page} ${location.page}`;
  }
  return path;
}

/** Cevabın altındaki kısa etiket: okunur ad (sunucudan) ve sayfa ya da satır. Ayrıntı panelde. */
export function citationLabel(citation: Citation, text: Strings = STRINGS.tr): string {
  const { title, location } = citation;
  if (location.sheet !== null) {
    return `${title} · ${text.row} ${location.row ?? "?"}`;
  }
  if (location.page !== null) {
    return `${title} · ${text.pageShort}${location.page}`;
  }
  return title;
}

/** Tam ad ve yer: ipucu metni ve kaynak paneli için. */
export function citationDetail(citation: Citation, text: Strings = STRINGS.tr): string {
  const where = citationLocation(citation, text);
  return where ? `${citation.title} · ${where}` : citation.title;
}

export type OpenSource = (citation: Citation) => void;

/** Kaynak düğmeleri; kaynak yoksa boş liste okunmasın diye hiç çizilmez. */
export function CitationList({
  citations,
  onOpenSource,
}: {
  citations: Citation[];
  onOpenSource: OpenSource;
}) {
  const text = useStrings();
  if (citations.length === 0) {
    return null;
  }
  return (
    <ul className="citations" aria-label={text.citations}>
      {citations.map((citation) => (
        <li key={citation.chunk_id}>
          <button
            type="button"
            className="citation"
            title={citationDetail(citation, text)}
            onClick={() => onOpenSource(citation)}
          >
            <span className="citation-label">{citationLabel(citation, text)}</span>
          </button>
        </li>
      ))}
    </ul>
  );
}

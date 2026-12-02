// Belge grupları: sunucunun verdiği konu, konu yoksa dosya uzantısı. Belgeye özel kural yok.
// Okunur ad sunucuda üretilir (apps/api/display_names.py); burada ad dönüştürülmez.

export const GROUP_ORDER = [
  "PDF",
  "Word",
  "Excel",
  "Markdown",
  "SQL",
  "Görsel",
  "Diğer",
] as const;

export type DocumentGroup = (typeof GROUP_ORDER)[number];

const GROUP_BY_EXTENSION: Record<string, DocumentGroup> = {
  pdf: "PDF",
  doc: "Word",
  docx: "Word",
  odt: "Word",
  rtf: "Word",
  xls: "Excel",
  xlsx: "Excel",
  md: "Markdown",
  sql: "SQL",
  jpg: "Görsel",
  jpeg: "Görsel",
  png: "Görsel",
  tif: "Görsel",
  tiff: "Görsel",
};

const EXTENSION_RE = /\.([a-z0-9]{1,5})$/i;

export function groupOf(filename: string): DocumentGroup {
  const extension = EXTENSION_RE.exec(filename)?.[1]?.toLowerCase();
  return (extension && GROUP_BY_EXTENSION[extension]) || "Diğer";
}

const GROUP_COLLATOR = new Intl.Collator("tr");

/** Belgelerin taşıdığı grup adları, alfabetik (yükleme formundaki seçenekler). */
export function documentGroupNames(documents: { group?: string | null }[]): string[] {
  return [
    ...new Set(documents.flatMap((document) => (document.group ? [document.group] : []))),
  ].sort(GROUP_COLLATOR.compare);
}

/**
 * Grubu olan belgeler grubuna göre (yüklerken seçilen ya da sunucunun verdiği konu,
 * alfabetik), henüz grubu olmayanlar dosya türüne göre (sabit sırada) gruplanır. Boş grup yok.
 */
export function groupDocuments<
  T extends { filename: string; group?: string | null },
>(documents: T[]): { group: string; documents: T[] }[] {
  const named = documentGroupNames(documents).map((group) => ({
    group,
    documents: documents.filter((document) => document.group === group),
  }));
  const ungrouped = documents.filter((document) => !document.group);
  const byType = GROUP_ORDER.map((group) => ({
    group: group as string,
    documents: ungrouped.filter(
      (document) => groupOf(document.filename) === group,
    ),
  })).filter((entry) => entry.documents.length > 0);
  return [...named, ...byType];
}

import { useStrings, type Strings } from "../i18n";
import type { DocumentSummary } from "./DocumentsPanel";

type Props = {
  canTalk: boolean;
  summary: DocumentSummary | null;
  onTalk: () => void;
  onAddDocument: () => void;
  onOpenDocuments: () => void;
};

function Icon({ path }: { path: string }) {
  return (
    <svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true">
      <path fill="currentColor" d={path} />
    </svg>
  );
}

const ICONS = {
  talk: "M12 15a3 3 0 0 0 3-3V6a3 3 0 0 0-6 0v6a3 3 0 0 0 3 3Zm5-3a5 5 0 0 1-10 0H5a7 7 0 0 0 6 6.9V22h2v-3.1a7 7 0 0 0 6-6.9h-2Z",
  arrow: "M7 7v2h6.59L6 16.59 7.41 18 15 10.41V17h2V7H7Z",
  add: "M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8l-6-6Zm-1 13v3h-2v-3H8v-2h3v-3h2v3h3v2h-3Zm0-7V3.5L18.5 9H13Z",
};

function ActionCard({
  tone,
  icon,
  title,
  text,
  onClick,
}: {
  tone: "talk" | "add";
  icon: string;
  title: string;
  text: string;
  onClick: () => void;
}) {
  return (
    <button type="button" className={`action-card is-${tone}`} onClick={onClick}>
      <span className="action-icon">
        <Icon path={icon} />
      </span>
      <span className="action-arrow" aria-hidden="true">
        <Icon path={ICONS.arrow} />
      </span>
      <span className="action-title">{title}</span>
      <span className="action-text">{text}</span>
    </button>
  );
}

function statusText(summary: DocumentSummary, text: Strings): string {
  return [
    text.landing.ready(summary.ready),
    summary.pending > 0 ? text.landing.pending(summary.pending) : "",
    summary.failed > 0 ? text.landing.failed(summary.failed) : "",
  ]
    .filter(Boolean)
    .join(", ");
}

function StatusParts({ summary }: { summary: DocumentSummary }) {
  const { landing } = useStrings();
  return (
    <>
      <span className="status-ready">{landing.ready(summary.ready)}</span>
      {summary.pending > 0 && (
        <span className="status-pending">{landing.pending(summary.pending)}</span>
      )}
      {summary.failed > 0 && <span className="status-failed">{landing.failed(summary.failed)}</span>}
    </>
  );
}

/** Belge durumu yalnız dikkat gerektiğinde: hepsi hazırsa sayı üst çubuktaki düğmede yeter. */
function DocumentStatus({
  summary,
  onOpenDocuments,
}: {
  summary: DocumentSummary;
  onOpenDocuments: () => void;
}) {
  const text = useStrings();
  if (summary.failed > 0) {
    return (
      <button
        type="button"
        className="status-card"
        aria-label={`${statusText(summary, text)}. ${text.landing.openDocuments}`}
        onClick={onOpenDocuments}
      >
        <StatusParts summary={summary} />
      </button>
    );
  }
  if (summary.pending > 0) {
    return (
      <p className="status-card" role="status" aria-label={statusText(summary, text)}>
        <StatusParts summary={summary} />
      </p>
    );
  }
  if (summary.total === 0) {
    return (
      <p className="status-card" role="status">
        {text.landing.empty}
      </p>
    );
  }
  return null;
}

/** Açılış ekranının işlemleri: asıl yol üstteki soru kutusu, burada sesli sorma ve belge ekleme. */
export function LandingActions({ canTalk, summary, onTalk, onAddDocument, onOpenDocuments }: Props) {
  const { landing } = useStrings();
  return (
    <>
      <div className="actions">
        {canTalk && (
          <ActionCard
            tone="talk"
            icon={ICONS.talk}
            title={landing.talkTitle}
            text={landing.talkText}
            onClick={onTalk}
          />
        )}
        <ActionCard
          tone="add"
          icon={ICONS.add}
          title={landing.addTitle}
          text={landing.addText}
          onClick={onAddDocument}
        />
      </div>
      {summary !== null && <DocumentStatus summary={summary} onOpenDocuments={onOpenDocuments} />}
    </>
  );
}

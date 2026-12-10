import { useEffect, useRef, useState } from "react";

import { transcribeAudio, type Citation, type PhraseAudio } from "../api";
import {
  listenForBargeIn,
  listenForUtterance,
  openMicrophone,
  TURN_FAILED,
  type FinishRequest,
  type Microphone,
} from "../listening";
import type { AudioQueue } from "../speech";
import type { Turn } from "../turn";
import { Icon as LineIcon } from "./Icon";
import { TurnView } from "./TurnView";

const LEVEL_GAIN = 7;
export const WAITING_DELAY_MS = 2000;
/** Halkaya çift dokunuş iki komut sayılmasın: "Bitti, Gönder"in ardından gelen ikinci dokunuş
 * soruyu iptal etmesin, "Sözünü Kes"in ardından gelen ikinci dokunuş sesli modu kapatmasın. */
const DOUBLE_TAP_MS = 600;
/** Dinleme başladıktan sonra bu süre dolmadan gelen boş dokunuş kapatmaz: geç kalan
 * "Sözünü Kes" dokunuşu sesli modu bitirmesin. */
export const CLOSE_GRACE_MS = 1500;

type Phase = "starting" | "listening" | "thinking" | "speaking";
/** Halkanın görünümü: akışın evresi, ya da dinlerken son kaydın yazıya çevrilememesi. */
type Ring = Phase | "not-heard";

const STATUS: Record<Ring, string> = {
  starting: "Mikrofon açılıyor",
  listening: "Dinliyorum",
  thinking: "Bakıyorum",
  speaking: "Konuşuyorum",
  "not-heard": "Anlayamadım",
};

const HINTS: Record<Ring, string> = {
  starting: "Bir saniye.",
  listening:
    "Sorunuzu bekliyorum. Bitince halkaya basın. Kapatmak için \"kapat\" deyin ya da bir şey söylemeden halkaya basın.",
  thinking: "Kaynaklarda arıyorum. Vazgeçmek için halkaya basın.",
  speaking: "Araya girip konuşursanız ya da halkaya basarsanız susarım.",
  "not-heard": "Bir daha söyler misiniz? Kodları harf harf söylemek işe yarar.",
};

/** Sesli modu bitiren sözcükler. Söylenenin tamamı bunlarla nezaket sözcüklerinden oluşmalı:
 * "Kapak nasıl kapatılır?" bir sorudur, "Tamam, teşekkürler, kapatabilirsin" kapatır. */
const GOODBYE_WORDS = new Set([
  "kapat",
  "kapatabilirsin",
  "kapatabilirsiniz",
  "kapatır",
  "kapatın",
  "kapatalım",
  "görüşürüz",
  "hoşçakal",
  "hoşça",
  "bye",
]);
const COURTESY_WORDS = new Set(
  (
    "tamam teşekkürler teşekkür ederim ediyorum sağol sağ ol sağolun olun eyvallah peki evet " +
    "okey oldu şimdilik artık lütfen e ee eee kal sesli modu mod modunu sen bunu şimdi o zaman " +
    "çok iyi güzel harika bitti mısın misin musun"
  ).split(" "),
);

function isGoodbye(text: string): boolean {
  const words = text
    .normalize("NFC")
    .toLocaleLowerCase("tr")
    // Rakam sözcük kalır: "kapat 5" kapatma değildir.
    .replace(/[^\p{L}\p{N}\s]/gu, " ")
    .split(/\s+/)
    .filter(Boolean);
  return (
    words.some((word) => GOODBYE_WORDS.has(word)) &&
    words.every((word) => GOODBYE_WORDS.has(word) || COURTESY_WORDS.has(word))
  );
}

/** Yeni konuşma başladı sayılan ses düzeyi: "Anlayamadım" görünümü kalkar. */
const SPEECH_LEVEL = 0.3;
const RING_BARS = [0.35, 0.6, 0.85, 0.5, 1, 0.55, 0.8, 0.6, 0.4];
const CODE_RE = /([A-ZÇĞİÖŞÜ]{1,6}[-_]\d[\w-]*|[A-ZÇĞİÖŞÜ]+(?:_[A-ZÇĞİÖŞÜ0-9]+)+|\d{5,})/u;

/** Sorudaki kodlar (GML-6473, MUSTERI_KODU, 6029322) tek aralıklı yazılır; yalnız görünüm. */
function withCodes(text: string) {
  return text
    .split(CODE_RE)
    .map((part, index) => (index % 2 === 1 ? <code key={index}>{part}</code> : part));
}
const VOICE_FAILED = "Ses servisine ulaşılamadı. \"Yazarak Sor\"a basıp yazarak sorabilirsiniz.";
const NO_MICROPHONE = "Mikrofona erişilemedi. Tarayıcı iznini kontrol edin.";

/** Ekrandaki netleştirme ya da "Tüm Belgelerde Ara" seçimi: soru o belgelerde yeniden sorulur. */
export type Choice = { question: string; docIds: string[] | null; allDocuments?: boolean };

type Props = {
  audio: AudioQueue;
  lastTurn: Turn | null;
  takeGreeting: () => PhraseAudio | null;
  playWaiting: () => void;
  onAsk: (
    question: string,
    choice: Choice | null,
    signal: AbortSignal,
    onAudio: () => void,
    onSearching: () => void,
  ) => Promise<void>;
  onOpenSource: (citation: Citation) => void;
  onClose: () => void;
  /** Kullanıcı sesle "kapat" dedi: sesli mod kapanır, ana sayfa açılır. */
  onGoodbye: () => void;
  /** Sesli moddan çıkıp yazı kutusuna geçer. */
  onWrite: () => void;
};

export function ConversationMode(props: Props) {
  const { audio, lastTurn, onOpenSource, onClose, onWrite } = props;
  const [phase, setPhase] = useState<Phase>("starting");
  const [isNotHeard, setIsNotHeard] = useState(false);
  const notHeard = useRef(false);
  const typedTurnId = useRef(lastTurn?.id ?? null);
  const [error, setError] = useState<string | null>(null);
  const [canChoose, setCanChoose] = useState(false);
  const bars = useRef<HTMLButtonElement>(null);
  const turnControl = useRef<AbortController | null>(null);
  const listenControl = useRef<AbortController | null>(null);
  const pendingChoice = useRef<Choice | null>(null);
  const finishRequest = useRef<FinishRequest>({ requested: false });
  const ringTappedAt = useRef(0);
  const latest = useRef(props);

  useEffect(() => {
    latest.current = props;
  });

  useEffect(() => {
    const session = new AbortController();
    let microphone: Microphone | null = null;

    const markNotHeard = (value: boolean) => {
      notHeard.current = value;
      setIsNotHeard(value);
    };
    const showLevel = (level: number) => {
      const scaled = Math.min(1, level * LEVEL_GAIN);
      bars.current?.style.setProperty("--level", String(scaled));
      if (notHeard.current && scaled > SPEECH_LEVEL) {
        markNotHeard(false);
      }
    };

    /** Döngü durur, sonra sesli mod kapanır; mikrofonu bileşenin temizliği kapatır. */
    const endSession = (close: () => void) => {
      session.abort();
      close();
    };

    /** Cevabı verir; kullanıcı araya girdiyse onun kaydını döndürür. */
    async function handleTurn(
      mic: Microphone,
      question: () => Promise<string>,
      choice: Choice | null,
    ): Promise<Blob | null> {
      setPhase("thinking");
      markNotHeard(false);
      const control = new AbortController();
      const monitorEnd = new AbortController();
      let hasBargedIn = false;
      turnControl.current = control;
      const monitor = listenForBargeIn(
        mic,
        session.signal,
        monitorEnd.signal,
        () => {
          hasBargedIn = true;
          control.abort();
          audio.stop();
          setPhase("listening");
        },
        finishRequest.current,
      );
      let text: string;
      try {
        text = await question();
      } catch (error) {
        // Boş metin "duyulmadı"dır; servis hatası ayrı gösterilir ve döngü durur.
        turnControl.current = null;
        monitorEnd.abort(TURN_FAILED);
        throw error;
      }
      if (!text && !control.signal.aborted && !session.signal.aborted) {
        markNotHeard(true);
      }
      if (choice === null && isGoodbye(text) && !control.signal.aborted && !session.signal.aborted) {
        turnControl.current = null;
        monitorEnd.abort();
        endSession(latest.current.onGoodbye);
        return null;
      }
      if (text && !control.signal.aborted && !session.signal.aborted) {
        let waitingTimer: number | undefined;
        await latest.current.onAsk(
          text,
          choice,
          control.signal,
          () => {
            window.clearTimeout(waitingTimer);
            setPhase("speaking");
          },
          () => {
            waitingTimer = window.setTimeout(() => {
              if (!control.signal.aborted) {
                latest.current.playWaiting();
              }
            }, WAITING_DELAY_MS);
          },
        );
        window.clearTimeout(waitingTimer);
      }
      await audio.whenIdle();
      turnControl.current = null;
      if (!hasBargedIn) {
        monitorEnd.abort();
      }
      return monitor;
    }

    async function converse() {
      let mic: Microphone;
      try {
        mic = await openMicrophone();
      } catch {
        setError(NO_MICROPHONE);
        return;
      }
      if (session.signal.aborted) {
        mic.close();
        return;
      }
      microphone = mic;
      let recording: Blob | null = null;
      const greeting = latest.current.takeGreeting();
      if (greeting !== null) {
        // Selam da kesilebilir: kullanıcı selamı beklemeden sorusunu söyleyebilir.
        setPhase("speaking");
        const greetingEnd = new AbortController();
        let hasBargedIn = false;
        const monitor = listenForBargeIn(
          mic,
          session.signal,
          greetingEnd.signal,
          () => {
            hasBargedIn = true;
            audio.stop();
            setPhase("listening");
          },
          finishRequest.current,
        );
        audio.enqueue(greeting.audio, greeting.mime);
        await audio.whenIdle();
        if (!hasBargedIn) {
          greetingEnd.abort();
        }
        recording = await monitor;
      }
      while (!session.signal.aborted) {
        if (recording === null) {
          setPhase("listening");
          showLevel(0);
          // Ekrandaki seçim dinlemeyi keser ve döngünün içinde bir tur gibi cevaplanır:
          // araya girme ve bekleme sesi aynı kalır, mikrofon cevabı soru sanmaz.
          const listen = new AbortController();
          const stopListening = () => listen.abort();
          session.signal.addEventListener("abort", stopListening);
          listenControl.current = listen;
          setCanChoose(true);
          const listeningSince = Date.now();
          recording = await listenForUtterance(mic, showLevel, listen.signal, finishRequest.current);
          setCanChoose(false);
          session.signal.removeEventListener("abort", stopListening);
          listenControl.current = null;
          // Dinleme bir kayıtla bittiği anda seçim de yapıldıysa seçim kazanır; kayıt atılır.
          const choice = pendingChoice.current;
          pendingChoice.current = null;
          if (choice !== null && !session.signal.aborted) {
            recording = await handleTurn(mic, async () => choice.question, choice);
            continue;
          }
          // Hiçbir şey söylenmeden halkaya basıldı: "Sesli Modu Kapat" gibi.
          if (recording === null && !listen.signal.aborted && !session.signal.aborted) {
            if (Date.now() - listeningSince < CLOSE_GRACE_MS) {
              continue;
            }
            endSession(latest.current.onClose);
            return;
          }
        }
        if (recording !== null) {
          const heard = recording;
          recording = await handleTurn(mic, () => transcribeAudio(heard), null);
        }
      }
    }

    converse().catch(() => {
      if (!session.signal.aborted) {
        setError(VOICE_FAILED);
      }
      // Dinlemiyorken mikrofon açık görünmesin.
      microphone?.close();
      microphone = null;
    });
    return () => {
      session.abort();
      turnControl.current?.abort();
      microphone?.close();
    };
  }, [audio]);

  function choose(question: string, docIds: string[] | null, allDocuments = false) {
    if (listenControl.current !== null) {
      pendingChoice.current = { question, docIds, allDocuments };
      listenControl.current.abort();
    }
  }

  function interrupt() {
    turnControl.current?.abort();
    audio.stop();
  }

  /** Dinlerken halkaya basmak "bitti" demektir: o ana kadar söylenen, sessizlik beklenmeden alınır;
   * bir şey söylenmediyse sesli mod kapanır. */
  function finish() {
    finishRequest.current.requested = true;
  }

  function tapRing() {
    const now = Date.now();
    if (now - ringTappedAt.current < DOUBLE_TAP_MS) {
      return;
    }
    ringTappedAt.current = now;
    if (canInterrupt) {
      interrupt();
    } else {
      finish();
    }
  }

  const canInterrupt = error === null && (phase === "thinking" || phase === "speaking");
  const canFinish = error === null && phase === "listening";
  const ring: Ring = isNotHeard && phase === "listening" ? "not-heard" : phase;
  // Sesli mod açılmadan önce yazılmış soru "duyulmuş" gösterilmez.
  const heard = lastTurn !== null && lastTurn.id !== typedTurnId.current ? lastTurn : null;
  const icon = ring === "speaking" ? "speaker" : "mic";
  const ringLabel = canInterrupt
    ? "Sözünü Kes"
    : canFinish
      ? "Bitti, Gönder"
      : error !== null
        ? "Sesli mod durdu"
        : STATUS[ring];
  // Gezinme düğmeleri gövdeden sonra gelir: klavyede ilk durak halka. Görsel yerleri CSS ızgarasında.
  return (
    <section className="talk" aria-label="Konuşma modu">
      <h2 className="talk-title">Sesli Mod</h2>
      <div className="talk-body">
        <div className="talk-stage">
          <button
            ref={bars}
            type="button"
            className={`talk-ring is-${ring}`}
            aria-label={ringLabel}
            aria-describedby={error === null ? "talk-hint" : undefined}
            disabled={!canInterrupt && !canFinish}
            onClick={tapRing}
          >
            <Icon name={icon} />
            <span className="talk-wave" aria-hidden="true">
              {RING_BARS.map((weight, index) => (
                <span
                  key={index}
                  style={{ "--weight": weight, "--i": index } as React.CSSProperties}
                />
              ))}
            </span>
            <span className="talk-dots" aria-hidden="true">
              <span />
              <span />
              <span />
            </span>
          </button>
          {error !== null ? (
            <p className="notice is-bad" role="alert">
              {error}
            </p>
          ) : (
            <>
              <p className="talk-status" role="status">
                {STATUS[ring]}
              </p>
              <p className="talk-hint" id="talk-hint">
                {HINTS[ring]}
              </p>
            </>
          )}
        </div>
        <div className="talk-side">
          <section className="talk-heard" aria-labelledby="talk-heard-title">
            <h3 id="talk-heard-title">Duyduğum</h3>
            {ring === "not-heard" ? (
              <p className="talk-heard-empty">Ses geldi ama sözcükler çıkarılamadı.</p>
            ) : heard !== null ? (
              <p className="talk-heard-text">{withCodes(heard.question)}</p>
            ) : (
              <p className="talk-heard-empty">Henüz bir şey duymadım.</p>
            )}
            {canInterrupt && (
              <button type="button" className="ghost talk-pill" onClick={interrupt}>
                <LineIcon name="refresh" />
                Tekrar Söyleyeceğim
              </button>
            )}
          </section>
          {lastTurn !== null && (
            <div className="talk-turn">
              <TurnView
                turn={lastTurn}
                onOpenSource={onOpenSource}
                onAskAgain={choose}
                isBusy={!canChoose}
              />
            </div>
          )}
        </div>
      </div>
      <header className="talk-top">
        <button type="button" className="ghost talk-pill" onClick={onClose}>
          <Icon name="close" />
          <span className="talk-pill-label">Sesli Modu Kapat</span>
        </button>
        <button type="button" className="ghost talk-pill" onClick={onWrite}>
          <Icon name="keyboard" />
          <span className="talk-pill-label">Yazarak Sor</span>
        </button>
      </header>
    </section>
  );
}

const ICONS = {
  close: ["M6 6l12 12", "M18 6 6 18"],
  keyboard: [
    "M4 6h16a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2Z",
    "M6 10h.01M10 10h.01M14 10h.01M18 10h.01M7 14h10",
  ],
  mic: ["M12 3a3 3 0 0 1 3 3v5a3 3 0 0 1-6 0V6a3 3 0 0 1 3-3Z", "M5 11a7 7 0 0 0 14 0", "M12 18v3"],
  speaker: ["M11 5 6 9H3v6h3l5 4Z", "M15.5 8.5a5 5 0 0 1 0 7", "M18.5 5.5a9 9 0 0 1 0 13"],
};

/** Çizgi simgeler; renk metinden gelir. "Anlayamadım"da mikrofon üstü çizili değil: dinleme sürer. */
function Icon({ name }: { name: keyof typeof ICONS }) {
  return (
    <svg
      className="talk-icon"
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="2"
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden="true"
    >
      {ICONS[name].map((d) => (
        <path key={d} d={d} />
      ))}
    </svg>
  );
}

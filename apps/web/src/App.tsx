import { useCallback, useEffect, useRef, useState, type FormEvent } from "react";

import {
  askQuestion,
  fetchVoicePhrases,
  requestSpeech,
  type AskResult,
  type Citation,
  type ConversationContext,
  type PhraseAudio,
  type SpokenItem,
  type VoicePhrases,
} from "./api";
// Sıra basamaklamayı (cascade) korur: sonraki dosya öncekini ezer; değiştirmeden önce bakın.
import "./styles/tokens.css";
import "./styles/base.css";
import "./styles/layout.css";
import "./styles/landing.css";
import "./styles/composer.css";
import "./styles/turn.css";
import "./styles/drawer.css";
import "./styles/documents.css";
import "./styles/source.css";
import "./styles/confirm.css";
import "./styles/talk.css";
import "./styles/motion.css";
import { ContextBar } from "./components/ContextBar";
import { ConversationMode } from "./components/ConversationMode";
import { DocumentsPanel, type DocumentSummary } from "./components/DocumentsPanel";
import { Drawer } from "./components/Drawer";
import { MicButton } from "./components/MicButton";
import { SourcePanel } from "./components/SourcePanel";
import { TopBar } from "./components/TopBar";
import { TurnView, type SpeechStatus } from "./components/TurnView";
import { LandingActions } from "./components/LandingActions";
import { MAX_QUESTION_CHARS } from "./limits";
import { canListen } from "./listening";
import { AudioQueue } from "./speech";
import { applyEvent, newTurn, type Turn } from "./turn";
import { LanguageProvider, STRINGS, storeLanguage, storedLanguage, type Language } from "./i18n";

type AskOptions = {
  context: ConversationContext | null;
  speak?: boolean;
  dictated?: boolean;
  signal?: AbortSignal;
  onAudio?: () => void;
  onSearching?: () => void;
  allDocuments?: boolean;
};

/** Cevabın tamamı gizlendiyse (değer doğrulanamadı) ilk kaynağı: panelde kendiliğinden açılır. */
function sourceOfHiddenAnswer(result: AskResult): Citation | null {
  if (result.kind !== "answered" || result.items.length === 0) {
    return null;
  }
  const isHidden = result.items.every((item) => !item.verified && !item.source_quote);
  return isHidden ? (result.items.flatMap((item) => item.citations)[0] ?? null) : null;
}

export function App() {
  const [language, setLanguage] = useState<Language>(storedLanguage);
  const text = STRINGS[language];
  const [turns, setTurns] = useState<Turn[]>([]);
  const [draft, setDraft] = useState("");
  const [isAsking, setIsAsking] = useState(false);
  const [source, setSource] = useState<Citation | null>(null);
  const [context, setContext] = useState<ConversationContext | null>(null);
  const [isTalking, setIsTalking] = useState(false);
  const [speech, setSpeech] = useState<{ turnId: string; status: SpeechStatus } | null>(null);
  const [voiceError, setVoiceError] = useState<string | null>(null);
  const [hasVoiceService, setHasVoiceService] = useState(true);
  // Belgeler her ekranda kapalı başlar: açılış soru kutusuna ayrılır, liste istenince açılır.
  const [isLibraryOpen, setIsLibraryOpen] = useState(false);
  const [summary, setSummary] = useState<DocumentSummary | null>(null);
  const closeLibrary = useCallback(() => setIsLibraryOpen(false), []);
  // Yoklama her turda yeni nesne getirir; sayılar değişmedikçe yeniden çizilmez.
  const updateSummary = useCallback(
    (next: DocumentSummary) =>
      setSummary((current) =>
        current !== null && JSON.stringify(current) === JSON.stringify(next) ? current : next,
      ),
    [],
  );
  const uploadInput = useRef<HTMLInputElement>(null);
  const nextId = useRef(0);
  const audio = useRef<AudioQueue | null>(null);
  const draftInput = useRef<HTMLInputElement>(null);
  const draftFromVoice = useRef(false);
  const phrases = useRef<VoicePhrases | null>(null);
  const hasGreeted = useRef(false);
  const waitingTurn = useRef(0);
  const latestContext = useRef<ConversationContext | null>(null);
  const activeAsk = useRef<AbortController | null>(null);
  const stoppedByUser = useRef<AbortController | null>(null);
  const speechToken = useRef(0);
  const turnList = useRef<HTMLDivElement>(null);
  const shownTurns = useRef(0);

  useEffect(() => {
    document.documentElement.lang = language;
  }, [language]);

  useEffect(() => {
    // Selam ve bekleme cümleleri arayüzün dilinde; dil değişince yenileri istenir.
    const controller = new AbortController();
    phrases.current = null;
    fetchVoicePhrases(controller.signal, language)
      .then((ready) => {
        if (ready === null) {
          setHasVoiceService(false);
        } else {
          phrases.current = ready;
        }
      })
      .catch(() => undefined);
    return () => controller.abort();
  }, [language]);

  useEffect(() => {
    // Yeni soru görünür alanın en üstüne gelir; önceki sorular yukarıda kalır.
    if (turns.length > shownTurns.current) {
      const newest = turnList.current?.lastElementChild;
      newest?.scrollIntoView?.({ block: "start", behavior: "smooth" });
    }
    shownTurns.current = turns.length;
  }, [turns.length]);

  function audioQueue(): AudioQueue {
    audio.current ??= new AudioQueue();
    return audio.current;
  }

  function playWaitingPhrase() {
    const waiting = phrases.current?.waiting ?? [];
    if (waiting.length > 0) {
      const phrase = waiting[waitingTurn.current % waiting.length];
      waitingTurn.current += 1;
      audioQueue().enqueue(phrase.audio, phrase.mime);
    }
  }

  function updateContext(next: ConversationContext | null) {
    latestContext.current = next;
    setContext(next);
  }

  async function ask(
    question: string,
    docIds: string[] | null,
    {
      context: turnContext,
      speak = false,
      dictated = false,
      signal,
      onAudio,
      onSearching,
      allDocuments = false,
    }: AskOptions,
  ) {
    nextId.current += 1;
    const id = String(nextId.current);
    const updateTurn = (change: (turn: Turn) => Turn) =>
      setTurns((current) => current.map((turn) => (turn.id === id ? change(turn) : turn)));
    // Aynı anda tek soru: yenisi öncekini iptal eder, sunucu da onu cevaplamayı bırakır.
    activeAsk.current?.abort();
    const control = new AbortController();
    activeAsk.current = control;
    const stop = () => control.abort();
    if (signal?.aborted) {
      control.abort();
    }
    signal?.addEventListener("abort", stop);
    setTurns((current) => [...current, newTurn(id, question)]);
    setIsAsking(true);
    try {
      await askQuestion(
        question,
        docIds,
        turnContext,
        speak,
        (event) => {
          updateTurn((turn) => applyEvent(turn, event, text.audioUnavailable));
          if (event.type === "searching") {
            onSearching?.();
          }
          if (event.type === "item_audio") {
            audioQueue().enqueue(event.audio, event.mime);
            onAudio?.();
          }
          if (event.type === "done" && activeAsk.current === control) {
            updateContext(event.context);
            const hiddenSource = sourceOfHiddenAnswer(event.result);
            if (hiddenSource !== null) {
              setSource(hiddenSource);
            }
          }
        },
        control.signal,
        dictated,
        allDocuments,
      );
    } catch {
      updateTurn((turn) => {
        if (stoppedByUser.current === control) {
          // Cevap tamamlandıktan sonra basılan Durdur bir şeyi yarıda kesmedi.
          return turn.result !== null
            ? { ...turn, stage: null }
            : { ...turn, stage: null, notice: text.askStopped };
        }
        return control.signal.aborted
          ? { ...turn, stage: null }
          : applyEvent(turn, { type: "error", message: text.askFailed });
      });
    } finally {
      signal?.removeEventListener("abort", stop);
      if (activeAsk.current === control) {
        activeAsk.current = null;
        setIsAsking(false);
      }
    }
  }

  function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const question = draft.trim();
    if (question && !isAsking) {
      setDraft("");
      setVoiceError(null);
      const dictated = draftFromVoice.current;
      draftFromVoice.current = false;
      void ask(question, null, { context, dictated });
    }
  }

  function stopAsking() {
    stoppedByUser.current = activeAsk.current;
    activeAsk.current?.abort();
  }

  function takeGreeting(): PhraseAudio | null {
    const greeting = phrases.current?.greeting ?? null;
    if (greeting === null || hasGreeted.current) {
      return null;
    }
    hasGreeted.current = true;
    return greeting;
  }

  function stopAnswerSpeech() {
    speechToken.current += 1;
    audioQueue().stop();
    setSpeech(null);
  }

  function openConversation() {
    stopAnswerSpeech();
    audioQueue().unlock();
    setIsTalking(true);
  }

  function closeConversation() {
    audioQueue().stop();
    setIsTalking(false);
  }

  async function speakAnswer(turnId: string, items: SpokenItem[], question: string) {
    const isSameTurn = speech?.turnId === turnId;
    stopAnswerSpeech();
    if (isSameTurn) {
      return;
    }
    const token = speechToken.current;
    audioQueue().unlock();
    setSpeech({ turnId, status: "loading" });
    try {
      const audios = await requestSpeech(items, question);
      if (token !== speechToken.current) {
        return;
      }
      audios.forEach((item) => audioQueue().enqueue(item.audio, item.mime));
      setSpeech({ turnId, status: "playing" });
      await audioQueue().whenIdle();
    } catch {
      setVoiceError(text.speakFailed);
    }
    if (token === speechToken.current) {
      setSpeech(null);
    }
  }

  function handleTranscript(text: string) {
    setVoiceError(null);
    draftFromVoice.current = true;
    setDraft(text);
    draftInput.current?.focus();
  }

  /** Sohbeti bırakıp açılış ekranına döner: süren soru iptal edilir, ses ve bağlam temizlenir. */
  function goHome() {
    // Süren soru bırakılır; iptal edilen istek geç dönse de yeni ekranı etkilemez.
    activeAsk.current?.abort();
    activeAsk.current = null;
    setIsAsking(false);
    stopAnswerSpeech();
    closeConversation();
    setTurns([]);
    updateContext(null);
    setSource(null);
    setVoiceError(null);
    setDraft("");
    draftFromVoice.current = false;
  }

  function switchLanguage() {
    const next = language === "tr" ? "en" : "tr";
    storeLanguage(next);
    setLanguage(next);
  }

  const isLanding = turns.length === 0;
  const canTalk = canListen() && hasVoiceService;
  return (
    <LanguageProvider value={text}>
      <div className={`layout ${isLanding ? "is-landing" : "is-asking"}`}>
        <TopBar
          onSwitchLanguage={switchLanguage}
          isLanding={isLanding}
          documentCount={summary?.total ?? null}
          isLibraryOpen={isLibraryOpen}
          onHome={goHome}
          onOpenLibrary={() => setIsLibraryOpen(true)}
        />
        <main className="conversation">
          {isLanding ? (
            <div className="hero">
              <h1>{text.heroTitle}</h1>
              <p>{text.heroText}</p>
            </div>
          ) : (
            <div className="turns" ref={turnList}>
              {turns.map((turn, index) => (
                <TurnView
                  key={turn.id}
                  isLatest={index === turns.length - 1}
                  turn={turn}
                  onOpenSource={setSource}
                  onAskAgain={(question, docIds, allDocuments) =>
                    void ask(question, docIds, { context: null, allDocuments })
                  }
                  isBusy={isAsking}
                  speechStatus={speech?.turnId === turn.id ? speech.status : "idle"}
                  onSpeak={(items) =>
                    void speakAnswer(turn.id, items, turn.resolvedQuestion ?? turn.question)
                  }
                />
              ))}
            </div>
          )}
          <div className="composer-area">
            {context !== null && (
              <ContextBar context={context} onClear={() => updateContext(null)} />
            )}
            {voiceError !== null && (
              <p className="notice is-bad composer-notice" role="alert">
                {voiceError}
              </p>
            )}
            <form className="composer" onSubmit={handleSubmit}>
              <label htmlFor="question" className="visually-hidden">
                {text.questionLabel}
              </label>
              <input
                id="question"
                ref={draftInput}
                value={draft}
                maxLength={MAX_QUESTION_CHARS}
                autoComplete="off"
                placeholder={text.questionPlaceholder}
                onChange={(event) => {
                  if (event.target.value === "") {
                    draftFromVoice.current = false;
                  }
                  setDraft(event.target.value);
                }}
              />
              <MicButton isDisabled={isAsking} onTranscript={handleTranscript} onError={setVoiceError} />
              {canTalk && (
                <button
                  type="button"
                  className="icon-button"
                  aria-label={text.talkMode}
                  title={text.talkMode}
                  onClick={openConversation}
                >
                  <svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true">
                    <path
                      fill="currentColor"
                      d="M3 10h2v4H3v-4Zm4-4h2v12H7V6Zm4-3h2v18h-2V3Zm4 3h2v12h-2V6Zm4 4h2v4h-2v-4Z"
                    />
                  </svg>
                </button>
              )}
              {isAsking && !isTalking ? (
                <button type="button" className="stop-button" onClick={stopAsking}>
                  {text.stop}
                </button>
              ) : (
                <button type="submit" disabled={isAsking || draft.trim() === ""}>
                  {text.ask}
                </button>
              )}
            </form>
            {isLanding && (
              <LandingActions
                canTalk={canTalk}
                summary={summary}
                onTalk={openConversation}
                onAddDocument={() => {
                  // Aynı tıklama içinde: tarayıcı dosya seçiciyi ancak kullanıcı hareketiyle açar.
                  setIsLibraryOpen(true);
                  uploadInput.current?.click();
                }}
                onOpenDocuments={() => setIsLibraryOpen(true)}
              />
            )}
          </div>
          {isTalking && (
            <ConversationMode
              audio={audioQueue()}
              lastTurn={turns.at(-1) ?? null}
              takeGreeting={takeGreeting}
              playWaiting={playWaitingPhrase}
              onAsk={(question, choice, signal, onAudio, onSearching) =>
                ask(question, choice?.docIds ?? null, {
                  // Seçim yeni bir sorudur; yazılı moddaki gibi bağlam taşımaz.
                  context: choice === null ? latestContext.current : null,
                  speak: true,
                  signal,
                  onAudio,
                  onSearching,
                  allDocuments: choice?.allDocuments,
                })
              }
              onOpenSource={setSource}
              onClose={closeConversation}
              onGoodbye={goHome}
              onWrite={() => {
                closeConversation();
                draftInput.current?.focus();
              }}
            />
          )}
        </main>
        <Drawer isOpen={isLibraryOpen} side="left" label={text.documents} onClose={closeLibrary}>
          <DocumentsPanel onClose={closeLibrary} onSummary={updateSummary} uploadInput={uploadInput} />
        </Drawer>
        <Drawer isOpen={source !== null} side="right" label={text.source} onClose={() => setSource(null)}>
          {source !== null && <SourcePanel citation={source} onClose={() => setSource(null)} />}
        </Drawer>
      </div>
    </LanguageProvider>
  );
}

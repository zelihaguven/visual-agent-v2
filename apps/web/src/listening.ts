/** Konuşma modu: kullanıcının konuşmasının başını ve sonunu sesten anlar. */

const TICK_MS = 50;
const MIN_THRESHOLD = 0.02;
const NOISE_FACTOR = 3;
const NOISE_SMOOTHING = 0.05;
const MIN_SPEECH_MS = 200;
const END_SILENCE_MS = 900;
const MAX_UTTERANCE_MS = 30_000;
const NO_SPEECH_RESTART_MS = 15_000;

export function canListen(): boolean {
  return typeof MediaRecorder !== "undefined" && Boolean(navigator.mediaDevices?.getUserMedia);
}

export type VadState = {
  hasSpeech: boolean;
  speechMs: number;
  silenceMs: number;
  elapsedMs: number;
  noiseFloor: number;
};

export type VadDecision = "continue" | "end" | "restart";

export const INITIAL_VAD: VadState = {
  hasSpeech: false,
  speechMs: 0,
  silenceMs: 0,
  elapsedMs: 0,
  noiseFloor: 0,
};

/** Eşik ortam gürültüsüne göre yükselir; gürültülü atölyede de konuşma ayırt edilir. */
export function speechThreshold(noiseFloor: number): number {
  return Math.max(MIN_THRESHOLD, noiseFloor * NOISE_FACTOR);
}

function stepBeforeSpeech(state: VadState, isLoud: boolean, level: number, deltaMs: number): VadState {
  if (isLoud) {
    const speechMs = state.speechMs + deltaMs;
    return { ...state, speechMs, hasSpeech: speechMs >= MIN_SPEECH_MS };
  }
  return {
    ...state,
    speechMs: 0,
    noiseFloor: state.noiseFloor + (level - state.noiseFloor) * NOISE_SMOOTHING,
  };
}

export function stepVad(
  state: VadState,
  level: number,
  deltaMs: number,
): { state: VadState; decision: VadDecision } {
  const isLoud = level > speechThreshold(state.noiseFloor);
  const elapsedMs = state.elapsedMs + deltaMs;
  if (!state.hasSpeech) {
    const next = { ...stepBeforeSpeech(state, isLoud, level, deltaMs), elapsedMs };
    return {
      state: next,
      decision: !next.hasSpeech && elapsedMs >= NO_SPEECH_RESTART_MS ? "restart" : "continue",
    };
  }
  const silenceMs = isLoud ? 0 : state.silenceMs + deltaMs;
  const isOver = silenceMs >= END_SILENCE_MS || elapsedMs >= MAX_UTTERANCE_MS;
  return { state: { ...state, elapsedMs, silenceMs }, decision: isOver ? "end" : "continue" };
}

export type Microphone = {
  stream: MediaStream;
  level: () => number;
  close: () => void;
};

export async function openMicrophone(): Promise<Microphone> {
  const stream = await navigator.mediaDevices.getUserMedia({
    audio: { echoCancellation: true, noiseSuppression: true, autoGainControl: true },
  });
  const context = new AudioContext();
  await context.resume();
  const analyser = context.createAnalyser();
  analyser.fftSize = 1024;
  context.createMediaStreamSource(stream).connect(analyser);
  const samples = new Float32Array(analyser.fftSize);
  return {
    stream,
    level: () => {
      analyser.getFloatTimeDomainData(samples);
      return Math.sqrt(samples.reduce((sum, value) => sum + value * value, 0) / samples.length);
    },
    close: () => {
      stream.getTracks().forEach((track) => track.stop());
      void context.close();
    },
  };
}

/** Kullanıcı "bitti" dedi (halkaya bastı): o ana kadar söylenen, sessizlik beklenmeden alınır.
 * Dinlerken hiçbir şey söylenmeden basılırsa dinleme boş (null) döner. */
export type FinishRequest = { requested: boolean };

function clearFinish(finish: FinishRequest | undefined) {
  if (finish !== undefined) {
    finish.requested = false;
  }
}

export type Recording = { stop: () => Promise<Blob>; cancel: () => void };

export function record(stream: MediaStream): Recording {
  const recorder = new MediaRecorder(stream);
  const parts: Blob[] = [];
  recorder.ondataavailable = (event) => parts.push(event.data);
  recorder.start();
  const toBlob = () => new Blob(parts, { type: recorder.mimeType });
  return {
    stop: () =>
      new Promise((resolve) => {
        if (recorder.state === "inactive") {
          resolve(toBlob());
          return;
        }
        recorder.onstop = () => resolve(toBlob());
        recorder.stop();
      }),
    cancel: () => {
      if (recorder.state !== "inactive") {
        recorder.stop();
      }
    },
  };
}

/** Bir konuşma bitene kadar dinler; iptal edilirse ya da hiçbir şey söylenmeden "bitti"
 * denirse null döner. */
export function listenForUtterance(
  microphone: Microphone,
  onLevel: (level: number) => void,
  signal: AbortSignal,
  finishRequest?: FinishRequest,
): Promise<Blob | null> {
  return new Promise((resolve) => {
    // Önceki dinlemenin sonunda basılmış "bitti" bu söz için değildir.
    clearFinish(finishRequest);
    let recording = record(microphone.stream);
    let vad = INITIAL_VAD;
    // Eşiği bir an bile aşan ses: kısa ya da kısık söz yutulmasın, yazıya çevrilsin.
    let hasHeardSound = false;
    const finish = (timer: number, result: Promise<Blob | null>) => {
      window.clearInterval(timer);
      void result.then(resolve);
    };
    const timer = window.setInterval(() => {
      if (signal.aborted) {
        recording.cancel();
        finish(timer, Promise.resolve(null));
        return;
      }
      const level = microphone.level();
      onLevel(level);
      const step = stepVad(vad, level, TICK_MS);
      vad = step.state;
      hasHeardSound ||= vad.speechMs > 0;
      // İstek her tikte okunur ve silinir: bayat kalan istek sonraki sözü yarıda keserdi.
      const isAskedToFinish = finishRequest?.requested === true;
      clearFinish(finishRequest);
      if (isAskedToFinish && !hasHeardSound && step.decision !== "end") {
        recording.cancel();
        finish(timer, Promise.resolve(null));
      } else if (step.decision === "end" || isAskedToFinish) {
        finish(timer, recording.stop());
      } else if (step.decision === "restart") {
        recording.cancel();
        recording = record(microphone.stream);
        vad = { ...INITIAL_VAD, noiseFloor: vad.noiseFloor };
        hasHeardSound = false;
      }
    }, TICK_MS);
  });
}

import { afterEach, describe, expect, it, vi } from "vitest";

import {
  INITIAL_VAD,
  speechThreshold,
  listenForUtterance,
  stepVad,
  type Microphone,
  type VadDecision,
  type VadState,
} from "./listening";

const TICK = 50;

function run(levels: number[], start: VadState = INITIAL_VAD) {
  let state = start;
  const decisions: VadDecision[] = [];
  for (const level of levels) {
    const step = stepVad(state, level, TICK);
    state = step.state;
    decisions.push(step.decision);
  }
  return { state, decisions };
}

const ticks = (level: number, ms: number) => Array<number>(Math.ceil(ms / TICK)).fill(level);

describe("speech detection", () => {
  it("ends after a pause that follows speech", () => {
    const { decisions } = run([...ticks(0.2, 400), ...ticks(0.001, 900)]);

    expect(decisions.at(-1)).toBe("end");
    expect(decisions.slice(0, -1)).not.toContain("end");
  });

  it("does not end during a short pause between words", () => {
    const { decisions } = run([...ticks(0.2, 400), ...ticks(0.001, 500), ...ticks(0.2, 100)]);

    expect(decisions).not.toContain("end");
  });

  it("ignores a short click", () => {
    const { state, decisions } = run([...ticks(0.5, 100), ...ticks(0.001, 2000)]);

    expect(state.hasSpeech).toBe(false);
    expect(decisions).not.toContain("end");
  });

  it("restarts the recording when nobody speaks", () => {
    expect(run(ticks(0.001, 15_000)).decisions.at(-1)).toBe("restart");
  });

  it("stops a very long utterance", () => {
    expect(run(ticks(0.2, 30_000)).decisions.at(-1)).toBe("end");
  });

  it("raises the threshold in a noisy room", () => {
    const { state } = run(ticks(0.015, 4000));
    const noisy = run(ticks(0.03, 1000), { ...INITIAL_VAD, noiseFloor: 0.015 });

    expect(speechThreshold(0.015)).toBeGreaterThan(0.03);
    expect(state.hasSpeech).toBe(false);
    expect(noisy.state.hasSpeech).toBe(false);
  });
});

describe("listening with a working recorder", () => {
  afterEach(() => {
    vi.useRealTimers();
    vi.unstubAllGlobals();
  });

  class FakeRecorder {
    state = "recording";
    mimeType = "audio/webm";
    ondataavailable: ((event: { data: Blob }) => void) | null = null;
    onstop: (() => void) | null = null;
    start() {}
    stop() {
      this.state = "inactive";
      this.ondataavailable?.({ data: new Blob(["ses"]) });
      this.onstop?.();
    }
  }

  function microphoneAt(level: { value: number }): Microphone {
    return { stream: {}, level: () => level.value, close: () => undefined } as unknown as Microphone;
  }

  it("takes what was said so far when the user says they are done", async () => {
    vi.useFakeTimers();
    vi.stubGlobal("MediaRecorder", FakeRecorder);
    const level = { value: 0.3 };
    const finish = { requested: false };
    const result = listenForUtterance(
      microphoneAt(level),
      () => undefined,
      new AbortController().signal,
      finish,
    );
    let heard: Blob | null | undefined;
    void result.then((blob) => (heard = blob));

    await vi.advanceTimersByTimeAsync(400);
    expect(heard).toBeUndefined();
    finish.requested = true;
    await vi.advanceTimersByTimeAsync(60);

    expect(heard).toBeInstanceOf(Blob);
    expect(finish.requested).toBe(false);
  });

  it("ends with nothing when told it is done before anything was said", async () => {
    // Hiçbir şey söylenmeden halkaya basmak sesli modu kapatır; dinleme boş döner.
    vi.useFakeTimers();
    vi.stubGlobal("MediaRecorder", FakeRecorder);
    const finish = { requested: false };
    const result = listenForUtterance(
      microphoneAt({ value: 0 }),
      () => undefined,
      new AbortController().signal,
      finish,
    );
    let heard: Blob | null | undefined;
    void result.then((blob) => (heard = blob));

    await vi.advanceTimersByTimeAsync(300);
    expect(heard).toBeUndefined();
    finish.requested = true;
    await vi.advanceTimersByTimeAsync(60);

    expect(heard).toBeNull();
    expect(finish.requested).toBe(false);
  });

  it("keeps a short word said just before being told it is done", async () => {
    // Kısa ya da kısık söz "hiçbir şey söylenmedi" sayılıp yutulmamalı.
    vi.useFakeTimers();
    vi.stubGlobal("MediaRecorder", FakeRecorder);
    const level = { value: 0 };
    const finish = { requested: false };
    const result = listenForUtterance(
      microphoneAt(level),
      () => undefined,
      new AbortController().signal,
      finish,
    );
    let heard: Blob | null | undefined;
    void result.then((blob) => (heard = blob));

    await vi.advanceTimersByTimeAsync(300);
    level.value = 0.3;
    await vi.advanceTimersByTimeAsync(100);
    finish.requested = true;
    await vi.advanceTimersByTimeAsync(60);

    expect(heard).toBeInstanceOf(Blob);
  });

  it("ignores a request left over from before listening began", async () => {
    vi.useFakeTimers();
    vi.stubGlobal("MediaRecorder", FakeRecorder);
    const finish = { requested: true };
    const result = listenForUtterance(
      microphoneAt({ value: 0 }),
      () => undefined,
      new AbortController().signal,
      finish,
    );
    let heard: Blob | null | undefined;
    void result.then((blob) => (heard = blob));

    await vi.advanceTimersByTimeAsync(300);

    expect(heard).toBeUndefined();
    expect(finish.requested).toBe(false);
  });
});

describe("ending while the microphone is already closed", () => {
  afterEach(() => {
    vi.useRealTimers();
    vi.unstubAllGlobals();
  });

  class ClosedRecorder {
    state = "inactive";
    mimeType = "audio/webm";
    start() {}
    stop() {
      throw new DOMException("inactive", "InvalidStateError");
    }
  }

  const microphone = { stream: {}, level: () => 0, close: () => undefined } as unknown as Microphone;

  it("finishes listening without an error", async () => {
    vi.useFakeTimers();
    vi.stubGlobal("MediaRecorder", ClosedRecorder);
    const controller = new AbortController();
    const result = listenForUtterance(microphone, () => undefined, controller.signal);

    controller.abort();
    await vi.advanceTimersByTimeAsync(60);

    await expect(result).resolves.toBeNull();
  });
});

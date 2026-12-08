/**
 * Bounded, deterministic movement recorder for Norn's Shade.
 *
 * The recorder is deliberately independent of rendering and puzzle state. A world
 * supplies an allowlist of shade-operable device IDs and decides how replayed
 * interactions are applied. The transient playback actor is never a real player.
 */
export const SHADE_TRACE_VERSION = 1;
export const SHADE_MAX_DURATION_MS = 8000;
export const SHADE_SAMPLE_INTERVAL_MS = 50;
export const SHADE_MAX_SAMPLES = 160;
export const SHADE_MAX_INTERACTIONS = 24;

const finite = value => Number.isFinite(value);
const clamp = (value, min, max) => Math.max(min, Math.min(max, value));

function validFrame(frame, previousTime, allowedDeviceIds) {
  return frame && finite(frame.t) && frame.t >= 0 && frame.t <= SHADE_MAX_DURATION_MS &&
    frame.t > previousTime && finite(frame.x) && finite(frame.y) &&
    finite(frame.w) && frame.w > 0 && frame.w <= 160 &&
    finite(frame.h) && frame.h > 0 && frame.h <= 160 &&
    (frame.interactDeviceId == null || allowedDeviceIds.has(frame.interactDeviceId));
}

export class NornsShadeSystem {
  constructor({ allowedDeviceIds = [], maxDurationMs = SHADE_MAX_DURATION_MS,
    sampleIntervalMs = SHADE_SAMPLE_INTERVAL_MS } = {}) {
    this.allowedDeviceIds = new Set(allowedDeviceIds);
    this.maxDurationMs = clamp(maxDurationMs, 500, SHADE_MAX_DURATION_MS);
    this.sampleIntervalMs = clamp(sampleIntervalMs, 25, 100);
    this.frames = [];
    this.mode = 'idle';
    this.elapsedMs = 0;
    this.recordedMs = 0;
    this.sampleAccumulatorMs = 0;
    this.interactionCount = 0;
    this.pendingInteractionId = null;
    this.firedInteractions = new Set();
    this.actor = null;
  }

  configure(allowedDeviceIds = []) {
    if (!Array.isArray(allowedDeviceIds) || allowedDeviceIds.some(id => typeof id !== 'string' || !id)) {
      throw new TypeError('Invalid Norn shade interaction allowlist');
    }
    this.allowedDeviceIds = new Set(allowedDeviceIds);
    this.clear();
    return true;
  }

  get isRecording() { return this.mode === 'recording'; }
  get isPlaying() { return this.mode === 'playing'; }
  get hasTrace() { return this.frames.length >= 2; }

  startRecording(player) {
    if (!player || !finite(player.x) || !finite(player.y)) return false;
    this.frames = [];
    this.mode = 'recording';
    this.elapsedMs = 0;
    this.recordedMs = 0;
    this.sampleAccumulatorMs = 0;
    this.interactionCount = 0;
    this.pendingInteractionId = null;
    this.firedInteractions.clear();
    this.actor = null;
    this.#append(player, null, true);
    return true;
  }

  record(dt, player, interactDeviceId = null) {
    if (!this.isRecording || !player || !finite(dt) || dt < 0 ||
        !finite(player.x) || !finite(player.y)) return false;
    const step = Math.min(dt * 1000, 100);
    this.recordedMs = Math.min(this.maxDurationMs, this.recordedMs + step);
    this.sampleAccumulatorMs += step;
    if (interactDeviceId != null && this.allowedDeviceIds.has(interactDeviceId) &&
        this.interactionCount + (this.pendingInteractionId ? 1 : 0) < SHADE_MAX_INTERACTIONS) {
      this.pendingInteractionId = interactDeviceId;
    }
    if (this.sampleAccumulatorMs >= this.sampleIntervalMs || this.recordedMs >= this.maxDurationMs) {
      this.sampleAccumulatorMs %= this.sampleIntervalMs;
      this.#append(player, this.pendingInteractionId);
      if (this.pendingInteractionId) this.interactionCount += 1;
      this.pendingInteractionId = null;
    }
    if (this.recordedMs >= this.maxDurationMs) this.stopRecording();
    return true;
  }

  #append(player, interactDeviceId, first = false) {
    if (this.frames.length >= SHADE_MAX_SAMPLES) return;
    const frame = {
      t: first ? 0 : this.recordedMs,
      x: player.x, y: player.y,
      w: clamp(player.width ?? player.w ?? 48, 1, 160),
      h: clamp(player.height ?? player.h ?? 36, 1, 160),
      interactDeviceId: interactDeviceId ?? null
    };
    if (this.frames.length && frame.t <= this.frames.at(-1).t) {
      frame.t = Math.min(this.maxDurationMs, this.frames.at(-1).t + 1);
    }
    if (frame.t <= this.maxDurationMs) this.frames.push(frame);
  }

  stopRecording() {
    if (!this.isRecording) return false;
    this.mode = this.frames.length >= 2 ? 'ready' : 'idle';
    this.elapsedMs = 0;
    return this.hasTrace;
  }

  startPlayback() {
    if (!this.hasTrace || this.isRecording) return false;
    this.mode = 'playing';
    this.elapsedMs = 0;
    this.firedInteractions.clear();
    this.actor = this.#actorAt(0);
    return true;
  }

  update(dt, onInteraction = null) {
    if (!this.isPlaying || !finite(dt) || dt < 0) return null;
    const duration = this.frames.at(-1).t;
    const previous = this.elapsedMs;
    this.elapsedMs = Math.min(duration, this.elapsedMs + Math.min(dt * 1000, 100));
    for (let index = 0; index < this.frames.length; index += 1) {
      const frame = this.frames[index];
      if (frame.interactDeviceId == null || frame.t <= previous || frame.t > this.elapsedMs ||
          this.firedInteractions.has(index)) continue;
      this.firedInteractions.add(index);
      if (this.allowedDeviceIds.has(frame.interactDeviceId)) {
        onInteraction?.(frame.interactDeviceId, this.#actorAt(frame.t));
      }
    }
    this.actor = this.#actorAt(this.elapsedMs);
    if (this.elapsedMs >= duration) this.mode = 'ready';
    return this.actor;
  }

  #actorAt(timeMs) {
    if (!this.hasTrace) return null;
    let right = this.frames.findIndex(frame => frame.t >= timeMs);
    if (right < 0) right = this.frames.length - 1;
    const a = this.frames[Math.max(0, right - 1)];
    const b = this.frames[right];
    const span = Math.max(1, b.t - a.t);
    const mix = clamp((timeMs - a.t) / span, 0, 1);
    return {
      x: a.x + (b.x - a.x) * mix,
      y: a.y + (b.y - a.y) * mix,
      width: a.w + (b.w - a.w) * mix,
      height: a.h + (b.h - a.h) * mix,
      alive: true, fall: 0, shade: true, index: -1
    };
  }

  clear() {
    this.frames = [];
    this.mode = 'idle';
    this.elapsedMs = 0;
    this.recordedMs = 0;
    this.sampleAccumulatorMs = 0;
    this.interactionCount = 0;
    this.pendingInteractionId = null;
    this.firedInteractions.clear();
    this.actor = null;
  }

  serialize() {
    return { version: SHADE_TRACE_VERSION, frames: this.frames.map(frame => ({ ...frame })) };
  }

  validateSnapshot(snapshot) {
    if (!snapshot || snapshot.version !== SHADE_TRACE_VERSION || !Array.isArray(snapshot.frames) ||
        snapshot.frames.length < 2 || snapshot.frames.length > SHADE_MAX_SAMPLES) {
      throw new TypeError('Invalid Norn shade trace');
    }
    let previousTime = -1, interactions = 0;
    for (const frame of snapshot.frames) {
      if (!validFrame(frame, previousTime, this.allowedDeviceIds)) throw new TypeError('Invalid Norn shade frame');
      if (frame.interactDeviceId != null) interactions += 1;
      previousTime = frame.t;
    }
    if (previousTime > this.maxDurationMs || interactions > SHADE_MAX_INTERACTIONS) {
      throw new TypeError('Norn shade trace exceeds its limits');
    }
    return true;
  }

  restore(snapshot) {
    this.validateSnapshot(snapshot);
    this.frames = snapshot.frames.map(frame => ({ ...frame }));
    this.mode = 'ready';
    this.elapsedMs = 0;
    this.recordedMs = this.frames.at(-1).t;
    this.interactionCount = this.frames.filter(frame => frame.interactDeviceId != null).length;
    this.firedInteractions.clear();
    this.actor = null;
    return true;
  }
}

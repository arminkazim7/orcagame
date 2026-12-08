/**
 * Per-player air management for authored underwater survival zones.
 * Level data supplies the zone bounds and breathable pockets; this system owns
 * only the air budget, warning/grace timers and recovery cadence.
 */
import { intersectsRect, validateSurvivalBounds } from './SurvivalZoneGeometry.js';

export const BREATH_SYSTEM_VERSION = 1;
export const DEFAULT_BREATH_SETTINGS = Object.freeze({
  maxAir: 100,
  drainPerSecond: 4,
  refillPerSecond: 40,
  warningAt: 30,
  graceMs: 5000,
  damageIntervalMs: 2500
});

const finite = value => Number.isFinite(value);

function validateConfig(config) {
  if (!config || !Array.isArray(config.holes) || config.holes.length < 1 ||
      config.holes.length > 32) throw new TypeError('Invalid breath survival zone configuration');
  const bounds = validateSurvivalBounds(config.bounds, 'breath survival zone');
  const ids = new Set();
  for (const hole of config.holes) {
    if (!hole || typeof hole.id !== 'string' || !hole.id || ids.has(hole.id) ||
        ![hole.x, hole.y, hole.w, hole.h].every(finite) || hole.w <= 0 || hole.h <= 0 ||
        hole.x < bounds.x || hole.y < bounds.y ||
        hole.x + hole.w > bounds.x + bounds.w || hole.y + hole.h > bounds.y + bounds.h) {
      throw new TypeError('Invalid breathing-hole definition');
    }
    ids.add(hole.id);
  }
  const settings = { ...DEFAULT_BREATH_SETTINGS, ...(config.settings ?? {}) };
  if (![settings.maxAir, settings.drainPerSecond, settings.refillPerSecond, settings.warningAt,
    settings.graceMs, settings.damageIntervalMs].every(finite) ||
    settings.maxAir <= 0 || settings.drainPerSecond < 0 || settings.refillPerSecond <= 0 ||
    settings.warningAt < 0 || settings.warningAt >= settings.maxAir ||
    settings.graceMs < 1000 || settings.damageIntervalMs < 1000) {
    throw new TypeError('Invalid breath survival settings');
  }
  return { bounds, holes: config.holes.map(hole => ({ ...hole })),
    settings, label: String(config.label ?? 'UNDER-ICE AIR ZONE').slice(0, 60) };
}

export class BreathSystem {
  constructor(config = null) {
    this.config = config ? validateConfig(config) : null;
    this.players = new Map();
  }

  configure(config = null) {
    this.config = config ? validateConfig(config) : null;
    this.reset();
  }

  get enabled() { return Boolean(this.config); }

  #state(playerIndex) {
    if (!this.players.has(playerIndex)) {
      this.players.set(playerIndex, {
        air: this.config?.settings.maxAir ?? DEFAULT_BREATH_SETTINGS.maxAir,
        graceRemainingMs: 0,
        damageCooldownMs: 0,
        warning: false,
        holeId: null
      });
    }
    return this.players.get(playerIndex);
  }

  update(playerIndex, player, dt) {
    if (!this.config || !Number.isInteger(playerIndex) || playerIndex < 0 || playerIndex > 1 ||
        !player || ![player.x, player.y, player.width, player.height].every(finite) ||
        !finite(dt) || dt < 0) return null;
    const state = this.#state(playerIndex);
    const settings = this.config.settings;
    const bounds = { x: player.x, y: player.y, w: player.width, h: player.height };
    const inZone = intersectsRect(bounds, this.config.bounds);
    const hole = inZone ? this.config.holes.find(item => intersectsRect(bounds, item)) ?? null : null;
    const previousWarning = state.warning;
    const previousAir = state.air;

    if (!inZone || hole) {
      state.air = Math.min(settings.maxAir, state.air + settings.refillPerSecond * dt);
      state.graceRemainingMs = 0;
      state.damageCooldownMs = 0;
    } else {
      state.air = Math.max(0, state.air - settings.drainPerSecond * dt);
      if (state.air <= 0) {
        state.graceRemainingMs = Math.max(0, state.graceRemainingMs - dt * 1000);
        if (state.graceRemainingMs <= 0) {
          state.damageCooldownMs -= dt * 1000;
          if (state.damageCooldownMs <= 0) state.damageCooldownMs = settings.damageIntervalMs;
        }
      }
    }

    if (state.air > 0) {
      state.graceRemainingMs = 0;
      state.damageCooldownMs = 0;
    } else if (previousAir > 0) {
      state.graceRemainingMs = settings.graceMs;
      state.damageCooldownMs = 0;
    }

    state.warning = state.air > 0 && state.air <= settings.warningAt;
    state.holeId = hole?.id ?? null;
    const damage = state.air <= 0 && state.graceRemainingMs <= 0 &&
      state.damageCooldownMs === settings.damageIntervalMs;
    return {
      playerIndex, air: state.air, maxAir: settings.maxAir,
      inZone, inHole: Boolean(hole), holeId: state.holeId,
      warning: state.warning, warningStarted: state.warning && !previousWarning,
      depleted: state.air <= 0, graceRemainingMs: state.graceRemainingMs,
      damage, refilled: state.air > previousAir
    };
  }

  reset(playerIndex = null) {
    if (playerIndex == null) this.players.clear();
    else this.players.delete(playerIndex);
  }

  serialize() {
    return {
      version: BREATH_SYSTEM_VERSION,
      players: [...this.players.entries()].sort(([a], [b]) => a - b).map(([playerIndex, state]) => ({
        playerIndex, air: state.air, graceRemainingMs: state.graceRemainingMs,
        damageCooldownMs: state.damageCooldownMs, warning: state.warning
      }))
    };
  }

  validateSnapshot(snapshot) {
    if (!this.config || !snapshot || snapshot.version !== BREATH_SYSTEM_VERSION ||
        !Array.isArray(snapshot.players) || snapshot.players.length > 2) {
      throw new TypeError('Invalid breath survival snapshot');
    }
    const indices = new Set();
    for (const state of snapshot.players) {
      if (!state || !Number.isInteger(state.playerIndex) || state.playerIndex < 0 || state.playerIndex > 1 ||
          indices.has(state.playerIndex) || !finite(state.air) || state.air < 0 ||
          state.air > this.config.settings.maxAir || !finite(state.graceRemainingMs) ||
          state.graceRemainingMs < 0 || state.graceRemainingMs > this.config.settings.graceMs ||
          !finite(state.damageCooldownMs) || state.damageCooldownMs < 0 ||
          state.damageCooldownMs > this.config.settings.damageIntervalMs ||
          typeof state.warning !== 'boolean' ||
          state.warning !== (state.air > 0 && state.air <= this.config.settings.warningAt) ||
          (state.air > 0 && (state.graceRemainingMs > 0 || state.damageCooldownMs > 0)) ||
          (state.graceRemainingMs > 0 && state.damageCooldownMs > 0) ||
          (state.air === 0 && state.graceRemainingMs === 0 && state.damageCooldownMs === 0)) {
        throw new TypeError('Invalid breath survival player state');
      }
      indices.add(state.playerIndex);
    }
    return true;
  }

  restore(snapshot) {
    this.validateSnapshot(snapshot);
    this.players.clear();
    for (const saved of snapshot.players) this.players.set(saved.playerIndex, {
      air: saved.air, graceRemainingMs: saved.graceRemainingMs,
      damageCooldownMs: saved.damageCooldownMs, warning: saved.warning, holeId: null
    });
    return true;
  }

  getPlayerState(playerIndex) {
    const state = this.players.get(playerIndex);
    return state ? { ...state } : null;
  }
}

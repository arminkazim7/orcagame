/**
 * Per-player exposure management for deep-water pressure zones.
 * Authored domes are safe pockets; a dome with a condition is safe only while
 * its linked puzzle device is powered. Pressure bursts remain a separate mechanic.
 */
import { findSafePocket, intersectsRect, isFiniteRect, validateSurvivalBounds } from './SurvivalZoneGeometry.js';

export const PRESSURE_DOME_VERSION = 1;
export const DEFAULT_PRESSURE_SETTINGS = Object.freeze({
  maxExposure: 100,
  exposurePerSecond: 16,
  recoveryPerSecond: 32,
  warningAt: 60,
  graceMs: 5000,
  damageIntervalMs: 2500
});

const finite = Number.isFinite;

function validateConfig(config) {
  if (!config || !Array.isArray(config.domes) || config.domes.length < 1 || config.domes.length > 12) {
    throw new TypeError('Invalid pressure survival zone configuration');
  }
  const bounds = validateSurvivalBounds(config.bounds, 'pressure survival zone');
  const ids = new Set();
  const domes = config.domes.map(dome => {
    if (!dome || typeof dome.id !== 'string' || !dome.id || ids.has(dome.id) || !isFiniteRect(dome) ||
        dome.x < bounds.x || dome.y < bounds.y || dome.x + dome.w > bounds.x + bounds.w ||
        dome.y + dome.h > bounds.y + bounds.h ||
        (dome.when && (typeof dome.when !== 'object' || Array.isArray(dome.when) ||
          typeof dome.when.deviceId !== 'string' || !dome.when.deviceId ||
          !['boolean', 'number', 'string'].includes(typeof dome.when.value)))) {
      throw new TypeError('Invalid pressure dome definition');
    }
    ids.add(dome.id);
    return { id: dome.id, x: dome.x, y: dome.y, w: dome.w, h: dome.h,
      ...(dome.when ? { when: { ...dome.when } } : {}) };
  });
  const settings = { ...DEFAULT_PRESSURE_SETTINGS, ...(config.settings ?? {}) };
  if (![settings.maxExposure, settings.exposurePerSecond, settings.recoveryPerSecond,
    settings.warningAt, settings.graceMs, settings.damageIntervalMs].every(finite) ||
    settings.maxExposure <= 0 || settings.exposurePerSecond <= 0 || settings.recoveryPerSecond <= 0 ||
    settings.warningAt < 0 || settings.warningAt >= settings.maxExposure ||
    settings.graceMs < 1000 || settings.damageIntervalMs < 1000) {
    throw new TypeError('Invalid pressure survival settings');
  }
  return { bounds, domes, settings, label: String(config.label ?? 'CRUSH DEPTH').slice(0, 60) };
}

export class PressureDomeSystem {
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
    if (!this.players.has(playerIndex)) this.players.set(playerIndex, {
      exposure: 0, graceRemainingMs: 0, damageCooldownMs: 0, warning: false, domeId: null
    });
    return this.players.get(playerIndex);
  }

  getPoweredDomes(isPowered = () => true) {
    if (!this.config) return [];
    return this.config.domes.map(dome => ({ ...dome, powered: Boolean(isPowered(dome)) }));
  }

  update(playerIndex, player, dt, isPowered = () => true) {
    if (!this.config || !Number.isInteger(playerIndex) || playerIndex < 0 || playerIndex > 1 ||
        !player || ![player.x, player.y, player.width, player.height].every(finite) ||
        !finite(dt) || dt < 0) return null;
    const state = this.#state(playerIndex);
    const rect = { x: player.x, y: player.y, w: player.width, h: player.height };
    const inZone = intersectsRect(rect, this.config.bounds);
    const dome = inZone ? findSafePocket(rect, this.config.domes, isPowered) : null;
    const previousWarning = state.warning;
    const previousExposure = state.exposure;

    if (!inZone || dome) {
      state.exposure = Math.max(0, state.exposure - this.config.settings.recoveryPerSecond * dt);
    } else {
      state.exposure = Math.min(this.config.settings.maxExposure,
        state.exposure + this.config.settings.exposurePerSecond * dt);
      if (state.exposure >= this.config.settings.maxExposure) {
        state.graceRemainingMs = Math.max(0, state.graceRemainingMs - dt * 1000);
        if (state.graceRemainingMs <= 0) {
          state.damageCooldownMs -= dt * 1000;
          if (state.damageCooldownMs <= 0) state.damageCooldownMs = this.config.settings.damageIntervalMs;
        }
      }
    }

    if (state.exposure < this.config.settings.maxExposure) {
      state.graceRemainingMs = 0;
      state.damageCooldownMs = 0;
    } else if (previousExposure < this.config.settings.maxExposure) {
      state.graceRemainingMs = this.config.settings.graceMs;
      state.damageCooldownMs = 0;
    }
    state.warning = state.exposure >= this.config.settings.warningAt;
    state.domeId = dome?.id ?? null;
    const damage = state.exposure >= this.config.settings.maxExposure && state.graceRemainingMs <= 0 &&
      state.damageCooldownMs === this.config.settings.damageIntervalMs;
    return {
      playerIndex, exposure: state.exposure, maxExposure: this.config.settings.maxExposure,
      inZone, protected: Boolean(dome), domeId: state.domeId,
      warning: state.warning, warningStarted: state.warning && !previousWarning,
      critical: state.exposure >= this.config.settings.maxExposure,
      graceRemainingMs: state.graceRemainingMs, damage,
      recovering: state.exposure < previousExposure
    };
  }

  reset(playerIndex = null) {
    if (playerIndex == null) this.players.clear();
    else this.players.delete(playerIndex);
  }

  serialize() {
    return {
      version: PRESSURE_DOME_VERSION,
      players: [...this.players.entries()].sort(([a], [b]) => a - b).map(([playerIndex, state]) => ({
        playerIndex, exposure: state.exposure, graceRemainingMs: state.graceRemainingMs,
        damageCooldownMs: state.damageCooldownMs, warning: state.warning
      }))
    };
  }

  validateSnapshot(snapshot) {
    if (!this.config || !snapshot || snapshot.version !== PRESSURE_DOME_VERSION ||
        !Array.isArray(snapshot.players) || snapshot.players.length > 2) {
      throw new TypeError('Invalid pressure survival snapshot');
    }
    const indices = new Set();
    for (const state of snapshot.players) {
      if (!state || !Number.isInteger(state.playerIndex) || state.playerIndex < 0 || state.playerIndex > 1 ||
          indices.has(state.playerIndex) || !finite(state.exposure) || state.exposure < 0 ||
          state.exposure > this.config.settings.maxExposure || !finite(state.graceRemainingMs) ||
          state.graceRemainingMs < 0 || state.graceRemainingMs > this.config.settings.graceMs ||
          !finite(state.damageCooldownMs) || state.damageCooldownMs < 0 ||
          state.damageCooldownMs > this.config.settings.damageIntervalMs ||
          typeof state.warning !== 'boolean' ||
          state.warning !== (state.exposure >= this.config.settings.warningAt) ||
          (state.exposure < this.config.settings.maxExposure &&
            (state.graceRemainingMs > 0 || state.damageCooldownMs > 0)) ||
          (state.graceRemainingMs > 0 && state.damageCooldownMs > 0) ||
          (state.exposure >= this.config.settings.maxExposure && state.graceRemainingMs === 0 && state.damageCooldownMs === 0))
        throw new TypeError('Invalid pressure survival player state');
      indices.add(state.playerIndex);
    }
    return true;
  }

  restore(snapshot) {
    this.validateSnapshot(snapshot);
    this.players.clear();
    for (const saved of snapshot.players) this.players.set(saved.playerIndex, {
      exposure: saved.exposure, graceRemainingMs: saved.graceRemainingMs,
      damageCooldownMs: saved.damageCooldownMs, warning: saved.warning, domeId: null
    });
    return true;
  }

  getPlayerState(playerIndex) {
    const state = this.players.get(playerIndex);
    return state ? { ...state } : null;
  }
}

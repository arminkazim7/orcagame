const DEFINITIONS = Object.freeze({
  'sea-berry': Object.freeze({ id: 'sea-berry', name: 'Sea Berry', size: 1.4, jump: 1, protectionHits: 1 }),
  'golden-krill': Object.freeze({ id: 'golden-krill', name: 'Golden Krill', size: 1.8, jump: 1.35, protectionHits: 1 }),
  'bubble-shell': Object.freeze({ id: 'bubble-shell', name: 'Bubble Shell', size: 1, jump: 1, protectionHits: 1 }),
  'double-shot': Object.freeze({ id: 'double-shot', name: 'Double Shot', size: 1, jump: 1, protectionHits: 1 })
});
const ALIASES = Object.freeze({ berry: 'sea-berry', 'sea berry': 'sea-berry', krill: 'golden-krill', 'golden krill': 'golden-krill', bubble: 'bubble-shell', 'bubble shell': 'bubble-shell', 'double shot': 'double-shot' });
const isSizeUpgrade = id => id === 'sea-berry' || id === 'golden-krill';

/** Owns the active power-up slot and its independent one-hit shield. */
export class PowerUpManager {
  constructor({ player = null, events = null, state = null } = {}) {
    this.player = player;
    this.events = events;
    this.active = null;
    this.protectionHits = 0;
    if (state) this.deserialize(state);
    this._protectionListener = event => {
      if (this.protectionHits > 0 && (!event?.powerUp || !this.active || event.powerUp === DEFINITIONS[this.active].name)) {
        this.#consumeShield(event?.powerUp ?? this.active);
      }
    };
    this.events?.on?.('player.protectionConsumed', this._protectionListener);
  }
  #emit(name, data) { this.events?.emit?.(name, data); }
  #id(type) { const key = String(type ?? '').trim().toLowerCase(); return DEFINITIONS[key] ? key : ALIASES[key]; }
  collectPowerUp(type) {
    const id = this.#id(type);
    if (!id) throw new RangeError(`Unknown power-up: ${type}`);
    const previous = this.active;
    // Bubble Shell overlays the current size upgrade. Size pickups replace only
    // the size tier; all pickups refresh the independent one-hit shield.
    if (id !== 'bubble-shell') {
      const currentIsSizeUpgrade = isSizeUpgrade(this.active);
      const incomingIsWeaker = isSizeUpgrade(id) && currentIsSizeUpgrade &&
        DEFINITIONS[id].size < DEFINITIONS[this.active].size;
      if (!incomingIsWeaker) this.active = id;
    } else if (!this.active) this.active = id;
    this.protectionHits = 1;
    if (this.player?.applyPowerUp) this.player.applyPowerUp(id);
    this.#applyToPlayer();
    const result = this.getActivePowerUp();
    this.#emit('powerup.collected', { ...result, collected: id, replaced: previous !== this.active ? previous : null });
    this.#emit('powerup.applied', { ...DEFINITIONS[id], protectionHits: this.protectionHits });
    return result;
  }
  applyPowerUp() {
    this.#applyToPlayer();
    if (!this.active) return null;
    const effect = DEFINITIONS[this.active];
    this.#emit('powerup.applied', { ...effect, protectionHits: this.protectionHits });
    return this.getActivePowerUp();
  }
  #applyToPlayer() {
    if (!this.player) return;
    const effect = this.active ? DEFINITIONS[this.active] : null;
    if (effect && isSizeUpgrade(this.active)) {
      this.player.sizeScale = effect.size;
      this.player.jumpScale = effect.jump;
      if (this.player.setSize) this.player.setSize(effect.size);
      if (this.player.setJumpStrength) this.player.setJumpStrength(effect.jump);
    }
    // Non-size power-ups (Bubble Shell and Double Shot) must not reset an
    // existing size or jump multiplier.
    this.player.protectionHits = this.protectionHits;
    this.player.activePowerUp = effect?.name ?? null;
    this.player.doubleShot = this.active === 'double-shot';
  }
  #consumeShield(source = this.active) {
    if (this.protectionHits <= 0) return false;
    this.protectionHits = 0;
    if (this.player) this.player.protectionHits = 0;
    if (this.active === 'bubble-shell') {
      this.active = null;
      if (this.player) this.player.activePowerUp = null;
    }
    this.#emit('powerup.consumed', { id: typeof source === 'string' ? (this.#id(source) ?? source) : null,
      name: typeof source === 'string' ? (DEFINITIONS[this.#id(source)]?.name ?? source) : null });
    return true;
  }
  consumeProtection() {
    if (this.protectionHits <= 0) return false;
    return this.#consumeShield(this.active);
  }
  clearPowerUp(reason = 'cleared') {
    const previous = this.active;
    this.active = null; this.protectionHits = 0;
    this.player?.clearPowerUp?.();
    if (previous) this.#emit('powerup.cleared', { id: previous, reason });
    return previous !== null;
  }
  getActivePowerUp() {
    if (!this.active) return null;
    return { ...DEFINITIONS[this.active], protectionHits: this.protectionHits };
  }
  serialize() { return { active: this.active, protectionHits: this.protectionHits }; }
  restore(data = {}) {
    const id = this.#id(data.active ?? data.id);
    this.active = id;
    this.protectionHits = id ? Math.max(0, Math.min(1, Number(data.protectionHits ?? 1) || 0)) : 0;
    if (this.protectionHits === 0 && id === 'bubble-shell') this.active = null;
    this.#applyToPlayer();
    return this.getActivePowerUp();
  }
  deserialize(data = {}) { return this.restore(data); }
}
export { DEFINITIONS as POWER_UPS };

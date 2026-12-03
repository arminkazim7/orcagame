const distance = (a, b) => Math.hypot((a.x + (a.w ?? 0) / 2) - b.x, (a.y + (a.h ?? 0) / 2) - b.y);
const validState = (device, value) => {
  if (device.type === 'toggle' || device.type === 'activate') return typeof value === 'boolean';
  const limit = device.type === 'rotate' ? 4 : device.positions ?? device.stops?.length ?? 3;
  return Number.isInteger(value) && value >= 0 && value < limit;
};

/** Runtime for data-authored, world-space environmental puzzles. */
export class PuzzleSystem {
  constructor(events = null) {
    this.events = events;
    this.config = null;
    this.devices = [];
    this.states = new Map();
    this.schools = [];
    this.sequenceProgress = 0;
    this.completed = false;
    this.interactHeld = new Map();
    this.sonarHeld = new Map();
    this.nearby = null;
  }

  start(config = null) {
    this.config = config;
    this.devices = (config?.devices ?? []).map(item => ({ ...item, revealMs: 0 }));
    this.states = new Map(this.devices.map(item => [item.id, item.initial ?? (item.type === 'toggle' || item.type === 'activate' ? false : 0)]));
    this.schools = (config?.schools ?? []).map(school => ({ ...school }));
    this.sequenceProgress = 0;
    this.completed = !config;
    this.interactHeld.clear();
    this.sonarHeld.clear();
    this.nearby = null;
    this.#refreshCompletion(false);
  }

  isComplete() { return !this.config || this.completed; }

  getProgress() {
    if (!this.config) return { solved: 0, total: 0 };
    const required = this.config.required ?? [];
    return { solved: required.filter(item => this.states.get(item.deviceId) === item.value).length, total: required.length };
  }

  update(dt, actors = []) {
    if (!this.config) return;
    for (const item of this.devices) item.revealMs = Math.max(0, item.revealMs - dt * 1000);
    this.nearby = null;
    this.#updateSchools(dt);
    for (const actor of actors) {
      const player = actor.player, input = actor.input, index = actor.index ?? 0;
      if (!player || !input) continue;
      const candidate = this.#nearest(player);
      if (candidate) {
        const d = distance({ x: player.x, y: player.y, w: player.width, h: player.height }, this.#position(candidate));
        const currentD = this.nearby ? distance({ x: player.x, y: player.y, w: player.width, h: player.height }, this.#position(this.nearby)) : Infinity;
        if (d < currentD) this.nearby = candidate;
      }
      const held = Boolean(input.isDown?.('interact') ?? input.interact);
      const wasHeld = this.interactHeld.get(index) ?? false;
      if (!this.completed && held && !wasHeld) this.#interact(player);
      this.interactHeld.set(index, held);
      const sonar = Boolean(input.isDown?.('sonar') ?? input.sonar);
      const sonarWasHeld = this.sonarHeld.get(index) ?? false;
      if (sonar && !sonarWasHeld) this.#pulseSonar(player);
      this.sonarHeld.set(index, sonar);
    }
    this.#applyCurrents(dt, actors);
    this.#refreshCompletion(true);
  }

  #position(item) { return item.stops?.[this.states.get(item.id)] ?? { x: item.x, y: item.y }; }
  #visible(item) { return !item.hidden || item.revealMs > 0 || this.states.get(item.id) === true; }

  #nearest(player) {
    let best = null, bestDistance = Infinity;
    for (const item of this.devices) {
      if (!this.#visible(item)) continue;
      const d = distance({ x: player.x, y: player.y, w: player.width, h: player.height }, this.#position(item));
      if (d <= (this.config.interactionRadius ?? 112) && d < bestDistance) { best = item; bestDistance = d; }
    }
    return best;
  }

  #interact(player) {
    if (this.completed) return;
    const item = this.#nearest(player);
    this.nearby = item;
    if (!item) return;
    if (item.requiresSequence && this.sequenceProgress < (this.config.sequence?.length ?? 0)) {
      this.events?.emit?.('puzzle.hint', { puzzleId: this.config.id, message: 'Follow the garden sequence first.' });
      return;
    }
    const order = this.config.sequence ?? [];
    if (order.includes(item.id)) {
      const expected = order[this.sequenceProgress];
      if (item.id !== expected) {
        this.sequenceProgress = 0;
        for (const id of order) this.states.set(id, false);
        this.events?.emit?.('puzzle.sequenceReset', { puzzleId: this.config.id, deviceId: item.id });
        return;
      }
      this.sequenceProgress += 1;
      this.states.set(item.id, true);
    } else if (item.type === 'toggle') this.states.set(item.id, !this.states.get(item.id));
    else if (item.type === 'activate') this.states.set(item.id, true);
    else if (item.type === 'rotate') this.states.set(item.id, (this.states.get(item.id) + 1) % 4);
    else if (item.type === 'move') this.states.set(item.id, (this.states.get(item.id) + 1) % (item.positions ?? item.stops?.length ?? 3));
    this.events?.emit?.('puzzle.deviceChanged', { puzzleId: this.config.id, deviceId: item.id, state: this.states.get(item.id) });
    this.#refreshCompletion(true);
  }

  #pulseSonar(player) {
    const range = this.config.sonarRange ?? 680;
    let revealed = 0;
    for (const item of this.devices) {
      if (!item.hidden || distance({ x: player.x, y: player.y, w: player.width, h: player.height }, this.#position(item)) > range) continue;
      item.revealMs = 4200;
      revealed += 1;
    }
    this.events?.emit?.('puzzle.sonar', { puzzleId: this.config.id, x: player.x + player.width / 2, y: player.y + player.height / 2, revealed });
  }

  #updateSchools(dt) {
    for (const school of this.schools) {
      if (!school.route?.length) continue;
      const target = school.route[Math.min(this.sequenceProgress, school.route.length - 1)];
      const dx = target.x - school.x, dy = target.y - school.y, length = Math.hypot(dx, dy);
      const step = (school.speed ?? 115) * dt;
      if (length <= step || length < 1) { school.x = target.x; school.y = target.y; }
      else { school.x += dx / length * step; school.y += dy / length * step; }
    }
  }

  #applyCurrents(dt, actors) {
    for (const current of this.config.currents ?? []) {
      if (current.when && this.states.get(current.when.deviceId) !== current.when.value) continue;
      for (const actor of actors) {
        const player = actor.player;
        if (!player) continue;
        const overlaps = player.x < current.x + current.w && player.x + player.width > current.x &&
          player.y < current.y + current.h && player.y + player.height > current.y;
        if (!overlaps) continue;
        player.vx = Math.max(-300, Math.min(300, player.vx + (current.vx ?? 0) * dt));
        player.vy = Math.max(-260, Math.min(260, player.vy + (current.vy ?? 0) * dt));
      }
    }
  }

  #refreshCompletion(emit) {
    if (!this.config) { this.completed = true; return; }
    const next = (this.config.required ?? []).every(item => this.states.get(item.deviceId) === item.value);
    if (next && !this.completed && emit) this.events?.emit?.('puzzle.completed', { puzzleId: this.config.id });
    this.completed = next;
  }

  serialize() {
    if (!this.config) return null;
    return { id: this.config.id, states: Object.fromEntries(this.states), sequenceProgress: this.sequenceProgress, completed: this.completed };
  }

  validateSnapshot(snapshot) {
    if (!this.config || !snapshot || snapshot.id !== this.config.id || !snapshot.states || typeof snapshot.states !== 'object' ||
        !Number.isInteger(snapshot.sequenceProgress) || snapshot.sequenceProgress < 0 ||
        snapshot.sequenceProgress > (this.config.sequence?.length ?? 0) || typeof snapshot.completed !== 'boolean') {
      throw new TypeError('Invalid saved puzzle state');
    }
    const expected = new Map(this.devices.map(item => [item.id, item]));
    const keys = Object.keys(snapshot.states);
    if (keys.length !== expected.size || keys.some(id => !expected.has(id) || !validState(expected.get(id), snapshot.states[id]))) {
      throw new TypeError('Saved puzzle devices do not match the active level');
    }
    const solved = (this.config.required ?? []).every(item => snapshot.states[item.deviceId] === item.value);
    if (snapshot.completed !== solved) throw new TypeError('Saved puzzle completion state is inconsistent');
    const order = this.config.sequence ?? [];
    if (order.some((id, index) => snapshot.states[id] !== (index < snapshot.sequenceProgress))) {
      throw new TypeError('Saved puzzle sequence state is inconsistent');
    }
    return true;
  }

  restore(snapshot) {
    this.validateSnapshot(snapshot);
    this.states = new Map(Object.entries(snapshot.states));
    this.sequenceProgress = snapshot.sequenceProgress;
    this.completed = snapshot.completed;
    return true;
  }

  render(ctx) {
    if (!this.config) return;
    for (const beam of this.config.beams ?? []) {
      const aligned = this.states.get(beam.deviceId) === beam.target;
      ctx.save(); ctx.globalAlpha = aligned ? 0.95 : 0.22;
      ctx.strokeStyle = aligned ? '#fff4a8' : '#9db7c7'; ctx.lineWidth = aligned ? 5 : 3;
      ctx.shadowColor = '#fff4a8'; ctx.shadowBlur = aligned ? 14 : 0;
      ctx.beginPath(); ctx.moveTo(beam.from.x, beam.from.y); ctx.lineTo(beam.to.x, beam.to.y); ctx.stroke(); ctx.restore();
    }
    for (const current of this.config.currents ?? []) {
      const active = !current.when || this.states.get(current.when.deviceId) === current.when.value;
      ctx.save(); ctx.globalAlpha = active ? 0.45 : 0.12; ctx.strokeStyle = '#9cecff'; ctx.lineWidth = 3;
      const direction = Math.sign(current.vx || current.vy || 1);
      for (let x = current.x + 38; x < current.x + current.w - 20; x += 95) {
        const y = current.y + current.h / 2;
        ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x + direction * 28, y - Math.sign(current.vy || 0) * 8); ctx.stroke();
        ctx.beginPath(); ctx.moveTo(x + direction * 28, y - Math.sign(current.vy || 0) * 8);
        ctx.lineTo(x + direction * 16, y - Math.sign(current.vy || 0) * 15);
        ctx.lineTo(x + direction * 16, y + Math.sign(current.vy || 0)); ctx.stroke();
      }
      ctx.restore();
    }
    for (const school of this.schools) {
      ctx.save(); ctx.translate(school.x, school.y); ctx.fillStyle = '#baf7ff'; ctx.shadowColor = '#71eaff'; ctx.shadowBlur = 12;
      for (let i = 0; i < 5; i++) {
        const offset = (i - 2) * 15;
        ctx.beginPath(); ctx.ellipse(offset, Math.sin((school.x + i * 19) * 0.015) * 5, 7, 4, 0, 0, Math.PI * 2); ctx.fill();
        ctx.beginPath(); ctx.moveTo(offset - 5, 0); ctx.lineTo(offset - 11, -4); ctx.lineTo(offset - 11, 4); ctx.closePath(); ctx.fill();
      }
      ctx.restore();
    }
    for (const item of this.devices) {
      if (!this.#visible(item)) continue;
      const state = this.states.get(item.id), position = this.#position(item);
      const active = state === true || (typeof state === 'number' && state === (item.target ?? 1));
      const color = active ? '#8df4c7' : '#f5c879';
      ctx.save(); ctx.translate(position.x, position.y);
      ctx.globalAlpha = item.hidden ? Math.min(1, item.revealMs / 700) : 1;
      ctx.shadowColor = color; ctx.shadowBlur = active ? 16 : 7;
      ctx.fillStyle = active ? 'rgba(75,220,165,.28)' : 'rgba(245,200,121,.2)';
      ctx.strokeStyle = color; ctx.lineWidth = 3; ctx.beginPath();
      if (item.type === 'rotate') ctx.rect(-17, -17, 34, 34);
      else if (item.type === 'move') ctx.rect(-19, -13, 38, 26);
      else ctx.arc(0, 0, 19, 0, Math.PI * 2);
      ctx.fill(); ctx.stroke(); ctx.shadowBlur = 0;
      ctx.fillStyle = color; ctx.font = 'bold 12px system-ui, sans-serif'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      const glyph = item.type === 'rotate' || item.type === 'move' ? String(state + 1) : active ? '✓' : '○';
      ctx.fillText(glyph, 0, 1); ctx.fillStyle = '#f2fbff'; ctx.font = '11px system-ui, sans-serif'; ctx.fillText(item.label, 0, -31);
      ctx.restore();
    }
    if (!this.completed && this.nearby && this.#visible(this.nearby)) {
      const position = this.#position(this.nearby);
      ctx.save(); ctx.fillStyle = '#f5fbff'; ctx.font = 'bold 13px system-ui, sans-serif'; ctx.textAlign = 'center';
      ctx.fillText('E  INTERACT', position.x, position.y - 52); ctx.restore();
    }
  }
}

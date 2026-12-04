const distance = (a, b) => Math.hypot((a.x + (a.w ?? 0) / 2) - b.x, (a.y + (a.h ?? 0) / 2) - b.y);
const validState = (device, value) => {
  if (device.type === 'toggle' || device.type === 'activate' || device.type === 'plate' || device.type === 'receiver') return typeof value === 'boolean';
  if (device.pushable && value === -1) return true;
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
    this.objectPositions = new Map();
    this.schools = [];
    this.sequenceProgress = 0;
    this.completed = false;
    this.bossWindowMs = 0;
    this.phaseTimes = new Map();
    this.interactHeld = new Map();
    this.sonarHeld = new Map();
    this.nearby = null;
    this.elapsedMs = 0;
  }

  start(config = null) {
    this.config = config;
    this.elapsedMs = 0;
    this.devices = (config?.devices ?? []).map(item => ({ ...item, revealMs: 0, pulseMs: 0 }));
    this.states = new Map(this.devices.map(item => [item.id, item.initial ?? (['toggle', 'activate', 'plate', 'receiver'].includes(item.type) ? false : 0)]));
    this.objectPositions = new Map(this.devices.filter(item => item.pushable).map(item => [item.id, { x: item.x, y: item.y }]));
    this.schools = (config?.schools ?? []).map(school => ({ ...school }));
    this.sequenceProgress = 0;
    this.completed = !config;
    this.bossWindowMs = 0;
    const phases = config?.phases ?? [];
    if (new Set(phases.map(phase => phase.id)).size !== phases.length || phases.some(phase => !phase.id || !Number.isFinite(phase.periodMs) || phase.periodMs <= 0 || !Number.isFinite(phase.activeMs) || phase.activeMs < 0 || phase.activeMs > phase.periodMs || (phase.offsetMs != null && !Number.isFinite(phase.offsetMs)))) {
      throw new TypeError('Invalid puzzle phase definition');
    }
    this.phaseTimes = new Map(phases.map(phase => [phase.id, ((phase.offsetMs ?? 0) % phase.periodMs + phase.periodMs) % phase.periodMs]));
    this.plateOccupancy = new Map();
    this.plateHoldTimes = new Map(this.devices.filter(item => item.type === 'plate').map(item => [item.id, 0]));
    const deviceById = new Map(this.devices.map(item => [item.id, item]));
    for (const plate of this.devices.filter(item => item.type === 'plate')) {
      const linkedIds = plate.linkedObjects ?? (plate.linkedObject ? [plate.linkedObject] : []);
      if ((plate.linkedObject && plate.linkedObjects) ||
          (plate.linkedObjects != null && !Array.isArray(plate.linkedObjects)) ||
          new Set(linkedIds).size !== linkedIds.length ||
          linkedIds.some(id => !deviceById.get(id)?.pushable) ||
          (plate.requiredCount != null && (!Number.isInteger(plate.requiredCount) || plate.requiredCount < 1 || plate.requiredCount > 8)) ||
          (plate.acceptPlayer != null && typeof plate.acceptPlayer !== 'boolean') ||
          (plate.acceptPushable != null && typeof plate.acceptPushable !== 'boolean') ||
          (plate.acceptedTags != null && (!Array.isArray(plate.acceptedTags) || plate.acceptedTags.some(tag => typeof tag !== 'string' || !tag))) ||
          (plate.holdMs != null && (!Number.isFinite(plate.holdMs) || plate.holdMs < 0 || plate.holdMs > 10000))) {
        throw new TypeError(`Invalid pressure plate definition: ${plate.id}`);
      }
    }
    this.interactHeld.clear();
    this.sonarHeld.clear();
    this.nearby = null;
    this.#refreshCompletion(false);
  }

  isComplete() { return !this.config || this.completed; }

  /** Update a non-interactable device whose state is supplied by another world simulation. */
  setExternalState(deviceId, value) {
    const device = this.devices.find(item => item.id === deviceId && item.external);
    if (!device || typeof value !== 'boolean') return false;
    if (this.states.get(deviceId) === value) return true;
    this.states.set(deviceId, value);
    this.#refreshCompletion(true);
    return true;
  }

  isBossVulnerable() { return !this.config?.bossWeakness || this.bossWindowMs > 0; }

  getProgress() {
    if (!this.config) return { solved: 0, total: 0 };
    const required = this.config.required ?? [];
    return { solved: required.filter(item => this.states.get(item.deviceId) === item.value).length, total: required.length };
  }

  update(dt, actors = []) {
    if (!this.config) return;
    this.bossWindowMs = Math.max(0, this.bossWindowMs - dt * 1000);
    for (const phase of this.config.phases ?? []) {
      const elapsed = this.phaseTimes.get(phase.id) ?? 0;
      this.phaseTimes.set(phase.id, (elapsed + dt * 1000) % phase.periodMs);
    }
    this.elapsedMs += dt * 1000;
    for (const item of this.devices) {
      item.revealMs = Math.max(0, item.revealMs - dt * 1000);
      item.pulseMs = Math.max(0, (item.pulseMs ?? 0) - dt * 1000);
    }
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
    this.#moveObjects(dt, actors);
    this.#applyCurrents(dt, actors);
    this.#updatePressurePlates(actors, dt);
    this.#refreshCompletion(true);
  }

  #position(item) { return this.objectPositions.get(item.id) ?? item.stops?.[this.states.get(item.id)] ?? { x: item.x, y: item.y }; }
  #visible(item) { return !item.hidden || item.revealMs > 0 || this.states.get(item.id) === true; }

  #phaseActive(id) {
    const phase = this.config?.phases?.find(item => item.id === id);
    return Boolean(phase && (this.phaseTimes.get(id) ?? 0) < phase.activeMs);
  }

  #conditionMet(condition) {
    if (!condition) return true;
    if (condition.phaseId) return this.#phaseActive(condition.phaseId) === (condition.active ?? true);
    return this.states.get(condition.deviceId) === condition.value;
  }

  #nearest(player) {
    let best = null, bestDistance = Infinity;
    for (const item of this.devices) {
      if (item.type === 'plate' || item.external || !this.#visible(item)) continue;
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
    if (item.pushable) {
      this.events?.emit?.('puzzle.hint', { puzzleId: this.config.id, message: 'Swim into the stone to push it.' });
      return;
    }
    const unmetRequirement = (item.requiresDevices ?? []).find(requirement =>
      this.states.get(requirement.deviceId) !== requirement.value
    );
    if (unmetRequirement) {
      this.events?.emit?.('puzzle.hint', {
        puzzleId: this.config.id,
        deviceId: item.id,
        requiredDeviceId: unmetRequirement.deviceId,
        message: item.blockedHint ?? 'Restore the connected mechanism first.'
      });
      return;
    }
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
    item.pulseMs = 1250;
    this.events?.emit?.('puzzle.deviceChanged', { puzzleId: this.config.id, deviceId: item.id, state: this.states.get(item.id) });
    this.#refreshCompletion(true);
  }

  #pulseSonar(player) {
    const range = this.config.sonarRange ?? 680;
    let revealed = 0;
    let bossWindowOpened = false;
    if (this.completed && this.config.bossWeakness) {
      this.bossWindowMs = this.config.bossWeakness.windowMs ?? 1800;
      bossWindowOpened = true;
      this.events?.emit?.('boss.weakpointExposed', { puzzleId: this.config.id, windowMs: this.bossWindowMs, label: this.config.bossWeakness.label ?? 'Weak point exposed' });
    }
    for (const item of this.devices) {
      if (!item.hidden || distance({ x: player.x, y: player.y, w: player.width, h: player.height }, this.#position(item)) > range) continue;
      item.revealMs = 4200;
      revealed += 1;
    }
    this.events?.emit?.('puzzle.sonar', { puzzleId: this.config.id, x: player.x + player.width / 2, y: player.y + player.height / 2, revealed, bossWindowOpened });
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

  #moveObjects(dt, actors) {
    for (const item of this.devices.filter(device => device.pushable)) {
      const position = this.objectPositions.get(item.id);
      const width = item.w ?? 48, height = item.h ?? 38;
      for (const actor of actors) {
        const player = actor.player;
        if (!player || Math.abs(player.vx) < 1 && Math.abs(player.vy) < 1) continue;
        const touching = player.x < position.x + width / 2 && player.x + player.width > position.x - width / 2 &&
          player.y < position.y + height / 2 && player.y + player.height > position.y - height / 2;
        if (!touching) continue;
        const bounds = item.bounds ?? { minX: item.x - 280, maxX: item.x + 420, minY: item.y - 100, maxY: item.y + 100 };
        position.x = Math.max(bounds.minX, Math.min(bounds.maxX, position.x + Math.max(-180, Math.min(180, player.vx * 0.55)) * dt));
        position.y = Math.max(bounds.minY, Math.min(bounds.maxY, position.y + Math.max(-150, Math.min(150, player.vy * 0.45)) * dt));
        this.#syncObjectState(item);
      }
    }
  }

  #syncObjectState(item) {
    if (!item.stops?.length) return;
    const position = this.objectPositions.get(item.id);
    let nearest = -1, best = item.snapRadius ?? 34;
    item.stops.forEach((stop, index) => {
      const d = Math.hypot(position.x - stop.x, position.y - stop.y);
      if (d <= best) { best = d; nearest = index; }
    });
    this.states.set(item.id, nearest);
  }

  #applyCurrents(dt, actors) {
    for (const current of this.config.currents ?? []) {
      if (!this.#conditionMet(current.when)) continue;
      for (const actor of actors) {
        const player = actor.player;
        if (!player) continue;
        const overlaps = player.x < current.x + current.w && player.x + player.width > current.x &&
          player.y < current.y + current.h && player.y + player.height > current.y;
        if (!overlaps) continue;
        player.vx = Math.max(-300, Math.min(300, player.vx + (current.vx ?? 0) * dt));
        player.vy = Math.max(-260, Math.min(260, player.vy + (current.vy ?? 0) * dt));
      }
      for (const item of this.devices.filter(device => device.pushable)) {
        const position = this.objectPositions.get(item.id), width = item.w ?? 48, height = item.h ?? 38;
        const overlaps = position.x + width / 2 > current.x && position.x - width / 2 < current.x + current.w &&
          position.y + height / 2 > current.y && position.y - height / 2 < current.y + current.h;
        if (!overlaps) continue;
        const bounds = item.bounds ?? { minX: item.x - 280, maxX: item.x + 420, minY: item.y - 100, maxY: item.y + 100 };
        position.x = Math.max(bounds.minX, Math.min(bounds.maxX, position.x + (current.vx ?? 0) * dt));
        position.y = Math.max(bounds.minY, Math.min(bounds.maxY, position.y + (current.vy ?? 0) * dt));
        this.#syncObjectState(item);
      }
    }
  }

  #updatePressurePlates(actors, dt) {
    for (const plate of this.devices.filter(item => item.type === 'plate')) {
      const platePosition = this.#position(plate), width = plate.w ?? 84, height = plate.h ?? 28;
      const left = platePosition.x - width / 2, top = platePosition.y - height / 2;
      const linkedIds = plate.linkedObjects ?? (plate.linkedObject ? [plate.linkedObject] : null);
      const acceptedTags = plate.acceptedTags ? new Set(plate.acceptedTags) : null;
      const occupants = [];
      if (plate.acceptPushable !== false) {
        for (const item of this.devices.filter(device => device.pushable)) {
          if (linkedIds && !linkedIds.includes(item.id)) continue;
          if (acceptedTags && !item.tags?.some(tag => acceptedTags.has(tag))) continue;
          const position = this.objectPositions.get(item.id), objectWidth = item.w ?? 48, objectHeight = item.h ?? 38;
          if (position.x + objectWidth / 2 > left && position.x - objectWidth / 2 < left + width &&
              position.y + objectHeight / 2 > top && position.y - objectHeight / 2 < top + height) occupants.push(`object:${item.id}`);
        }
      }
      if (plate.acceptPlayer) {
        actors.forEach(({ player, index = 0 }) => {
          if (player && player.x < left + width && player.x + player.width > left &&
              player.y < top + height && player.y + player.height > top) occupants.push(`player:${index}`);
        });
      }
      const requiredCount = plate.requiredCount ?? 1;
      const occupied = occupants.length >= requiredCount;
      const holdMs = plate.holdMs ?? 0;
      const elapsed = occupied ? Math.min(holdMs, (this.plateHoldTimes.get(plate.id) ?? 0) + dt * 1000) : 0;
      this.plateHoldTimes.set(plate.id, elapsed);
      this.plateOccupancy.set(plate.id, { count: occupants.length, required: requiredCount, elapsedMs: elapsed, holdMs });
      this.states.set(plate.id, occupied && elapsed >= holdMs);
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
    return { id: this.config.id, states: Object.fromEntries(this.states), objects: Object.fromEntries([...this.objectPositions].map(([id, position]) => [id, { ...position }])), phases: Object.fromEntries(this.phaseTimes), plateHoldTimes: Object.fromEntries(this.plateHoldTimes), sequenceProgress: this.sequenceProgress, completed: this.completed };
  }

  validateSnapshot(snapshot) {
    if (!this.config || !snapshot || snapshot.id !== this.config.id || !snapshot.states || typeof snapshot.states !== 'object' ||
        !Number.isInteger(snapshot.sequenceProgress) || snapshot.sequenceProgress < 0 ||
        snapshot.sequenceProgress > (this.config.sequence?.length ?? 0) || typeof snapshot.completed !== 'boolean') {
      throw new TypeError('Invalid saved puzzle state');
    }
    const expected = new Map(this.devices.map(item => [item.id, item]));
    const keys = Object.keys(snapshot.states);
    const missing = [...expected.keys()].filter(id => !Object.hasOwn(snapshot.states, id));
    if (keys.some(id => !expected.has(id) || !validState(expected.get(id), snapshot.states[id])) ||
        missing.some(id => !expected.get(id).external)) {
      throw new TypeError('Saved puzzle devices do not match the active level');
    }
    const phaseDefinitions = this.config.phases ?? [];
    const phaseKeys = Object.keys(snapshot.phases ?? {});
    if ((phaseDefinitions.length && (!snapshot.phases || typeof snapshot.phases !== 'object' || phaseKeys.length !== phaseDefinitions.length)) ||
        phaseDefinitions.some(phase => !Number.isFinite(snapshot.phases?.[phase.id]) || snapshot.phases[phase.id] < 0 || snapshot.phases[phase.id] >= phase.periodMs) ||
        (!phaseDefinitions.length && phaseKeys.length > 0)) throw new TypeError('Saved puzzle phases do not match the active level');
    const pushables = this.devices.filter(item => item.pushable);
    if (!snapshot.objects || typeof snapshot.objects !== 'object' || Object.keys(snapshot.objects).length !== pushables.length ||
        pushables.some(item => {
          const position = snapshot.objects[item.id], bounds = item.bounds ?? { minX: item.x - 280, maxX: item.x + 420, minY: item.y - 100, maxY: item.y + 100 };
          return !position || !Number.isFinite(position.x) || !Number.isFinite(position.y) || position.x < bounds.minX || position.x > bounds.maxX || position.y < bounds.minY || position.y > bounds.maxY;
        })) throw new TypeError('Saved movable puzzle objects do not match the active level');
    const plates = this.devices.filter(item => item.type === 'plate');
    const holdTimes = snapshot.plateHoldTimes;
    if (holdTimes != null && (typeof holdTimes !== 'object' || Array.isArray(holdTimes) ||
        Object.keys(holdTimes).length !== plates.length ||
        plates.some(plate => !Number.isFinite(holdTimes[plate.id]) || holdTimes[plate.id] < 0 || holdTimes[plate.id] > (plate.holdMs ?? 0)))) {
      throw new TypeError('Saved pressure plate timers do not match the active level');
    }
    if (holdTimes != null && plates.some(plate => snapshot.states[plate.id] === true && holdTimes[plate.id] < (plate.holdMs ?? 0))) {
      throw new TypeError('Saved pressure plate activation is inconsistent with its dwell timer');
    }
    const solved = (this.config.required ?? []).every(item => missing.includes(item.deviceId) || snapshot.states[item.deviceId] === item.value);
    if (snapshot.completed !== solved) throw new TypeError('Saved puzzle completion state is inconsistent');
    const order = this.config.sequence ?? [];
    if (order.some((id, index) => snapshot.states[id] !== (index < snapshot.sequenceProgress))) {
      throw new TypeError('Saved puzzle sequence state is inconsistent');
    }
    return true;
  }

  restore(snapshot) {
    this.validateSnapshot(snapshot);
    this.states = new Map(this.devices.map(item => [item.id, Object.hasOwn(snapshot.states, item.id) ? snapshot.states[item.id] : false]));
    this.objectPositions = new Map(Object.entries(snapshot.objects ?? {}).map(([id, position]) => [id, { ...position }]));
    this.phaseTimes = new Map((this.config.phases ?? []).map(phase => [phase.id, snapshot.phases?.[phase.id] ?? phase.offsetMs ?? 0]));
    this.plateHoldTimes = new Map(this.devices.filter(item => item.type === 'plate').map(plate => [plate.id, snapshot.plateHoldTimes?.[plate.id] ?? 0]));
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
      const active = this.#conditionMet(current.when);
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
    for (const phase of this.config.phases ?? []) {
      const active = this.#phaseActive(phase.id);
      const x = phase.x ?? 0, y = phase.y ?? 0;
      ctx.save(); ctx.globalAlpha = 0.92; ctx.fillStyle = active ? '#ffd78a' : '#9bb8c8';
      ctx.font = 'bold 12px system-ui, sans-serif'; ctx.textAlign = 'center';
      ctx.fillText(`${phase.label ?? phase.id}: ${active ? (phase.activeLabel ?? 'SURGE') : (phase.restLabel ?? 'LULL')}`, x, y);
      ctx.globalAlpha = 0.28; ctx.fillRect(x - 54, y + 7, 108, 4);
      ctx.globalAlpha = 0.9; ctx.fillRect(x - 54, y + 7, 108 * ((this.phaseTimes.get(phase.id) ?? 0) / phase.periodMs), 4);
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
    const livingReef = this.config.id === 'living-reef';
    if (livingReef) {
      const blooms = this.devices.filter(item => (this.config.required ?? []).some(required => required.deviceId === item.id));
      const points = [...blooms.map(item => this.#position(item)), ...(this.config.gateTarget ? [this.config.gateTarget] : [])];
      ctx.save();
      for (let index = 0; index < points.length - 1; index += 1) {
        const from = points[index], to = points[index + 1];
        const lit = index < blooms.length && this.states.get(blooms[index].id) === true;
        const dx = to.x - from.x;
        const control1 = { x: from.x + dx * 0.34, y: from.y - 62 };
        const control2 = { x: from.x + dx * 0.68, y: to.y - 62 };
        ctx.globalAlpha = lit ? 0.78 : 0.13;
        ctx.strokeStyle = lit ? '#8df4d5' : '#9bc9c1';
        ctx.lineWidth = lit ? 5 : 2;
        ctx.shadowColor = '#8df4d5';
        ctx.shadowBlur = lit ? 15 : 0;
        ctx.beginPath();
        ctx.moveTo(from.x, from.y);
        ctx.bezierCurveTo(control1.x, control1.y, control2.x, control2.y, to.x, to.y);
        ctx.stroke();
        if (lit) {
          const progress = (this.elapsedMs % 1500) / 1500;
          for (let dot = 0; dot < 3; dot += 1) {
            const t = (progress + dot / 3) % 1;
            const inverse = 1 - t;
            const x = inverse ** 3 * from.x + 3 * inverse ** 2 * t * control1.x +
              3 * inverse * t ** 2 * control2.x + t ** 3 * to.x;
            const y = inverse ** 3 * from.y + 3 * inverse ** 2 * t * control1.y +
              3 * inverse * t ** 2 * control2.y + t ** 3 * to.y;
            ctx.globalAlpha = 0.95;
            ctx.fillStyle = '#d8fff1';
            ctx.beginPath(); ctx.arc(x, y, 4, 0, Math.PI * 2); ctx.fill();
          }
        }
      }
      ctx.restore();
    }

    for (const item of this.devices) {
      if (!this.#visible(item)) continue;
      const state = this.states.get(item.id), position = this.#position(item);
      const active = state === true || (typeof state === 'number' && state === (item.target ?? 1));
      const sequenceIndex = this.config.sequence?.indexOf(item.id) ?? -1;
      const waitingForSequence = sequenceIndex >= 0 && sequenceIndex === this.sequenceProgress && !active;
      const color = active ? '#8df4c7' : '#f5c879';
      const pulse = Math.min(1, (item.pulseMs ?? 0) / 1250);
      ctx.save(); ctx.translate(position.x, position.y);
      ctx.globalAlpha = item.hidden ? Math.min(1, item.revealMs / 700) : 1;
      if (waitingForSequence) {
        ctx.save();
        ctx.globalAlpha = 0.72;
        ctx.strokeStyle = '#fff4a8';
        ctx.lineWidth = 3;
        ctx.beginPath(); ctx.arc(0, 0, 29 + Math.sin(this.elapsedMs / 180) * 3, 0, Math.PI * 2); ctx.stroke();
        ctx.restore();
      }
      if (livingReef) {
        ctx.strokeStyle = active ? '#75e9bd' : '#c9a76e';
        ctx.lineWidth = 5;
        ctx.beginPath(); ctx.moveTo(0, 27); ctx.quadraticCurveTo(-5, 14, 0, 7); ctx.stroke();
        for (let petal = 0; petal < 5; petal += 1) {
          const angle = petal * Math.PI * 2 / 5 - Math.PI / 2 + Math.sin(this.elapsedMs / 500 + petal) * 0.035;
          const spread = active ? 17 : 7;
          const radius = active ? 8 : 5;
          const x = Math.cos(angle) * spread, y = Math.sin(angle) * spread;
          ctx.fillStyle = active ? '#8df4c7' : '#f5c879';
          ctx.strokeStyle = active ? '#d5fff0' : '#ffe0a6';
          ctx.lineWidth = 2;
          ctx.beginPath(); ctx.arc(x, y, radius, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
        }
        ctx.fillStyle = active ? '#effff7' : '#fff1cc';
        ctx.beginPath(); ctx.arc(0, 0, active ? 8 : 6, 0, Math.PI * 2); ctx.fill();
      } else if (this.config.id === 'heart-of-the-reef') {
        ctx.shadowColor = color; ctx.shadowBlur = active ? 24 : 9;
        ctx.fillStyle = active ? '#ff8aaf' : '#8b789d';
        ctx.strokeStyle = active ? '#ffe4ee' : '#d4c6df';
        ctx.lineWidth = 3;
        ctx.font = 'bold 32px system-ui, sans-serif'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
        ctx.fillText('♥', 0, 1); ctx.strokeText('♥', 0, 1);
      } else {
        ctx.shadowColor = color; ctx.shadowBlur = active ? 16 : 7;
        ctx.fillStyle = active ? 'rgba(75,220,165,.28)' : 'rgba(245,200,121,.2)';
        ctx.strokeStyle = color; ctx.lineWidth = 3; ctx.beginPath();
        if (item.type === 'rotate') ctx.rect(-17, -17, 34, 34);
        else if (item.type === 'move') ctx.rect(-19, -13, 38, 26);
        else if (item.type === 'plate') ctx.rect(-(item.w ?? 84) / 2, -(item.h ?? 28) / 2, item.w ?? 84, item.h ?? 28);
        else ctx.arc(0, 0, 19, 0, Math.PI * 2);
        ctx.fill(); ctx.stroke();
      }
      if (pulse > 0) {
        ctx.save();
        ctx.globalAlpha = pulse * 0.9;
        ctx.strokeStyle = livingReef ? '#e5fff4' : color;
        ctx.lineWidth = 4;
        ctx.shadowColor = livingReef ? '#a4ffdf' : color;
        ctx.shadowBlur = 18;
        ctx.beginPath(); ctx.arc(0, 0, 23 + (1 - pulse) * 54, 0, Math.PI * 2); ctx.stroke();
        ctx.restore();
      }
      ctx.shadowBlur = 0;
      ctx.fillStyle = color; ctx.font = 'bold 12px system-ui, sans-serif'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      const occupancy = this.plateOccupancy.get(item.id);
      const glyph = item.type === 'plate' && occupancy ? `${Math.min(occupancy.count, 9)}/${occupancy.required}` :
        sequenceIndex >= 0 ? (active ? '✓' : String(sequenceIndex + 1)) :
        item.type === 'rotate' || item.type === 'move' ? String(state + 1) : active ? '✓' : '○';
      if (!livingReef && this.config.id !== 'heart-of-the-reef') ctx.fillText(glyph, 0, 1);
      ctx.fillStyle = '#f2fbff'; ctx.font = '11px system-ui, sans-serif';
      const hasCustomIcon = ['living-reef', 'anemone-gardens', 'heart-of-the-reef'].includes(this.config.id);
      ctx.fillText(item.label, 0, hasCustomIcon ? -48 : -31);
      ctx.restore();
    }
    if (!this.completed && this.nearby && this.#visible(this.nearby)) {
      const position = this.#position(this.nearby);
      ctx.save(); ctx.fillStyle = '#f5fbff'; ctx.font = 'bold 13px system-ui, sans-serif'; ctx.textAlign = 'center';
      ctx.fillText(this.nearby.pushable ? 'SWIM TO PUSH' : 'E  INTERACT', position.x, position.y - 52); ctx.restore();
    }
  }
}

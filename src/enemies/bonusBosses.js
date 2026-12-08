/**
 * Echo guardians (bonus levels 1-7): each has its own fight rule instead of a stronger copy of its
 * campaign boss. A rule owns three things: what the boss does (update), whether and how much a
 * player shot hurts it (hit) and how the rule is shown on screen (render).
 *
 *   tide-cycle     Crown of Tides      sealed during FLOOD (tidal walls with a gap), cracked open during EBB
 *   echo-recall    Echo Titan          replays where you WERE; it is only vulnerable while it rings
 *   void-veil      Void Crown          invisible hunter; sonar reveals and stuns it
 *   thorn-regrowth Thorn Sovereign     seedpods shield and heal it until you sever them
 *   mirror-ward    Whiteout            a mirror ward reflects shots; only the flank is open
 *   pressure-wake  Pressure King       dash lays mines that detonate as vertical pressure columns
 *   rune-sequence  Ragnarok Jotunn     memorize and shoot the runes in order to expose the heart
 *
 * All state lives in plain JSON (boss.bonus) so encounters still save and restore. Rules never call the
 * event bus; they use the callbacks in `api`:
 *   fireProjectile(x, y, vx, vy, opts)   playerBounds {x,y,w,h}   rng()   arena {x,y,w,h}
 *   playerProjectiles[]  (optional)      windowOpen (optional: sonar weak-point window is open)
 */
const TAU = Math.PI * 2;
const clamp = (v, lo, hi) => Math.max(lo, Math.min(hi, v));
const between = (api, lo, hi) => lo + (api.rng ? api.rng() : Math.random()) * (hi - lo);
const angleGap = (a, b) => Math.abs(Math.atan2(Math.sin(a - b), Math.cos(a - b)));
const band = arena => ({ top: 96, bottom: arena.y - 28 });
const centre = boss => ({ x: boss.x + boss.w / 2, y: boss.y + boss.h / 2 });
const player = api => {
  const b = api.playerBounds;
  return { x: b.x + b.w / 2, y: b.y + b.h / 2 };
};
const enemyShot = (boss, extra = {}) => ({
  owner: 'enemy', damage: boss.def.projectile.damage, color: boss.def.projectile.color,
  gravity: 0, radius: 6, ttl: 5, ...extra
});
function fireRing(boss, api, x, y, count, speed, extra = {}, offset = 0) {
  for (let i = 0; i < count; i++) {
    const a = offset + TAU * i / count;
    api.fireProjectile(x, y, Math.cos(a) * speed, Math.sin(a) * speed, enemyShot(boss, extra));
  }
}
function fireAt(boss, api, x, y, tx, ty, speed, extra = {}) {
  const a = Math.atan2(ty - y, tx - x);
  api.fireProjectile(x, y, Math.cos(a) * speed, Math.sin(a) * speed, enemyShot(boss, extra));
}
/** Player shots that touch a boss-owned target. Targets lose hp unless `damage` is false. */
function consumeHits(targets, projectiles = [], damage = true) {
  const hits = [];
  for (const shot of projectiles) {
    if (shot.consumed) continue;
    const index = targets.findIndex(t => Math.hypot(shot.x - t.x, shot.y - t.y) <= t.r + (shot.radius ?? 4));
    if (index < 0) continue;
    shot.consumed = true;
    if (damage) targets[index].hp -= shot.damage ?? 1;
    hits.push({ target: targets[index], index });
  }
  return hits;
}
function caption(g, boss, text, color) {
  g.save(); g.globalAlpha = 1; g.fillStyle = color ?? boss.def.accent;
  g.font = 'bold 12px system-ui, sans-serif'; g.textAlign = 'center';
  g.fillText(text, boss.x + boss.w / 2, boss.y - 22); g.restore();
}
function ring(g, x, y, r, color, width = 2, alpha = 0.6) {
  g.save(); g.globalAlpha = alpha; g.strokeStyle = color; g.lineWidth = width;
  g.beginPath(); g.arc(x, y, r, 0, TAU); g.stroke(); g.restore();
}

const RULES = {
  // ---- 1. Crown of Tides -------------------------------------------------------------------
  'tide-cycle': {
    modes: ['flood', 'ebb'],
    init: () => ({ t: 0, mode: 'flood', timer: 5.5, wave: 1.1, side: 1, lob: 1, targets: [] }),
    update(boss, dt, api) {
      const s = boss.bonus, p2 = boss.phase === 2, { arena } = boss, { top, bottom } = band(arena);
      s.t += dt; s.timer -= dt;
      for (const { target } of consumeHits(s.targets, api.playerProjectiles)) if (target.kind === 'pearl') s.timer += 1.5;
      s.targets = s.targets.filter(t => t.hp > 0);
      if (s.mode === 'flood') {
        s.wave -= dt;
        if (s.wave <= 0) {
          s.wave = p2 ? 1.5 : 1.9;
          const fromLeft = s.side > 0, speed = 260, gap = between(api, top + 70, bottom - 70);
          for (let y = top; y <= bottom; y += 34) {
            if (Math.abs(y - gap) < 60) continue;
            api.fireProjectile(fromLeft ? arena.x - 20 : arena.x + arena.w + 20, y, (fromLeft ? 1 : -1) * speed, 0,
              enemyShot(boss, { radius: 7, ttl: arena.w / speed + 1.5 }));
          }
          s.side *= -1;
        }
        if (s.timer <= 0) {
          s.mode = 'ebb'; s.timer = 6; s.lob = 0.7;
          if (p2) for (let i = 0; i < 2; i++) s.targets.push({ kind: 'pearl', x: Math.round(between(api, arena.x + 120, arena.x + arena.w - 120)), y: Math.round(between(api, top + 40, bottom - 40)), r: 16, hp: 1 });
        }
      } else {
        s.lob -= dt;
        if (s.lob <= 0) {
          s.lob = 1.8;
          const c = centre(boss), pl = player(api);
          for (let i = -1; i <= 1; i += 2) api.fireProjectile(c.x, boss.y, (pl.x - c.x) * 0.5 + i * 40, -Math.abs(pl.y - c.y) * 0.4 - 120, enemyShot(boss, { gravity: 700, radius: 7, ttl: 6 }));
        }
        if (s.timer <= 0) { s.mode = 'flood'; s.timer = 5.5; s.wave = 1; s.targets = []; }
      }
    },
    hit: (boss, proj) => ({ damage: boss.bonus.mode === 'ebb' ? (proj.damage ?? 1) * 1.5 : 0 }),
    render(g, boss, s) {
      if (s.mode === 'flood') ring(g, boss.x + boss.w / 2, boss.y + boss.h / 2, Math.max(boss.w, boss.h) * 0.62, '#9fe9ff', 4, 0.7);
      for (const t of s.targets) { g.save(); g.fillStyle = '#fff4d6'; g.strokeStyle = boss.def.accent; g.lineWidth = 3; g.beginPath(); g.arc(t.x, t.y, t.r, 0, TAU); g.fill(); g.stroke(); g.restore(); }
      caption(g, boss, s.mode === 'flood' ? 'FLOOD · SHELL SEALED · DODGE THE GAP' : 'EBB · CRACK THE PEARL', s.mode === 'flood' ? '#9fe9ff' : '#ffe39a');
    }
  },

  // ---- 2. Echo Titan -------------------------------------------------------------------------
  'echo-recall': {
    modes: ['guard', 'recall', 'ring'],
    init: () => ({ t: 0, mode: 'guard', timer: 1.8, sample: 0, history: [], markers: [], hold: false }),
    update(boss, dt, api) {
      const s = boss.bonus, p2 = boss.phase === 2, c = centre(boss), pl = player(api);
      s.t += dt; s.sample -= dt;
      if (s.sample <= 0) { s.sample = 0.2; s.history.push({ x: Math.round(pl.x), y: Math.round(pl.y) }); if (s.history.length > 40) s.history.shift(); }
      for (const m of s.markers) {
        if (m.done || s.t < m.fireAt) continue;
        m.done = true;
        for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) api.fireProjectile(m.x, m.y, dx * 170, dy * 170, enemyShot(boss, { ttl: 1.1 }));
        fireAt(boss, api, c.x, c.y, m.x, m.y, 330, { ttl: 3 });
        s.lastFire = s.t;
      }
      if (s.mode === 'guard') {
        s.timer -= dt;
        if (s.timer <= 0) {
          const ages = p2 ? [1.4, 2.2, 3.0, 4.2, 5.0] : [1.6, 2.4, 3.2];
          s.markers = ages.map((age, i) => {
            const sample = s.history[Math.max(0, s.history.length - 1 - Math.round(age / 0.2))] ?? { x: pl.x, y: pl.y };
            return { x: sample.x, y: sample.y, born: s.t, fireAt: s.t + 0.75 + i * 0.28, done: false };
          });
          s.mode = 'recall'; s.lastFire = s.t;
        }
      } else if (s.mode === 'recall') {
        if (s.markers.length && s.markers.every(m => m.done) && s.t - s.lastFire > 0.6) { s.mode = 'ring'; s.timer = 2.6; s.markers = []; s.hold = true; }
      } else {
        s.timer -= dt;
        if (s.timer <= 0) { s.mode = 'guard'; s.timer = p2 ? 1.4 : 1.9; s.hold = false; }
      }
    },
    hit: (boss, proj) => ({ damage: boss.bonus.mode === 'ring' ? (proj.damage ?? 1) : 0 }),
    render(g, boss, s) {
      for (const m of s.markers) {
        if (m.done) continue;
        const f = clamp((s.t - m.born) / (m.fireAt - m.born), 0, 1);
        ring(g, m.x, m.y, 22, boss.def.accent, 2, 0.35);
        g.save(); g.globalAlpha = 0.85; g.strokeStyle = '#fff'; g.lineWidth = 3; g.beginPath(); g.arc(m.x, m.y, 22, -Math.PI / 2, -Math.PI / 2 + TAU * f); g.stroke(); g.restore();
      }
      if (s.mode === 'ring') ring(g, boss.x + boss.w / 2, boss.y + boss.h / 2, Math.max(boss.w, boss.h) * (0.6 + 0.08 * Math.sin(s.t * 14)), '#fff4c4', 4, 0.8);
      caption(g, boss, s.mode === 'ring' ? 'RINGING · STRIKE NOW' : s.mode === 'recall' ? 'RECALL · LEAVE YOUR OLD SPOTS' : 'RESONANCE BARRIER', s.mode === 'ring' ? '#fff4c4' : null);
    }
  },

  // ---- 3. Void Crown ---------------------------------------------------------------------------
  'void-veil': {
    modes: ['hidden', 'revealed'],
    init: () => ({ t: 0, mode: 'hidden', veil: 1, alpha: 0.07, pulse: 1.6, tp: 2.5, wasOpen: false, decoy: null, hold: false }),
    update(boss, dt, api) {
      const s = boss.bonus, p2 = boss.phase === 2, { arena } = boss, open = api.windowOpen === true;
      s.t += dt; s.hold = open; s.mode = open ? 'revealed' : 'hidden';
      const target = open ? 0 : 1, rate = open ? 7 : 1.6;
      s.veil = clamp(s.veil + Math.sign(target - s.veil) * rate * dt, 0, 1);
      if (Math.abs(target - s.veil) < rate * dt) s.veil = target;
      s.alpha = 1 - 0.93 * s.veil;
      const teleport = () => {
        const { top } = band(arena);
        boss.x = between(api, arena.x + 16, arena.x + arena.w - boss.w - 16);
        boss.y = between(api, top, Math.max(top, arena.y - boss.h - 4));
        s.tp = p2 ? 2.2 : 3.2;
        s.decoy = p2 ? { x: Math.round(2 * arena.x + arena.w - (boss.x + boss.w / 2)), y: Math.round(boss.y + boss.h / 2) } : null;
      };
      if (open) { s.wasOpen = true; s.decoy = null; return; }
      if (s.wasOpen) { s.wasOpen = false; teleport(); s.pulse = Math.max(s.pulse, 1); }
      s.tp -= dt;
      if (s.tp <= 0) teleport();
      if (p2 && !s.decoy) teleport();
      s.pulse -= dt;
      if (s.pulse <= 0) {
        s.pulse = p2 ? 1.5 : 2.2;
        const c = centre(boss);
        fireRing(boss, api, c.x, c.y, 12, boss.def.projectile.speed * 0.82);
        if (s.decoy) fireRing(boss, api, s.decoy.x, s.decoy.y, 12, boss.def.projectile.speed * 0.82, {}, 0.26);
      }
    },
    hit: (boss, proj, api) => ({ damage: api.windowOpen === true ? (proj.damage ?? 1) : 0 }),
    render(g, boss, s) {
      if (s.mode === 'revealed') { caption(g, boss, 'REVEALED · STRIKE', '#f6c6ff'); return; }
      if (s.pulse < 0.45) {
        const r = 20 + s.pulse * 90;
        const c = centre(boss);
        ring(g, c.x, c.y, r, boss.def.accent, 3, 0.7);
        if (s.decoy) ring(g, s.decoy.x, s.decoy.y, r, boss.def.accent, 3, 0.7);
      }
    }
  },

  // ---- 4. Thorn Sovereign --------------------------------------------------------------------------
  'thorn-regrowth': {
    modes: ['guarded', 'exposed'],
    init: () => ({ t: 0, mode: 'guarded', pods: [], cd: 1.5, ring: 1.2 }),
    update(boss, dt, api) {
      const s = boss.bonus, p2 = boss.phase === 2, { arena } = boss, { bottom } = band(arena), bloom = p2 ? 5.5 : 7;
      s.t += dt;
      consumeHits(s.pods, api.playerProjectiles);
      s.pods = s.pods.filter(pod => pod.hp > 0);
      for (const pod of s.pods) {
        pod.age += dt;
        if (pod.age >= bloom) {
          pod.hp = 0;
          fireRing(boss, api, pod.x, pod.y, 8, 230, { radius: 5 });
          if (!boss.defeated) boss.health = Math.min(boss.maxHealth, boss.health + boss.maxHealth * 0.03);
        } else if (p2) {
          pod.fire -= dt;
          if (pod.fire <= 0) { pod.fire = 2.4; const pl = player(api); fireAt(boss, api, pod.x, pod.y, pl.x, pl.y, 240, { radius: 5 }); }
        }
      }
      s.pods = s.pods.filter(pod => pod.hp > 0);
      if (!s.pods.length) {
        s.cd -= dt;
        if (s.cd <= 0) {
          const count = p2 ? 4 : 3;
          for (let i = 0; i < count; i++) s.pods.push({ x: Math.round(arena.x + arena.w * (i + 1) / (count + 1) + between(api, -40, 40)), y: Math.round(bottom - 6), r: 20, hp: 2, age: 0, fire: 1.5 + i * 0.4 });
          s.cd = 4.5;
        }
      }
      s.mode = s.pods.length ? 'guarded' : 'exposed';
      s.ring -= dt;
      if (s.ring <= 0) { s.ring = boss.def.attackInterval * (p2 ? 0.65 : 1) * 1.4; const c = centre(boss); fireRing(boss, api, c.x, c.y, 10, boss.def.projectile.speed); }
    },
    hit: (boss, proj) => ({ damage: boss.bonus.pods.length ? 0 : (proj.damage ?? 1) }),
    render(g, boss, s) {
      const bloom = boss.phase === 2 ? 5.5 : 7;
      for (const pod of s.pods) {
        g.save(); g.fillStyle = '#5fbf62'; g.strokeStyle = '#d9ffb0'; g.lineWidth = 3;
        g.beginPath(); g.arc(pod.x, pod.y, pod.r, 0, TAU); g.fill(); g.stroke();
        g.globalAlpha = 0.9; g.strokeStyle = '#ffd36b'; g.beginPath(); g.arc(pod.x, pod.y, pod.r + 6, -Math.PI / 2, -Math.PI / 2 + TAU * clamp(pod.age / bloom, 0, 1)); g.stroke(); g.restore();
      }
      caption(g, boss, s.pods.length ? `SEEDPODS ${s.pods.length} · SEVER THEM BEFORE THEY BLOOM` : 'ROOTS SEVERED · STRIKE', s.pods.length ? '#d9ffb0' : '#fff2a6');
    }
  },

  // ---- 5. Whiteout ---------------------------------------------------------------------------------
  'mirror-ward': {
    modes: ['ward'],
    init: () => ({ t: 0, mode: 'ward', angle: -Math.PI / 2, target: -Math.PI / 2, step: 2.6, atk: 1.8, flash: 0 }),
    update(boss, dt, api) {
      const s = boss.bonus, p2 = boss.phase === 2, c = centre(boss), pl = player(api);
      s.t += dt; s.flash = Math.max(0, s.flash - dt);
      let rate = 3;
      if (p2) { s.target = Math.atan2(pl.y - c.y, pl.x - c.x); rate = 1.1; }
      else { s.step -= dt; if (s.step <= 0) { s.step = 2.6; s.target += Math.PI / 2; } }
      const diff = Math.atan2(Math.sin(s.target - s.angle), Math.cos(s.target - s.angle));
      s.angle += clamp(diff, -rate * dt, rate * dt);
      s.atk -= dt;
      if (s.atk <= 0) {
        s.atk = boss.def.attackInterval * (p2 ? 0.65 : 1);
        const base = Math.atan2(pl.y - c.y, pl.x - c.x);
        for (let i = -3; i <= 3; i++) { const a = base + i * 0.12; api.fireProjectile(c.x, c.y, Math.cos(a) * boss.def.projectile.speed, Math.sin(a) * boss.def.projectile.speed, enemyShot(boss)); }
      }
    },
    hit(boss, proj, api) {
      const s = boss.bonus, c = centre(boss);
      const moving = Number.isFinite(proj.vx) && Number.isFinite(proj.vy) && (proj.vx || proj.vy);
      const from = moving ? Math.atan2(-proj.vy, -proj.vx) : Math.atan2(proj.y - c.y, proj.x - c.x);
      if (angleGap(from, s.angle) <= Math.PI / 3) {
        s.flash = 0.25;
        if (api.fireProjectile && api.playerBounds) { const pl = player(api); fireAt(boss, api, proj.x, proj.y, pl.x, pl.y, 320, { radius: 5 }); }
        return { damage: 0, reflected: true };
      }
      return { damage: (proj.damage ?? 1) * 1.25 };
    },
    render(g, boss, s) {
      const c = centre(boss), r = Math.max(boss.w, boss.h) * 0.78;
      g.save(); g.globalAlpha = 0.65 + (s.flash > 0 ? 0.35 : 0); g.strokeStyle = s.flash > 0 ? '#ffffff' : '#bff3ff'; g.lineWidth = 9; g.lineCap = 'round';
      g.beginPath(); g.arc(c.x, c.y, r, s.angle - Math.PI / 3, s.angle + Math.PI / 3); g.stroke(); g.restore();
      caption(g, boss, 'MIRROR WARD · HIT THE FLANK', '#e8fbff');
    }
  },

  // ---- 6. Pressure King ----------------------------------------------------------------------------
  'pressure-wake': {
    modes: ['cruise', 'telegraph', 'dash', 'wake', 'spent'],
    init: () => ({ t: 0, mode: 'cruise', timer: 2.4, mines: [], order: [], det: 0, detT: 0, drop: 0, dir: 1, bolt: 1.2, hold: false }),
    update(boss, dt, api) {
      const s = boss.bonus, p2 = boss.phase === 2, { arena } = boss, c = centre(boss);
      s.t += dt;
      if (s.mode === 'cruise') {
        s.timer -= dt; s.bolt -= dt;
        if (s.bolt <= 0) { s.bolt = 1.5; const pl = player(api); fireAt(boss, api, c.x, c.y, pl.x, pl.y, boss.def.projectile.speed * 0.75); }
        if (s.timer <= 0) { s.mode = 'telegraph'; s.timer = 0.7; s.dir = c.x < arena.x + arena.w / 2 ? 1 : -1; boss.dashState = { phase: 'telegraph', timer: 0.7 }; }
      } else if (s.mode === 'telegraph') {
        s.timer -= dt;
        if (s.timer <= 0) {
          // Dash to the far wall only; the timer matches the real travel so mines never pile up at the wall.
          const speed = 520, distance = s.dir > 0 ? arena.x + arena.w - 8 - (boss.x + boss.w) : boss.x - (arena.x + 8);
          boss.vx = s.dir * speed; boss.dashState = { phase: 'dashing', timer: Math.max(0.5, distance / speed) }; s.mode = 'dash'; s.drop = 0; s.mines = [];
        }
      } else if (s.mode === 'dash') {
        s.drop -= dt;
        if (s.drop <= 0 && s.mines.length < 20) { s.drop = 0.2; s.mines.push({ x: Math.round(c.x), y: Math.round(c.y) }); }
        if (!boss.dashState) {
          const n = s.mines.length;
          s.order = p2 ? Array.from({ length: n }, (_, i) => i % 2 === 0 ? i / 2 : n - 1 - (i - 1) / 2) : Array.from({ length: n }, (_, i) => i);
          s.det = 0; s.detT = 0.4; s.mode = 'wake';
        }
      } else if (s.mode === 'wake') {
        s.detT -= dt;
        while (s.detT <= 0 && s.det < s.order.length) {
          const mine = s.mines[s.order[s.det]];
          if (mine) { api.fireProjectile(mine.x, mine.y, 0, -260, enemyShot(boss, { radius: 7, ttl: 1.6 })); api.fireProjectile(mine.x, mine.y, 0, 260, enemyShot(boss, { radius: 7, ttl: 1.6 })); mine.gone = true; }
          s.det += 1; s.detT += 0.14;
        }
        if (s.det >= s.order.length) { s.mode = 'spent'; s.timer = 2.8; s.mines = []; s.hold = true; }
      } else {
        s.timer -= dt;
        if (s.timer <= 0) { s.mode = 'cruise'; s.timer = p2 ? 1.6 : 2.2; s.hold = false; }
      }
    },
    hit: (boss, proj) => ({ damage: boss.bonus.mode === 'spent' ? (proj.damage ?? 1) * 1.4 : 0 }),
    render(g, boss, s) {
      const bottom = band(boss.arena).bottom;
      for (const mine of s.mines) {
        if (mine.gone) continue;
        g.save(); g.setLineDash([4, 8]); ring(g, mine.x, mine.y, 11 + 2 * Math.sin(s.t * 10), boss.def.accent, 3, 0.9);
        g.globalAlpha = 0.28; g.strokeStyle = boss.def.accent; g.lineWidth = 2; g.beginPath(); g.moveTo(mine.x, 96); g.lineTo(mine.x, bottom + 20); g.stroke(); g.restore();
      }
      caption(g, boss, s.mode === 'spent' ? 'EXHAUSTED · STRIKE' : s.mode === 'wake' ? 'PRESSURE COLUMNS · FIND THE GAPS' : 'PRESSURE ARMOUR', s.mode === 'spent' ? '#aefcf4' : null);
    }
  },

  // ---- 7. Ragnarok Jotunn --------------------------------------------------------------------------
  'rune-sequence': {
    modes: ['show', 'input', 'broken', 'open'],
    init: arena => {
      const { top, bottom } = band(arena);
      const spots = [[0.18, bottom - 90], [0.5, top + 70], [0.82, (top + bottom) / 2]];
      return { t: 0, mode: 'show', timer: 0, seq: [], prog: 0, runes: spots.map(([fx, y]) => ({ x: Math.round(arena.x + arena.w * fx), y: Math.round(y), r: 20, hp: 1, flash: 0 })), atk: 2.2, hold: false, fresh: true };
    },
    update(boss, dt, api) {
      const s = boss.bonus, p2 = boss.phase === 2, c = centre(boss), pl = player(api);
      s.t += dt;
      for (const rune of s.runes) rune.flash = Math.max(0, rune.flash - dt);
      const newSequence = () => {
        const length = p2 ? 4 : 3, seq = [];
        if (p2) { // never repeat a rune back to back; pick from the other two so a fixed rng cannot loop forever
          while (seq.length < length) seq.push(seq.length ? (seq[seq.length - 1] + 1 + Math.floor(between(api, 0, 2)) % 2) % 3 : Math.floor(between(api, 0, 3)) % 3);
        }
        else { const pool = [0, 1, 2]; while (pool.length) seq.push(pool.splice(Math.floor(between(api, 0, pool.length)) % pool.length, 1)[0]); }
        s.seq = seq; s.prog = 0; s.mode = 'show'; s.timer = 0; s.hold = false;
      };
      if (s.fresh || !s.seq.length) { s.fresh = false; newSequence(); }
      if (s.mode !== 'open') {
        s.atk -= dt;
        if (s.atk <= 0) { s.atk = boss.def.attackInterval * (p2 ? 0.65 : 1) * 1.3; const base = Math.atan2(pl.y - c.y, pl.x - c.x); for (let i = -3; i <= 3; i++) { const a = base + i * 0.1; api.fireProjectile(c.x, c.y, Math.cos(a) * boss.def.projectile.speed * 0.85, Math.sin(a) * boss.def.projectile.speed * 0.85, enemyShot(boss)); } }
      }
      if (s.mode === 'show') {
        s.timer += dt;
        if (s.timer >= s.seq.length * 0.8) { s.mode = 'input'; s.timer = p2 ? 7 : 8; }
      } else if (s.mode === 'input') {
        s.timer -= dt;
        for (const { index } of consumeHits(s.runes, api.playerProjectiles, false)) {
          if (s.mode !== 'input') break;
          if (index === s.seq[s.prog]) { s.runes[index].flash = 0.4; s.prog += 1; }
          else { s.mode = 'broken'; s.timer = 1.4; fireRing(boss, api, c.x, c.y, 12, boss.def.projectile.speed * 0.8); }
        }
        if (s.mode === 'input' && s.prog >= s.seq.length) { s.mode = 'open'; s.timer = 4.5; s.hold = true; }
        else if (s.mode === 'input' && s.timer <= 0) { s.mode = 'broken'; s.timer = 1.4; }
      } else {
        s.timer -= dt;
        if (s.timer <= 0) newSequence();
      }
    },
    hit: (boss, proj) => ({ damage: boss.bonus.mode === 'open' ? (proj.damage ?? 1) * 2 : 0 }),
    render(g, boss, s) {
      const lit = s.mode === 'show' ? s.seq[Math.floor(s.timer / 0.8)] : -1;
      s.runes.forEach((rune, i) => {
        const on = lit === i || rune.flash > 0 || s.mode === 'open';
        g.save(); g.translate(rune.x, rune.y); g.fillStyle = on ? '#fff2ff' : 'rgba(40,26,64,.75)'; g.strokeStyle = boss.def.accent; g.lineWidth = 3;
        g.shadowColor = boss.def.accent; g.shadowBlur = on ? 22 : 4;
        g.beginPath(); g.moveTo(0, -rune.r); g.lineTo(rune.r, 0); g.lineTo(0, rune.r); g.lineTo(-rune.r, 0); g.closePath(); g.fill(); g.stroke();
        g.fillStyle = on ? '#3a2150' : boss.def.accent;
        for (let pip = 0; pip <= i; pip++) { g.beginPath(); g.arc((pip - i / 2) * 8, 0, 2.6, 0, TAU); g.fill(); }
        g.restore();
      });
      caption(g, boss, s.mode === 'show' ? 'WATCH THE RUNES' : s.mode === 'input' ? `STRIKE THE RUNES IN ORDER ${s.prog}/${s.seq.length}` : s.mode === 'open' ? 'HEART EXPOSED · STRIKE' : 'THE SEAL HOLDS', s.mode === 'open' ? '#ffffff' : null);
    }
  }
};

export const BONUS_RULES = Object.freeze(Object.keys(RULES));
export const isBonusRule = rule => Object.hasOwn(RULES, rule);

export function createBonusState(rule, arena) {
  if (!isBonusRule(rule)) throw new Error(`Unknown bonus boss rule "${rule}"`);
  return RULES[rule].init(arena);
}
export function updateBonusBoss(boss, dt, api) {
  RULES[boss.def.bonusRule].update(boss, dt, api);
}
/** What a player shot does to a bonus boss: { damage, reflected? }. Damage 0 means the boss is shielded. */
export function resolveBonusHit(boss, proj, api = {}) {
  return RULES[boss.def.bonusRule].hit(boss, proj, api);
}
export function renderBonusBoss(g, boss) {
  const rule = RULES[boss.def?.bonusRule];
  if (!rule?.render || !boss.bonus || boss.defeated) return;
  g.save(); g.globalAlpha = 1; rule.render(g, boss, boss.bonus); g.restore();
}

/** Save-state guard: plain JSON only, bounded in size, with a known mode. */
export function validateBonusState(boss, state) {
  const rule = RULES[boss.def?.bonusRule ?? BONUS_RULE_FOR[boss.id]];
  const safe = (value, depth) => {
    if (value === null || typeof value === 'boolean') return true;
    if (typeof value === 'number') return Number.isFinite(value);
    if (typeof value === 'string') return value.length <= 40;
    if (depth > 3) return false;
    if (Array.isArray(value)) return value.length <= 64 && value.every(item => safe(item, depth + 1));
    if (typeof value === 'object') { const keys = Object.keys(value); return keys.length <= 24 && keys.every(key => safe(value[key], depth + 1)); }
    return false;
  };
  return Boolean(rule) && state !== null && typeof state === 'object' && !Array.isArray(state) && safe(state, 0) &&
    (state.mode === undefined || rule.modes.includes(state.mode));
}
const BONUS_RULE_FOR = Object.freeze({
  'coral-warden-ascendant': 'tide-cycle', 'ruin-colossus-echo': 'echo-recall', 'abyss-emperor-void': 'void-veil',
  'kelp-guardian-thorn': 'thorn-regrowth', 'ice-leviathan-whiteout': 'mirror-ward',
  'hadal-sovereign-pressure': 'pressure-wake', 'frost-jotunn-ragnarok': 'rune-sequence'
});

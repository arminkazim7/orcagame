#!/usr/bin/env node
/**
 * Generates src/assets/bosses/<boss-id>/sheet.svg for every boss that has a design below, on the
 * boss sprite template: 4 columns x 6 rows of 512 x 512 frames (2048 x 3072), facing right, body
 * centred (see docs/BOSS_SPRITES.md). Rows: idle, move, telegraph, attack, hurt, defeat.
 *
 *   node src/assets/bosses/generate-sheets.mjs            # every boss
 *   node src/assets/bosses/generate-sheets.mjs ruin-colossus   # just one
 *
 * Colours and hitbox sizes come from BOSS_DEFS, so a sheet always matches the boss it belongs to.
 * Each *shape* (crystal, serpent, warden, sovereign, brute) has one drawing routine; a boss picks a
 * shape and optional feature flags (ice, runes, crown, ...). Not needed at runtime.
 * (The Coral Warden keeps its own generator in coral-warden/.)
 */
import { writeFile, mkdir } from 'node:fs/promises';
import { resolve, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import { BOSS_DEFS } from '../../enemies/bosses.js';

const FS = 512, COLS = 4, TAU = Math.PI * 2;
const STATES = ['idle', 'move', 'telegraph', 'attack', 'hurt', 'defeat'];
const n = v => Math.round(v * 100) / 100;
const deg = r => n(r * 180 / Math.PI);
const pts = list => list.map(([x, y]) => `${n(x)},${n(y)}`).join(' ');
const mix = (hex, other, t) => {
  const a = parseInt(hex.slice(1), 16), b = parseInt(other.slice(1), 16);
  const ch = s => Math.round(((a >> s) & 255) * (1 - t) + ((b >> s) & 255) * t);
  return '#' + [16, 8, 0].map(s => ch(s).toString(16).padStart(2, '0')).join('');
};

/** Which boss uses which drawing routine, plus feature flags. Add a boss here to give it art. */
export const DESIGNS = {
  'ruin-colossus': { shape: 'crystal', features: [] },
  'frost-jotunn': { shape: 'crystal', features: ['ice'] },
  'abyss-emperor': { shape: 'serpent', features: [] },
  'hadal-sovereign': { shape: 'serpent', features: ['lantern'] },
  'kelp-guardian': { shape: 'warden', features: [] },
  'ice-leviathan': { shape: 'sovereign', features: ['runes'] },
  'primordial-convergence': { shape: 'sovereign', features: ['halo', 'runes'] },
  // Echo / hard variants: same body as the base boss, own palette (from BOSS_DEFS) plus extra flags.
  // coral-warden-ascendant comes from coral-warden/generate-sheet.mjs (run with `ascendant`).
  'ruin-colossus-echo': { shape: 'crystal', features: ['runes', 'crown'] },
  'abyss-emperor-void': { shape: 'serpent', features: ['void', 'crown'] },
  'kelp-guardian-thorn': { shape: 'warden', features: ['thorns', 'blossom'] },
  'ice-leviathan-whiteout': { shape: 'sovereign', features: ['runes', 'halo'] },
  'hadal-sovereign-pressure': { shape: 'serpent', features: ['lantern', 'void'] },
  'frost-jotunn-ragnarok': { shape: 'crystal', features: ['ice', 'crown', 'runes'] }
};

/** Animation parameters for frame `i` (0-3) of a state; every shape reads the same fields. */
function pose(state, i) {
  const p = i / COLS * TAU, s = Math.sin(p), c = Math.cos(p);
  const base = { dx: 0, dy: 0, sx: 1, sy: 1, rot: 0, arm: 0, stride: 0, jaw: 0, glow: .25, tint: 0, eyes: 'open', cracks: 0, alpha: 1, wave: p };
  switch (state) {
    case 'idle': return { ...base, dy: s * 5, sx: 1 + s * .012, sy: 1 - s * .012, arm: .1 + s * .05, glow: .3 + c * .1 };
    case 'move': return { ...base, dy: -Math.abs(s) * 9, rot: s * .03, stride: s, arm: .1 + s * .2, glow: .35 };
    case 'telegraph': return { ...base, sx: [1.02, 1.04, 1.05, 1.06][i], sy: [.97, .94, .92, .91][i], dy: [4, 8, 11, 12][i], arm: [.4, .65, .9, 1][i], glow: [.5, .7, .9, 1][i], eyes: 'wide', jaw: [0, .1, .2, .3][i] };
    case 'attack': return [
      { ...base, sx: .97, sy: 1.04, dy: -6, dx: 10, arm: -.6, jaw: .8, glow: 1, eyes: 'wide' },
      { ...base, sx: .95, sy: 1.06, dy: -8, dx: 26, arm: -1, jaw: 1, glow: 1, eyes: 'wide' },
      { ...base, sx: 1.01, sy: 1.02, dy: -4, dx: 14, arm: -.4, jaw: .6, glow: .6 },
      { ...base, dy: 2, arm: 0, jaw: .1, glow: .3 }
    ][i];
    case 'hurt': return { ...base, dx: [-14, 10, -6, 3][i], rot: [-.1, .08, -.05, .03][i], sy: .97, eyes: 'squint', jaw: .4, tint: [.55, .4, .25, .1][i], arm: .3, glow: .1 };
    case 'defeat': return { ...base, dx: [0, -4, 4, 0][i], dy: [4, 16, 34, 62][i], rot: [0, .06, .12, .2][i], sy: [.98, .93, .85, .7][i], sx: [1, 1.02, 1.05, 1.1][i], eyes: 'x', jaw: .5, tint: [.2, .3, .4, .5][i], cracks: [.2, .5, .8, 1][i], alpha: [1, 1, .9, .72][i], glow: 0, arm: .2 - i * .05 };
    default: throw new Error(state);
  }
}

// ---- drawing helpers shared by every shape ---------------------------------------------------
function kit(def, q, gid) {
  const long = Math.max(def.w, def.h), K = (FS * 5 / 8) / long;     // game units -> frame pixels
  const bw = def.w * K, bh = def.h * K;
  const body = mix(def.color, '#ffffff', q.tint), accent = mix(def.accent, '#ffffff', q.tint * .6);
  const dark = mix(def.color, '#000000', .45), light = mix(def.color, '#ffffff', .38);
  const stroke = mix(def.accent, '#000000', .25), eye = def.eyeColor;
  const sw = n(3 * K);
  const k = {
    K, bw, bh, hw: bw / 2, hh: bh / 2, body, accent, dark, light, stroke, eye, sw, gid, q,
    fill: (list, fill = `url(#${gid})`, extra = '') => `<polygon points="${pts(list)}" fill="${fill}" stroke="${stroke}" stroke-width="${sw}" stroke-linejoin="round" ${extra}/>`,
    plain: (list, fill, extra = '') => `<polygon points="${pts(list)}" fill="${fill}" ${extra}/>`,
    line: (list, color, w, extra = '') => `<polyline points="${pts(list)}" fill="none" stroke="${color}" stroke-width="${n(w)}" stroke-linecap="round" stroke-linejoin="round" ${extra}/>`,
    glowDot: (x, y, r, color = eye, a = q.glow) => `<circle cx="${n(x)}" cy="${n(y)}" r="${n(r * (1.6 + a))}" fill="${color}" opacity="${n(.18 + a * .3)}"/><circle cx="${n(x)}" cy="${n(y)}" r="${n(r)}" fill="${color}"/>`,
    /** A pair of eyes: round when open, wide when angry, slits when hurt, crosses when beaten. */
    eyes(xs, y, r) {
      return xs.map(x => {
        if (q.eyes === 'x') return `<path d="M${n(x - r)} ${n(y - r)} L${n(x + r)} ${n(y + r)} M${n(x + r)} ${n(y - r)} L${n(x - r)} ${n(y + r)}" stroke="${dark}" stroke-width="${n(r * .5)}" stroke-linecap="round"/>`;
        if (q.eyes === 'squint') return `<path d="M${n(x - r)} ${n(y)} L${n(x + r)} ${n(y)}" stroke="${dark}" stroke-width="${n(r * .55)}" stroke-linecap="round"/>`;
        const rr = q.eyes === 'wide' ? r * 1.25 : r;
        return `<ellipse cx="${n(x)}" cy="${n(y)}" rx="${n(rr)}" ry="${n(rr * .85)}" fill="${eye}" stroke="${dark}" stroke-width="${n(sw * .5)}"/><circle cx="${n(x + rr * .2)}" cy="${n(y)}" r="${n(rr * .4)}" fill="${dark}"/>`;
      }).join('');
    },
    cracks(amount, seeds) {
      if (!amount) return '';
      return seeds.slice(0, Math.ceil(seeds.length * amount)).map(([x1, y1, x2, y2, x3, y3]) =>
        `<polyline points="${pts([[x1, y1], [x2, y2], [x3, y3]])}" fill="none" stroke="#fff6d6" stroke-width="${n(2.2 * K)}" stroke-linecap="round" stroke-linejoin="round" opacity=".9"/>`).join('');
    }
  };
  return k;
}

// ---- shape: crystal (faceted golem) ----------------------------------------------------------
function crystal(k, q, features) {
  const { hw, hh, K, body, accent, dark, light, fill, plain, line } = k, o = [];
  const ice = features.includes('ice'), runes = features.includes('runes'), crown = features.includes('crown');
  const swing = q.stride * hh * .12;
  // Legs.
  for (const side of [-1, 1]) {
    const lift = side * swing;
    o.push(fill([[side * hw * .12, hh * .45], [side * hw * .5, hh * .45], [side * hw * .56, hh * .98 - lift], [side * hw * .16, hh - lift]]));
  }
  // Arms: shoulder -> big faceted fist. q.arm raises (+) or slams forward/down (-).
  for (const side of [-1, 1]) {
    const lift = Math.max(-.45, q.arm) * hh * .7;
    const sx = side * hw * .78, sy = -hh * .28;
    const fx = side * (hw * .98 + Math.max(0, -q.arm) * hw * .15), fy = hh * .32 - lift;
    o.push(fill([[sx - side * hw * .26, sy - hh * .08], [sx + side * hw * .16, sy], [fx + side * hw * .2, fy - hh * .1], [fx + side * hw * .22, fy + hh * .3], [fx - side * hw * .26, fy + hh * .34], [fx - side * hw * .26, fy - hh * .02]]));
    o.push(plain([[fx - side * hw * .18, fy - hh * .02], [fx + side * hw * .12, fy - hh * .08], [fx + side * hw * .02, fy + hh * .1]], light, 'opacity=".45"'));
    // Shoulder crystal cluster.
    const spike = (dx, dy, w, h) => fill([[sx + side * dx - w / 2, sy - hh * .02], [sx + side * dx, sy - dy - h], [sx + side * dx + w / 2, sy - hh * .02]], accent);
    o.push(spike(-hw * .06, hh * .2, hw * .22, hh * .42), spike(hw * .12, hh * .1, hw * .18, hh * .3), spike(-hw * .24, hh * .06, hw * .16, hh * .2));
    if (ice) for (let j = 0; j < 3; j++) o.push(plain([[fx - side * (hw * .02 + j * hw * .12), fy + hh * .28], [fx - side * (hw * .08 + j * hw * .12), fy + hh * (.42 + j * .05)], [fx - side * (hw * .14 + j * hw * .12), fy + hh * .28]], '#f4fbff', 'opacity=".9"'));
  }
  // Torso: a faceted hexagon with lighter facets and a glowing core.
  const torso = [[-hw * .62, -hh * .3], [-hw * .3, -hh * .62], [hw * .3, -hh * .62], [hw * .62, -hh * .3], [hw * .5, hh * .55], [-hw * .5, hh * .55]];
  o.push(fill(torso));
  o.push(plain([torso[0], torso[1], [0, -hh * .1]], light, 'opacity=".4"'), plain([torso[1], torso[2], [0, -hh * .1]], light, 'opacity=".22"'), plain([torso[2], torso[3], [0, -hh * .1]], dark, 'opacity=".25"'));
  o.push(plain([[-hw * .5, hh * .55], [0, -hh * .1], [hw * .5, hh * .55]], dark, 'opacity=".28"'));
  o.push(line([[-hw * .3, -hh * .62], [0, -hh * .1], [hw * .3, -hh * .62]], dark, k.sw * .6, 'opacity=".5"'));
  const cy = hh * .16, cr = hw * .12;
  o.push(k.glowDot(0, cy, cr, accent, q.glow), plain([[0, cy - cr * 1.3], [cr * 1.1, cy], [0, cy + cr * 1.3], [-cr * 1.1, cy]], '#ffffff', `opacity="${n(.35 + q.glow * .5)}"`));
  if (runes) for (const side of [-1, 1]) o.push(line([[side * hw * .42, -hh * .12], [side * hw * .42, hh * .3], [side * hw * .3, hh * .4]], accent, k.sw * .9, `opacity="${n(.45 + q.glow * .5)}"`), line([[side * hw * .3, hh * .02], [side * hw * .5, hh * .02]], accent, k.sw * .7, `opacity="${n(.45 + q.glow * .5)}"`));
  // Head: a crystal with a glowing visor; the jaw drops when roaring.
  const hy = -hh * .76, hr = hw * .38;
  const head = [[-hr, hy + hh * .04], [-hr * .7, hy - hh * .24], [hr * .7, hy - hh * .24], [hr, hy + hh * .04], [hr * .6, hy + hh * .22], [-hr * .6, hy + hh * .22]];
  if (crown) for (let j = -2; j <= 2; j++) o.push(fill([[j * hr * .4 - hr * .16, hy - hh * .22], [j * hr * .4, hy - hh * (.52 - Math.abs(j) * .06)], [j * hr * .4 + hr * .16, hy - hh * .22]], accent));
  o.push(fill(head));
  o.push(plain([head[1], head[2], [0, hy]], light, 'opacity=".4"'));
  if (q.jaw > 0.05) o.push(plain([[-hr * .45, hy + hh * .12], [hr * .45, hy + hh * .12], [hr * .35, hy + hh * (.12 + q.jaw * .2)], [-hr * .35, hy + hh * (.12 + q.jaw * .2)]], '#14151c'));
  o.push(k.eyes([-hr * .4, hr * .4], hy - hh * .02, hr * .24));
  if (ice) for (let j = -2; j <= 2; j++) o.push(plain([[j * hr * .3 - hr * .1, hy + hh * .2], [j * hr * .3, hy + hh * (.34 + (2 - Math.abs(j)) * .05)], [j * hr * .3 + hr * .1, hy + hh * .2]], '#f4fbff', 'opacity=".92"'));
  o.push(k.cracks(q.cracks, [[-hw * .3, -hh * .5, -hw * .1, -hh * .2, -hw * .22, hh * .1], [hw * .3, -hh * .45, hw * .12, -hh * .1, hw * .3, hh * .2], [-hr * .4, hy - hh * .1, -hr * .1, hy + hh * .1, -hr * .3, hy + hh * .2], [hw * .5, -hh * .2, hw * .7, hh * .05, hw * .6, hh * .3]]));
  return o.join('');
}


// ---- shape: serpent (long sea dragon) --------------------------------------------------------
function serpent(k, q, features) {
  const { hw, hh, body, accent, dark, light, stroke, sw, fill, plain, line } = k, o = [];
  const lantern = features.includes('lantern'), aura = features.includes('void'), crown = features.includes('crown');
  // Body: an S-curve from the tail (left) to the neck (right), thick at the head and thin at the tail.
  const N = 14, centre = [], top = [], bottom = [];
  for (let j = 0; j <= N; j++) {
    const t = j / N;
    const x = -hw * .98 + t * hw * 1.34;
    const y = Math.sin(t * TAU * 1.05 + q.wave) * hh * .34 * (1 - t * .6) + hh * .04;
    const half = hh * (.14 + .5 * Math.pow(t, .75));
    centre.push([x, y]); top.push([x, y - half]); bottom.push([x, y + half]);
  }
  if (aura) for (const [r, a] of [[1.15, .1], [.95, .14], [.75, .18]]) o.push(`<ellipse cx="0" cy="0" rx="${n(hw * r)}" ry="${n(hh * r * .95)}" fill="none" stroke="${accent}" stroke-width="${n(k.K * 3)}" opacity="${n(a + q.glow * .12)}"/>`);
  // Tail fluke.
  const [tx, ty] = centre[0];
  o.push(fill([[tx + hw * .08, ty], [tx - hw * .12, ty - hh * .5], [tx - hw * .02, ty - hh * .08], [tx - hw * .14, ty + hh * .5], [tx + hw * .1, ty + hh * .06]], accent));
  // Dorsal spines along the back.
  for (let j = 2; j < N; j += 1) {
    const [x, y] = top[j], sz = hh * (.12 + .16 * Math.sin(j / N * Math.PI));
    o.push(plain([[x - hw * .05, y + hh * .03], [x - hw * .015, y - sz], [x + hw * .04, y + hh * .03]], accent, `stroke="${stroke}" stroke-width="${n(sw * .6)}" stroke-linejoin="round"`));
  }
  o.push(fill([...top, ...bottom.reverse()]));
  // Belly plates and flank scales.
  const belly = centre.map(([x, y], j) => [x, y + hh * (.05 + .3 * Math.pow(j / N, .8)) * .8]);
  o.push(line(belly.slice(2), light, k.K * 4.2, 'opacity=".5"'));
  for (let j = 3; j < N; j += 2) { const [x, y] = centre[j]; o.push(line([[x, y - hh * .08], [x + hw * .03, y + hh * .02]], dark, sw * .6, 'opacity=".35"')); }
  // Pectoral fin.
  const [px, py] = bottom[9];
  o.push(fill([[px - hw * .05, py - hh * .08], [px - hw * .36, py + hh * (.42 + q.arm * .12)], [px - hw * .1, py + hh * .12], [px + hw * .02, py + hh * .34]], accent, 'opacity=".95"'));
  // Head.
  const [hx, hy] = centre[N], hs = hh * 1.28;
  const P = (x, y) => [hx + x * hs, hy + y * hs];
  const brow = Math.sin(q.wave) * .02;
  // Horns (behind the head).
  const horn = (x, y, len, w) => fill([P(x - w, y), P(x - len, y - len * .8 - .15), P(x + w * .4, y - .06)], accent);
  o.push(horn(.12, -.4, .62, .12), horn(.34, -.46, .5, .1));
  if (crown) o.push(horn(-.02, -.34, .86, .14), horn(.5, -.5, .36, .08));
  if (lantern) {
    const stalk = [P(.36, -.5), P(.62, -1.0 + brow), P(1.02, -1.08 + brow), P(1.26, -.78 + brow)];
    o.push(line(stalk, dark, k.K * 3.2), k.glowDot(...P(1.26, -.72 + brow), hs * .12, accent, .6 + q.glow * .4));
  }
  const upper = [P(-.28, -.28), P(.2, -.52 + brow), P(.74, -.28), P(1.12, -.06), P(1.1, .06), P(.3, .08), P(-.28, .16)];
  o.push(fill(upper));
  o.push(plain([upper[1], upper[2], P(.2, -.2)], light, 'opacity=".35"'));
  // Lower jaw hinges open by q.jaw.
  const hinge = P(-.06, .1), ang = q.jaw * 30;
  const jaw = [P(-.06, .08), P(.4, .12), P(1.0, .1), P(1.04, .2), P(.4, .34), P(-.02, .3)];
  if (q.jaw > .05) o.push(`<polygon points="${pts([P(.05, .06), P(1.0, .08), P(.95, .06 + q.jaw * .3), P(.1, .1 + q.jaw * .2)])}" fill="${q.glow > .6 ? accent : '#1a0d14'}"/>`);
  o.push(`<g transform="rotate(${n(ang)} ${n(hinge[0])} ${n(hinge[1])})">${fill(jaw)}${[.42, .6, .78, .94].map(f => plain([P(f - .04, .11), P(f, .0), P(f + .04, .11)], '#fff8e6')).join('')}</g>`);
  for (const f of [.5, .7, .9, 1.04]) o.push(plain([P(f - .04, .06), P(f, .17), P(f + .04, .06)], '#fff8e6'));
  o.push(k.eyes([P(.36, -.2)[0]], P(.36, -.2)[1], hs * .15));
  o.push(line([P(1.08, -.03), P(1.14, .0)], dark, k.K * 2.4));
  // Barbels trailing from the snout.
  o.push(line([P(.98, .12), P(1.18, .34), P(1.0, .54)], accent, k.K * 1.8), line([P(.92, .16), P(1.06, .42), P(.84, .62)], accent, k.K * 1.4));
  o.push(k.cracks(q.cracks, [[-hw * .5, -hh * .1, -hw * .35, hh * .1, -hw * .5, hh * .25], [hw * .1, -hh * .2, hw * .2, 0, hw * .08, hh * .2], [-hw * .8, hh * .0, -hw * .66, hh * .16, -hw * .78, hh * .28], [hw * .3, -hh * .05, hw * .42, hh * .1, hw * .3, hh * .2]]));
  return o.join('');
}

// ---- shape: warden (living plant sentinel) ---------------------------------------------------
function warden(k, q, features) {
  const { hw, hh, K, body, accent, dark, light, stroke, sw, fill, plain, line } = k, o = [];
  const thorns = features.includes('thorns'), blossom = features.includes('blossom');
  const curve = (x1, y1, x2, y2, bend, steps = 9) => Array.from({ length: steps + 1 }, (_, j) => {
    const t = j / steps; return [x1 + (x2 - x1) * t + Math.sin(t * Math.PI) * bend * hw, y1 + (y2 - y1) * t];
  });
  const thick = (list, w, color) => o.push(line(list, stroke, w + sw * 1.6), line(list, color, w));
  // Roots for legs.
  for (const [side, off] of [[-1, 0], [0, .5], [1, 0]]) {
    const step = q.stride * side * hh * .07;
    thick(curve(side * hw * .12, hh * .35, side * hw * .62, hh * .98 + (side === 0 ? 0 : step), side * .18 + .06), K * 11, body);
  }
  // Vine arms: shoulder to a leaf-blade claw. q.arm lifts (+) or lashes forward (-).
  for (const side of [-1, 1]) {
    const lift = q.arm * hh * .8;
    const sx = side * hw * .5, sy = -hh * .18;
    const ex = side * (hw * .98 + Math.max(0, -q.arm) * hw * .2), ey = hh * .22 - lift;
    const vine = curve(sx, sy, ex, ey, side * .22 - q.arm * .12);
    thick(vine, K * 9, mix(body, '#000000', .1));
    const [bx, by] = vine[vine.length - 1];
    o.push(fill([[bx - side * hw * .06, by - hh * .1], [bx + side * hw * .2, by - hh * .02], [bx + side * hw * .3, by + hh * .16], [bx + side * hw * .04, by + hh * .12]], accent));
    o.push(line([[bx, by], [bx + side * hw * .24, by + hh * .06]], dark, K * 1.4, 'opacity=".5"'));
    if (thorns) for (let j = 2; j < vine.length - 1; j += 2) { const [tx, ty] = vine[j]; o.push(plain([[tx - hw * .03, ty - hh * .02], [tx, ty - hh * .12], [tx + hw * .03, ty - hh * .02]], accent, `stroke="${stroke}" stroke-width="${n(sw * .5)}"`)); }
  }
  // Trunk: bark plates, moss and a glowing heart.
  const trunk = [[-hw * .5, -hh * .36], [-hw * .26, -hh * .52], [hw * .26, -hh * .52], [hw * .5, -hh * .36], [hw * .44, hh * .42], [hw * .22, hh * .55], [-hw * .22, hh * .55], [-hw * .44, hh * .42]];
  o.push(fill(trunk));
  for (const y of [-.2, .02, .24]) o.push(line([[-hw * .42, hh * y], [-hw * .1, hh * (y + .05)], [hw * .12, hh * (y - .02)], [hw * .42, hh * (y + .04)]], dark, sw * .7, 'opacity=".4"'));
  o.push(plain([trunk[0], trunk[1], [-hw * .1, -hh * .1]], light, 'opacity=".3"'));
  for (const [x, y, r] of [[-.3, .3, .1], [.3, .12, .08], [-.12, -.34, .07]]) o.push(`<ellipse cx="${n(hw * x)}" cy="${n(hh * y)}" rx="${n(hw * r * 1.4)}" ry="${n(hw * r)}" fill="#6ec24f" opacity=".5"/>`);
  o.push(k.glowDot(0, hh * .08, hw * .1, accent, q.glow));
  // Head: a carved mask with branching antlers.
  const hy = -hh * .68, hr = hw * .3;
  const antler = (side) => {
    const base = [side * hr * .45, hy - hh * .12];
    const main = curve(base[0], base[1], side * hw * .72, hy - hh * .52 - q.arm * hh * .08, side * .08, 6);
    o.push(line(main, stroke, K * 7), line(main, accent, K * 4.2));
    for (const j of [2, 4]) {
      const [bx, by] = main[j]; const twig = [[bx, by], [bx + side * hw * .2, by - hh * .12], [bx + side * hw * .3, by - hh * .06]];
      o.push(line(twig, stroke, K * 5), line(twig, accent, K * 3));
      if (blossom) o.push(`<circle cx="${n(twig[2][0])}" cy="${n(twig[2][1])}" r="${n(K * 5)}" fill="#ff9ec7"/><circle cx="${n(twig[2][0])}" cy="${n(twig[2][1])}" r="${n(K * 2)}" fill="#fff2a6"/>`);
      else o.push(plain([[twig[2][0], twig[2][1] - K * 5], [twig[2][0] + side * K * 9, twig[2][1]], [twig[2][0], twig[2][1] + K * 5]], '#8ee060'));
      if (thorns) o.push(plain([[bx - K * 3, by], [bx, by + hh * .1], [bx + K * 3, by]], dark));
    }
    const [tx, ty] = main[main.length - 1];
    o.push(blossom ? `<circle cx="${n(tx)}" cy="${n(ty)}" r="${n(K * 6)}" fill="#ff9ec7"/><circle cx="${n(tx)}" cy="${n(ty)}" r="${n(K * 2.4)}" fill="#fff2a6"/>` : plain([[tx - K * 4, ty], [tx, ty - K * 12], [tx + K * 4, ty]], accent));
  };
  antler(-1); antler(1);
  const head = [[-hr, hy - hh * .02], [-hr * .7, hy - hh * .22], [hr * .7, hy - hh * .22], [hr, hy - hh * .02], [hr * .65, hy + hh * .2], [-hr * .65, hy + hh * .2]];
  o.push(fill(head));
  o.push(plain([head[1], head[2], [0, hy]], light, 'opacity=".28"'));
  o.push(k.eyes([-hr * .4, hr * .4], hy - hh * .02, hr * .22));
  o.push(`<ellipse cx="0" cy="${n(hy + hh * .1)}" rx="${n(hr * (.22 + q.jaw * .2))}" ry="${n(hh * (.025 + q.jaw * .05))}" fill="#10210f"/>`);
  o.push(k.cracks(q.cracks, [[-hw * .3, -hh * .4, -hw * .15, -hh * .1, -hw * .3, hh * .2], [hw * .25, -hh * .35, hw * .1, 0, hw * .28, hh * .3], [-hr * .4, hy - hh * .1, -hr * .1, hy + hh * .05, -hr * .3, hy + hh * .15]]));
  return o.join('');
}

// ---- shape: sovereign (crowned armoured leviathan) -------------------------------------------
function sovereign(k, q, features) {
  const { hw, hh, K, body, accent, dark, light, stroke, sw, fill, plain, line } = k, o = [];
  const halo = features.includes('halo'), runes = features.includes('runes');
  const HALO = ['#ff7a59', '#7fd6ff', '#c78bff', '#8ee060', '#e8f6ff', '#36d7d0', '#ffd166'];
  const cy = hh * .16, bodyRx = hw * .86, bodyRy = hh * .5;
  if (halo) HALO.forEach((c, j) => {
    const a = q.wave + j / HALO.length * TAU, x = Math.cos(a) * hw * 1.05, y = Math.sin(a) * hh * .78;
    o.push(`<circle cx="${n(x)}" cy="${n(y)}" r="${n(K * 11)}" fill="${c}" opacity=".28"/><circle cx="${n(x)}" cy="${n(y)}" r="${n(K * 6)}" fill="${c}" stroke="#ffffff" stroke-width="${n(K * 1.2)}"/>`);
  });
  // Tail rising behind the body, ending in a fluke.
  const sway = Math.sin(q.wave) * hh * .08;
  const tail = [[-bodyRx * .7, cy + bodyRy * .1], [-hw * 1.0, cy - hh * .3 + sway], [-hw * .98, cy - hh * .72 + sway]];
  o.push(line(tail, stroke, K * 26 + sw * 1.6), line(tail, body, K * 26));
  const [fx, fy] = tail[2];
  o.push(fill([[fx, fy + hh * .06], [fx - hw * .26, fy - hh * .2], [fx - hw * .08, fy - hh * .02], [fx - hw * .02, fy - hh * .3], [fx + hw * .08, fy - hh * .04], [fx + hw * .3, fy - hh * .14], [fx + hw * .12, fy + hh * .08]], accent));
  // Dorsal spikes.
  for (let j = 0; j < 7; j++) {
    const t = j / 6, x = -bodyRx * .55 + t * bodyRx * 1.15, y = cy - bodyRy * Math.sqrt(Math.max(0, 1 - Math.pow(x / bodyRx, 2))) + hh * .02;
    o.push(fill([[x - hw * .06, y + hh * .03], [x, y - hh * (.14 + Math.sin(t * Math.PI) * .12)], [x + hw * .06, y + hh * .03]], accent));
  }
  // Flipper (behind the body).
  o.push(fill([[-hw * .08, cy + bodyRy * .5], [hw * .1, cy + bodyRy * 1.12 + q.arm * hh * .12], [hw * .26, cy + bodyRy * .66], [hw * .02, cy + bodyRy * .38]], accent));
  // Body with armour bands.
  o.push(`<ellipse cx="0" cy="${n(cy)}" rx="${n(bodyRx)}" ry="${n(bodyRy)}" fill="url(#${k.gid})" stroke="${stroke}" stroke-width="${n(sw)}"/>`);
  for (const t of [-.5, -.18, .14, .46]) o.push(`<path d="M${n(hw * t * .9)} ${n(cy - bodyRy * .92)} Q${n(hw * (t * .9 + .14))} ${n(cy)} ${n(hw * t * .9)} ${n(cy + bodyRy * .92)}" fill="none" stroke="${dark}" stroke-width="${n(sw * .9)}" opacity=".5"/>`);
  o.push(`<ellipse cx="${n(-hw * .1)}" cy="${n(cy + bodyRy * .42)}" rx="${n(bodyRx * .7)}" ry="${n(bodyRy * .38)}" fill="${light}" opacity=".35"/>`);
  if (runes) for (let j = 0; j < 4; j++) o.push(line([[-hw * (.5 - j * .22), cy - bodyRy * .1], [-hw * (.46 - j * .22), cy + bodyRy * .1], [-hw * (.42 - j * .22), cy - bodyRy * .05]], accent, K * 2, `opacity="${n(.4 + q.glow * .5)}"`));
  o.push(k.glowDot(-hw * .15, cy + hh * .02, hw * .07, accent, q.glow));
  // Head with a crown, tusks and a hinged jaw.
  const hx = hw * .62, hy = cy - bodyRy * .05, hs = hh * .62;
  const P = (x, y) => [hx + x * hs, hy + y * hs];
  for (let j = 0; j < 5; j++) o.push(fill([P(-.5 + j * .3, -.72), P(-.4 + j * .3, -1.28 - (j === 2 ? .22 : 0)), P(-.28 + j * .3, -.72)], accent));
  const upper = [P(-.5, -.62), P(.3, -.78), P(.95, -.3), P(1.18, -.02), P(.3, .06), P(-.5, .16)];
  o.push(fill(upper));
  o.push(plain([upper[0], upper[1], P(.1, -.3)], light, 'opacity=".32"'));
  const hinge = P(-.3, .1), jaw = [P(-.3, .08), P(1.1, .08), P(1.0, .4), P(-.2, .52)];
  if (q.jaw > .05) o.push(`<polygon points="${pts([P(-.1, .04), P(1.1, .04), P(1.0, .04 + q.jaw * .5), P(-.05, .08 + q.jaw * .4)])}" fill="${q.glow > .6 ? accent : '#11141f'}"/>`);
  o.push(`<g transform="rotate(${n(q.jaw * 26)} ${n(hinge[0])} ${n(hinge[1])})">${fill(jaw)}${[.1, .3, .5, .7, .9].map(f => plain([P(f - .05, .09), P(f, -.06), P(f + .05, .09)], '#fff8e6')).join('')}</g>`);
  o.push(fill([P(.9, .06), P(1.0, .34), P(1.1, .04)], '#fff8e6'));
  o.push(k.eyes([P(.5, -.34)[0]], P(.5, -.34)[1], hs * .17));
  o.push(k.cracks(q.cracks, [[-hw * .4, cy - bodyRy * .5, -hw * .25, cy, -hw * .4, cy + bodyRy * .5], [hw * .1, cy - bodyRy * .6, hw * .22, cy - bodyRy * .1, hw * .1, cy + bodyRy * .4], [-hw * .7, cy - bodyRy * .2, -hw * .6, cy + bodyRy * .1, -hw * .72, cy + bodyRy * .35]]));
  return o.join('');
}

const SHAPES = { crystal, serpent, warden, sovereign };

// ---- sheet assembly --------------------------------------------------------------------------
function frame(bossId, design, def, row, col) {
  const q = pose(STATES[row], col);
  const gid = `b${row}${col}`;
  const k = kit(def, q, gid);
  const art = SHAPES[design.shape](k, q, design.features ?? []);
  const grad = `<linearGradient id="${gid}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${k.light}"/><stop offset=".5" stop-color="${k.body}"/><stop offset="1" stop-color="${k.dark}"/></linearGradient>`;
  const move = `translate(${n(q.dx)} ${n(q.dy)}) rotate(${deg(q.rot)}) scale(${q.sx} ${q.sy})`;
  return `<svg x="${col * FS}" y="${row * FS}" width="${FS}" height="${FS}" viewBox="${-FS / 2} ${-FS / 2} ${FS} ${FS}"><defs>${grad}</defs><g opacity="${q.alpha}" transform="${move}">${art}</g></svg>`;
}

export function sheetFor(bossId) {
  const design = DESIGNS[bossId], def = BOSS_DEFS[bossId];
  if (!design || !def) throw new Error(`No design or boss definition for "${bossId}"`);
  if (!SHAPES[design.shape]) throw new Error(`No drawing routine for shape "${design.shape}" (${bossId})`);
  const cells = [];
  for (let row = 0; row < STATES.length; row++) for (let col = 0; col < COLS; col++) cells.push(frame(bossId, design, def, row, col));
  return `<?xml version="1.0" encoding="UTF-8"?>\n<svg xmlns="http://www.w3.org/2000/svg" width="${COLS * FS}" height="${STATES.length * FS}" viewBox="0 0 ${COLS * FS} ${STATES.length * FS}">\n<title>${def.name} boss sprite sheet: rows ${STATES.join(', ')}; ${COLS} frames each</title>\n${cells.join('\n')}\n</svg>\n`;
}

if (import.meta.url === `file://${process.argv[1]}`) {
  const here = dirname(fileURLToPath(import.meta.url));
  const wanted = process.argv.slice(2);
  const ids = wanted.length ? wanted : Object.keys(DESIGNS);
  for (const id of ids) {
    await mkdir(resolve(here, id), { recursive: true });
    await writeFile(resolve(here, id, 'sheet.svg'), sheetFor(id), 'utf8');
    console.log(`wrote ${id}/sheet.svg`);
  }
}

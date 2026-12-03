#!/usr/bin/env node
/**
 * Generates src/assets/enemies/<type>/sheet.svg for every normal enemy that has a drawing below, on the
 * enemy sprite template: 4 columns x 5 rows of 256 x 256 frames (1024 x 1280), facing right, body centred.
 * Rows: idle, move, telegraph, attack, hurt (see docs/ENEMY_SPRITES.md).
 *
 *   node src/assets/enemies/generate-sheets.mjs            # every enemy
 *   node src/assets/enemies/generate-sheets.mjs walker     # just one
 *
 * Sizes and base colours come from createEnemy(), so a sheet always matches its enemy's hitbox. Drawings
 * are written in game units (like the procedural art) and scaled to the frame. Not needed at runtime.
 */
import { writeFile, mkdir } from 'node:fs/promises';
import { resolve, dirname } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { createEnemy } from '../../enemies/entities.js';

const FS = 256, COLS = 4, TAU = Math.PI * 2;
const STATES = ['idle', 'move', 'telegraph', 'attack', 'hurt'];
const n = v => Math.round(v * 100) / 100;
const pts = list => list.map(([x, y]) => `${n(x)},${n(y)}`).join(' ');
const mix = (hex, other, t) => {
  const a = parseInt(hex.slice(1), 16), b = parseInt(other.slice(1), 16);
  const ch = s => Math.round(((a >> s) & 255) * (1 - t) + ((b >> s) & 255) * t);
  return '#' + [16, 8, 0].map(s => ch(s).toString(16).padStart(2, '0')).join('');
};

/** Pose for frame i (0-3) of a state. Lengths are in game units; every drawing reads the same fields. */
function pose(state, i) {
  const p = i / COLS * TAU, s = Math.sin(p), c = Math.cos(p);
  const base = { dx: 0, dy: 0, sx: 1, sy: 1, rot: 0, amp: .5, wave: p, wind: 0, open: 0, glow: .3, tint: 0, eyes: 'open', burst: 0 };
  switch (state) {
    case 'idle': return { ...base, dy: s * 1, sx: 1 + s * .015, sy: 1 - s * .015, glow: .3 + c * .1 };
    case 'move': return { ...base, dy: -Math.abs(s) * 1.4, rot: s * .05, amp: 1, glow: .4 };
    case 'telegraph': return { ...base, sx: [1.03, 1.05, 1.07, 1.08][i], sy: [.97, .94, .92, .9][i], wind: [.25, .5, .75, 1][i], glow: [.5, .7, .9, 1][i], eyes: 'wide', amp: .4 };
    case 'attack': return { ...base, sx: [1.08, 1.12, 1.06, 1][i], sy: [.94, .9, .96, 1][i], dx: [1, 2.5, 1.5, 0][i], wind: 1, open: [.7, 1, .6, .2][i], glow: 1, eyes: 'wide', burst: [.3, 1, .7, .2][i], amp: 1.3 };
    case 'hurt': return { ...base, dx: [-2, 1.5, -1, .5][i], rot: [-.12, .1, -.06, .03][i], sy: .95, eyes: 'squint', tint: [.6, .45, .3, .12][i], amp: 1.6, glow: .1 };
    default: throw new Error(state);
  }
}

function kit(def, q) {
  const base = mix(def.palette, '#ffffff', q.tint);
  const O = '#243448';
  const k = {
    q, B: base, D: mix(def.palette, '#000000', .42), L: mix(def.palette, '#ffffff', .42), O, w: def.w, h: def.h,
    poly: (list, fill, extra = '') => `<polygon points="${pts(list)}" fill="${fill}" stroke="${O}" stroke-width="1.6" stroke-linejoin="round" ${extra}/>`,
    flat: (list, fill, extra = '') => `<polygon points="${pts(list)}" fill="${fill}" ${extra}/>`,
    ell: (x, y, rx, ry, fill, rot = 0, stroke = true) => `<ellipse cx="${n(x)}" cy="${n(y)}" rx="${n(rx)}" ry="${n(ry)}" fill="${fill}"${rot ? ` transform="rotate(${n(rot * 57.3)} ${n(x)} ${n(y)})"` : ''}${stroke ? ` stroke="${O}" stroke-width="1.6"` : ''}/>`,
    /** Polyline limb drawn as an outlined stroke. */
    limb: (list, w, fill) => `<polyline points="${pts(list)}" fill="none" stroke="${O}" stroke-width="${n(w + 1.6)}" stroke-linecap="round" stroke-linejoin="round"/><polyline points="${pts(list)}" fill="none" stroke="${fill}" stroke-width="${n(w)}" stroke-linecap="round" stroke-linejoin="round"/>`,
    eye(x, y, r) {
      if (q.eyes === 'squint') return `<path d="M${n(x - r)} ${n(y)} L${n(x + r)} ${n(y)}" stroke="${O}" stroke-width="1.4" stroke-linecap="round"/>`;
      const rr = q.eyes === 'wide' ? r * 1.2 : r;
      return `<circle cx="${n(x)}" cy="${n(y)}" r="${n(rr)}" fill="#fff" stroke="${O}" stroke-width="1.2"/><circle cx="${n(x + rr * .25)}" cy="${n(y)}" r="${n(rr * .5)}" fill="#17212b"/>`;
    }
  };
  return k;
}

// ---- drawings: heads/fronts point toward +x ---------------------------------------------------
function walker(k, q) { // Reef crawler: crab shell, pincers and articulated legs.
  const { B, D, L, O, limb, ell, poly, eye } = k, o = [];
  for (let j = 0; j < 3; j++) for (const side of [-1, 1]) {
    const ph = Math.sin(q.wave + j * 2.1 + (side > 0 ? 1.5 : 0)) * q.amp;
    const x = -5 + j * 4.5;
    o.push(limb([[x, 3], [x + side * 3 + ph, 8], [x + side * 4 + ph * 1.5, 11.5]], 2, D));
  }
  // Pincers on short arms; open by q.open.
  const arm = [[6, 3], [10.5, 1 - q.wind * 2]];
  o.push(limb(arm, 2.4, D));
  const [px, py] = arm[1];
  o.push(poly([[px - 1.5, py + .5], [px + 5.5, py - 3.4 - q.open * 3.4], [px + 3.5, py + .6]], B), poly([[px - 1.5, py + .5], [px + 5.5, py + 3 + q.open * 2.4], [px + 3.5, py + 1]], B));
  // Shell and belly.
  o.push(`<path d="M${n(-11.5)} 4 A11.5 11.5 0 0 1 ${n(11.5)} 4 Q0 ${n(14)} ${n(-11.5)} 4 Z" fill="${B}" stroke="${O}" stroke-width="1.6" stroke-linejoin="round"/>`);
  o.push(ell(0, 3.5, 6.2, 4.6, '#f6c76b'));
  o.push(`<path d="M-8 -3 Q-3 -8 3 -5" fill="none" stroke="${L}" stroke-width="1.6" stroke-linecap="round" opacity=".6"/>`);
  for (const [x, y] of [[-6, 0], [-1, -4], [4, 1]]) o.push(`<circle cx="${x}" cy="${y}" r=".9" fill="${D}" opacity=".5"/>`);
  // Eye stalks.
  o.push(k.limb([[3, -5], [3.5, -8.5]], 1.2, D), k.limb([[8, -4], [9, -7.5]], 1.2, D), eye(3.5, -9, 2.6), eye(9, -8, 2.4));
  return o.join('');
}

function flyer(k, q) { // Glow jellyfish: domed bell, flowing tentacles and bright core.
  const { B, D, L, O, limb } = k, o = [];
  const w = k.w, h = k.h;
  for (const [j, off] of [-7, -2.5, 2.5, 7].entries()) {
    const sw = Math.sin(q.wave + j * 1.3) * (2 + q.amp * 1.6) , len = h * (.62 + (j % 2) * .12 + q.open * .1);
    o.push(`<path d="M${off} 1 C${n(off - 2 + sw)} ${n(len * .35)} ${n(off + 3 - sw)} ${n(len * .7)} ${n(off + sw * .4)} ${n(len)}" fill="none" stroke="${O}" stroke-width="3.4" stroke-linecap="round"/><path d="M${off} 1 C${n(off - 2 + sw)} ${n(len * .35)} ${n(off + 3 - sw)} ${n(len * .7)} ${n(off + sw * .4)} ${n(len)}" fill="none" stroke="${L}" stroke-width="1.8" stroke-linecap="round"/>`);
  }
  o.push(`<path d="M${n(-w * .5)} 0 Q${n(-w * .45)} ${n(-h * .66)} 0 ${n(-h * .6)} Q${n(w * .45)} ${n(-h * .66)} ${n(w * .5)} 0 Q${n(w * .25)} ${n(h * .08 + q.wind)} 0 ${n(h * .02)} Q${n(-w * .25)} ${n(h * .08 + q.wind)} ${n(-w * .5)} 0 Z" fill="url(#g)" stroke="${O}" stroke-width="1.6" stroke-linejoin="round"/>`);
  o.push(k.ell(-2, -h * .3, w * .18, h * .1, 'rgba(255,255,255,.35)', -.2, false));
  o.push(`<circle cx="0" cy="${n(-h * .22)}" r="${n(3 + q.glow * 2.4)}" fill="#fff" opacity="${n(.25 + q.glow * .35)}"/><circle cx="0" cy="${n(-h * .22)}" r="2.2" fill="#fff"/>`);
  o.push(k.eye(w * .16, -h * .18, 1.7));
  return o.join('');
}

function shooter(k, q) { // Spined puffer turret: round armoured fish, fins and a cannon muzzle.
  const { B, D, L, O, limb, ell, poly, eye } = k, o = [];
  const w = k.w, h = k.h;
  for (let a = 0; a < TAU; a += Math.PI / 4) {
    const len = 1 + q.wind * 1.8;
    o.push(limb([[Math.cos(a) * w * .32, Math.sin(a) * h * .34], [Math.cos(a) * (w * .5 + len), Math.sin(a) * (h * .55 + len)]], 1.4, D));
  }
  o.push(poly([[-w * .25, -2], [-w * .56, -8 + Math.sin(q.wave) * q.amp * 2], [-w * .47, 5]], B), poly([[-w * .2, 4], [-w * .48, 10], [0, 8]], B));
  o.push(ell(-1, 1, w * .39, h * .43, 'url(#g)'));
  o.push(ell(-1, 5, w * .22, h * .19, '#f6d58a'));
  // Cannon muzzle: glows while charging, recoils on the shot.
  const recoil = q.open * -1.6;
  o.push(`<rect x="${n(w * .18 + recoil)}" y="-5" width="${n(w * .38)}" height="8" rx="3" fill="#33485d" stroke="${O}" stroke-width="1.6"/>`);
  o.push(`<circle cx="${n(w * .56 + recoil)}" cy="-1" r="${n(1.4 + q.glow * 2.4)}" fill="#ffd1a0" opacity="${n(.35 + q.glow * .55)}"/>`);
  if (q.burst) o.push(`<circle cx="${n(w * .62)}" cy="-1" r="${n(1.4 + q.burst * 1.6)}" fill="#fff4cf" opacity=".85"/>`);
  o.push(eye(2, -7, 2.8), eye(8, -6, 2.8));
  return o.join('');
}


/** Shared fish builder: body ellipse + tail, fins, bands, jaw with teeth, optional bill. Options are in game units. */
function fish(k, q, o) {
  const { B, D, L, O, poly, flat, ell, limb, eye } = k, parts = [];
  const rx = o.rx, ry = o.ry, cx = o.cx ?? 0, bx = cx - rx;
  const sw = Math.sin(q.wave) * (1 + q.amp * 1.8);
  const tl = o.tail ?? 7, th = o.tailH ?? ry * 1.1;
  // Tail (swings with the wave).
  parts.push(poly(o.tailFork
    ? [[bx + 1, 0], [bx - tl, -th + sw], [bx - tl * .55, sw * .5], [bx - tl, th + sw]]
    : [[bx + 1, 0], [bx - tl, -th + sw], [bx - tl * .8, sw * .6], [bx - tl, th + sw]], o.fin ?? D));
  // Fins behind the body.
  const d = o.dorsal;
  if (d) parts.push(poly([[cx + d.x0, -ry * .85], [cx + d.x0 - d.sweep, -ry - d.h - Math.sin(q.wave + 1) * q.amp * .6], [cx + d.x1, -ry * .8]], o.fin ?? D));
  const v = o.ventral;
  if (v) parts.push(poly([[cx + v.x0, ry * .8], [cx + v.x0 - v.sweep, ry + v.h + Math.sin(q.wave + 2) * q.amp * .6], [cx + v.x1, ry * .8]], o.fin ?? D));
  // Bill (swordfish): pulls back while winding up, drives forward on attack.
  if (o.bill) {
    const len = o.bill * (1 - q.wind * .12 + q.open * .15);
    parts.push(poly([[cx + rx * .7, -1.6], [cx + rx + len, 0], [cx + rx * .7, 1.6]], '#dfe9f2'));
  }
  // Lower jaw swings open on attack (and a little on telegraph).
  const gape = o.jaw ? (q.open * .5 + q.wind * .12) : 0;
  if (o.jaw) {
    const jx = cx + rx * .15, jy = ry * .25;
    parts.push(`<g transform="rotate(${n(gape * 57.3)} ${n(jx)} ${n(jy)})">${poly([[jx, jy - 1], [cx + rx + (o.jawLen ?? 1.5), jy + (o.underbite ? -.4 : 1)], [cx + rx * .8, jy + ry * .45], [jx + 1, jy + ry * .4]], o.fin ?? D)}</g>`);
  }
  parts.push(`<ellipse cx="${n(cx)}" cy="0" rx="${n(rx)}" ry="${n(ry)}" fill="url(#g)" stroke="${O}" stroke-width="1.6"/>`);
  // Bands clipped to the body outline.
  for (const b of o.bands ?? []) {
    const top = [], bot = [], N = 6;
    for (let j = 0; j <= N; j++) {
      const x = b.x0 + (b.x1 - b.x0) * j / N, r = Math.sqrt(Math.max(0, 1 - Math.pow(x / rx, 2)));
      top.push([cx + x, -ry * r * .98]); bot.unshift([cx + x, ry * r * .98]);
    }
    parts.push(flat([...top, ...bot], b.col, b.edge ? `stroke="${b.edge}" stroke-width=".9"` : ''));
  }
  if (o.belly) parts.push(`<ellipse cx="${n(cx - 1)}" cy="${n(ry * .48)}" rx="${n(rx * .7)}" ry="${n(ry * .38)}" fill="${o.belly}" opacity=".85"/>`);
  parts.push(`<path d="M${n(cx - rx * .55)} ${n(-ry * .55)} Q${n(cx)} ${n(-ry * .95)} ${n(cx + rx * .4)} ${n(-ry * .6)}" fill="none" stroke="#fff" stroke-width="1.5" stroke-linecap="round" opacity=".4"/>`);
  // Pectoral fin flutter.
  parts.push(poly([[cx - 1, ry * .1], [cx - rx * .45, ry * .35 + Math.sin(q.wave * 2) * q.amp], [cx - 1, ry * .45]], o.fin ?? D, 'opacity=".9"'));
  // Gill line, mouth, teeth, eye.
  parts.push(`<path d="M${n(cx + rx * .3)} ${n(-ry * .5)} Q${n(cx + rx * .22)} 0 ${n(cx + rx * .3)} ${n(ry * .5)}" fill="none" stroke="${D}" stroke-width="1" opacity=".7"/>`);
  if (o.teeth) for (let j = 0; j < o.teeth; j++) {
    const tx = cx + rx * (.55 + j * .4 / o.teeth), ty = ry * .26;
    parts.push(flat([[tx - .9, ty], [tx, ty + 1.9 + gape * 2.5], [tx + .9, ty]], '#fffbe8'));
  }
  parts.push(`<path d="M${n(cx + rx * .98)} ${n(ry * .2)} Q${n(cx + rx * .6)} ${n(ry * (.3 + gape * .4))} ${n(cx + rx * .3)} ${n(ry * .22)}" fill="none" stroke="${O}" stroke-width="1.2" stroke-linecap="round"/>`);
  parts.push(eye(cx + rx * .52, -ry * .22, o.eyeR ?? 2.3));
  return parts.join('');
}

function angelfish(k, q) { // Tall disc body with long trailing fins and dark bars.
  const w = k.w, h = k.h;
  return fish(k, q, { rx: w * .3, ry: h * .46, cx: 0, tail: 6, tailH: 6, dorsal: { x0: -4, x1: 5, h: 8, sweep: 9 }, ventral: { x0: -3, x1: 5, h: 7, sweep: 8 }, fin: '#ffd89a',
    bands: [{ x0: -3, x1: 0, col: '#33405a' }, { x0: 5, x1: 7.5, col: '#33405a' }], belly: '#fff0d2', eyeR: 2.2 });
}
function clownfish(k, q) { // Round orange fish with white bands.
  const w = k.w, h = k.h;
  return fish(k, q, { rx: w * .38, ry: h * .44, cx: 0, tail: 6, tailH: 7, dorsal: { x0: -4, x1: 5, h: 3.4, sweep: 2 }, ventral: { x0: -2, x1: 4, h: 2.6, sweep: 1 }, fin: '#ff9a5e',
    bands: [{ x0: -3.5, x1: -.2, col: '#ffffff', edge: '#243448' }, { x0: 6.2, x1: 8.4, col: '#ffffff', edge: '#243448' }, { x0: -11, x1: -9.2, col: '#ffffff', edge: '#243448' }], eyeR: 2.1 });
}
function piranha(k, q) { // Deep body, heavy underbite and bared teeth.
  const w = k.w, h = k.h;
  return fish(k, q, { rx: w * .38, ry: h * .45, cx: 0, tail: 6, tailH: 6.5, dorsal: { x0: -3, x1: 4, h: 4, sweep: 3 }, ventral: { x0: -2, x1: 3, h: 2.6, sweep: 1 }, fin: '#a73535',
    jaw: true, underbite: true, teeth: 4, belly: '#f2a15a', eyeR: 2.2, bands: [{ x0: -9, x1: -7, col: '#ffffff', edge: null }].slice(0, 0) });
}
function swordfish(k, q) { // Streamlined body with a long bill and tall sail.
  const w = k.w, h = k.h;
  return fish(k, q, { rx: w * .3, ry: h * .43, cx: -1, tail: 7, tailH: 8, tailFork: true, dorsal: { x0: -6, x1: 4, h: 7, sweep: 8 }, ventral: { x0: -3, x1: 2, h: 2.4, sweep: 2 }, fin: '#5d84a6', bill: w * .36,
    belly: '#e8f3fb', bands: [{ x0: -12, x1: 5, col: '#6f9bc2' }], eyeR: 2 });
}
function barracuda(k, q) { // Long silver predator with a tooth-filled jaw.
  const w = k.w, h = k.h;
  return fish(k, q, { rx: w * .42, ry: h * .34, cx: 0, tail: 7, tailH: 6, tailFork: true, dorsal: { x0: -3, x1: 4, h: 3.4, sweep: 3 }, ventral: { x0: -3, x1: 3, h: 2.4, sweep: 2 }, fin: '#3f6a93',
    jaw: true, jawLen: 3, teeth: 5, belly: '#dfeaf3', eyeR: 1.9, bands: [{ x0: -14, x1: 12, col: '#dfeaf3' }].map(b => ({ ...b, x0: -15, x1: 12 })).slice(0, 0) });
}

export const DESIGNS = { walker, flyer, shooter, angelfish, clownfish, piranha, swordfish, barracuda };

function frameSvg(type, def, row, col) {
  const q = pose(STATES[row], col);
  const k = kit(def, q), K = n((FS * 5 / 8) / Math.max(def.w, def.h));
  const art = DESIGNS[type](k, q);
  return `<svg x="${col * FS}" y="${row * FS}" width="${FS}" height="${FS}" viewBox="${-FS / 2} ${-FS / 2} ${FS} ${FS}"><g transform="scale(${K}) translate(${n(q.dx)} ${n(q.dy)}) rotate(${n(q.rot * 57.3)}) scale(${q.sx} ${q.sy})">${art}</g></svg>`;
}

export function sheetFor(type) {
  const def = createEnemy(type, 0, 0);
  const gid = 'g';
  const frames = STATES.flatMap((_, row) => Array.from({ length: COLS }, (_, col) => frameSvg(type, def, row, col)));
  // One gradient shared by every frame: light top, base middle, dark belly.
  return `<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="${FS * COLS}" height="${FS * STATES.length}" viewBox="0 0 ${FS * COLS} ${FS * STATES.length}">
<title>${type} enemy sprite sheet: rows ${STATES.join(', ')}; ${COLS} frames each</title>
<defs><linearGradient id="${gid}" x1="0" y1="0" x2="0" y2="1" gradientUnits="objectBoundingBox"><stop offset="0" stop-color="${mix(def.palette, '#ffffff', .38)}"/><stop offset=".55" stop-color="${def.palette}"/><stop offset="1" stop-color="${mix(def.palette, '#000000', .35)}"/></linearGradient></defs>
${frames.join('\n')}
</svg>
`;
}

if (import.meta.url === pathToFileURL(process.argv[1]).href) {
  const here = dirname(fileURLToPath(import.meta.url));
  const types = process.argv.slice(2).length ? process.argv.slice(2) : Object.keys(DESIGNS);
  for (const type of types) {
    if (!DESIGNS[type]) throw new Error(`no design for ${type}`);
    await mkdir(resolve(here, type), { recursive: true });
    await writeFile(resolve(here, type, 'sheet.svg'), sheetFor(type), 'utf8');
    console.log(`wrote ${type}/sheet.svg`);
  }
}

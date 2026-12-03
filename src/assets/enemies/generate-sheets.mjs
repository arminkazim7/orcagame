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

export const DESIGNS = { walker, flyer, shooter };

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

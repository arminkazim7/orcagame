// Generates the raccoon sprite sheets (one per palette) as transparent SVG.
//   node src/assets/characters/raccoon/generate-sheets.mjs
// Layout (must match src/player/characterManifests.js): 4 columns x 6 rows of 384 x 256 frames.
// Rows: idle, swim, jump, fall, attack, hurt. The raccoon faces right; the game mirrors it.
import { writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import path from 'node:path';

const W = 384, H = 256, COLUMNS = 4;
const STATES = ['idle', 'swim', 'jump', 'fall', 'attack', 'hurt'];
const PALETTES = {
  classic: { fur: '#9aa3ad', light: '#d7dde2', dark: '#2f343b', belly: '#eef1f3', ear: '#f0a8b4', nose: '#1c1f24' },
  midnight: { fur: '#6f86c4', light: '#b8c6ee', dark: '#1f2d58', belly: '#e6ecfb', ear: '#c9a8e6', nose: '#0f1630' },
  teal: { fur: '#4fb3a8', light: '#a8ebdf', dark: '#0f4a4f', belly: '#e3fbf6', ear: '#f2b4b4', nose: '#082a2e' },
  rose: { fur: '#d487a6', light: '#f6c4d8', dark: '#5a2640', belly: '#fff0f5', ear: '#ffd0dc', nose: '#2f1020' },
  gold: { fur: '#d6a63c', light: '#f5dc8c', dark: '#503a0e', belly: '#fff6d8', ear: '#f5b4a0', nose: '#241a06' }
};

const f = n => Math.round(n * 100) / 100;

function pose(state, phase) {
  const s = Math.sin(phase), c = Math.cos(phase);
  switch (state) {
    case 'swim': return { rot: -0.04, sx: 1.04, sy: 0.96, bodyY: s * 3, paddle: 1, tailLift: -4, tailWave: 14, tailCurl: 0, mouth: 'smile', pawFwd: 0 };
    case 'jump': return { rot: -0.3, sx: 0.96, sy: 1.04, bodyY: 2 + s * 2, paddle: 0.6, tailLift: 18, tailWave: 9, tailCurl: 0.3, mouth: 'smile', pawFwd: 0 };
    case 'fall': return { rot: 0.28, sx: 1, sy: 1, bodyY: 0 + c * 2, paddle: 1.6, tailLift: -38, tailWave: 12, tailCurl: -0.4, mouth: 'open', pawFwd: 0, flail: true };
    case 'attack': return { rot: 0.02, sx: 1.02, sy: 0.98, bodyY: s * 2, paddle: 0.4, tailLift: -6, tailWave: 8, tailCurl: 0, mouth: 'open', pawFwd: 0.6 + 0.4 * Math.abs(s), swipe: true };
    case 'hurt': return { rot: 0.1 * s, sx: 1.08, sy: 0.9, bodyY: 5 + s * 2, paddle: 0.2, tailLift: 24, tailWave: 4, tailCurl: 0.9, mouth: 'frown', pawFwd: 0, hurt: true };
    default: return { rot: 0, sx: 1, sy: 1, bodyY: s * 3, paddle: 0.35, tailLift: 4, tailWave: 8, tailCurl: 0.2, mouth: 'smile', pawFwd: 0 };
  }
}

/** Bushy ringed tail: alternating fur/dark bands along a wavy centre line, trailing behind the body. */
function tail(p, phase, pal) {
  const pts = [], N = 9;
  for (let k = 0; k <= N; k++) {
    const t = k / N;
    const x = -64 - t * 96;
    const y = 18 + p.tailLift * t + Math.sin(t * Math.PI * 2 * 0.8 + phase) * p.tailWave * t + p.tailCurl * 40 * t * t;
    pts.push([x, y, 15 + 17 * Math.sin(Math.min(1, t * 1.15) * Math.PI * 0.62) - t * 5]);
  }
  const normal = k => {
    const a = pts[Math.max(0, k - 1)], b = pts[Math.min(N, k + 1)];
    const dx = b[0] - a[0], dy = b[1] - a[1], n = Math.hypot(dx, dy) || 1;
    return [-dy / n, dx / n];
  };
  const edge = (k, sign) => { const [nx, ny] = normal(k); const [x, y, r] = pts[k]; return [x + nx * r * sign, y + ny * r * sign]; };
  const fmt = a => a.map(([x, y]) => `${f(x)} ${f(y)}`).join(' L');
  const outline = [...pts.map((_, k) => edge(k, 1)), ...pts.map((_, k) => edge(k, -1)).reverse()];
  let out = `<path fill="${pal.fur}" stroke="${pal.dark}" stroke-width="3" stroke-linejoin="round" d="M${fmt(outline)} Z"/>`;
  for (let k = 0; k < N; k++) {
    if (k % 2 === 0 && k > 0) continue;
    const band = [edge(k, 1), edge(k + 1, 1), edge(k + 1, -1), edge(k, -1)];
    out += `<path fill="${k === N - 1 ? pal.dark : (k % 2 ? pal.dark : pal.fur)}" d="M${fmt(band)} Z"/>`;
  }
  // Tip is always dark; lighter highlight stripe along the top for fluff.
  const tipBand = [edge(N - 1, 1), edge(N, 1), edge(N, -1), edge(N - 1, -1)];
  out += `<path fill="${pal.dark}" d="M${fmt(tipBand)} Z"/>`;
  return out;
}

function paw(x, y, angle, pal, claws = false) {
  return `<g transform="translate(${f(x)} ${f(y)}) rotate(${f(angle)})"><ellipse cx="0" cy="12" rx="9" ry="16" fill="${pal.dark}" stroke="${pal.dark}" stroke-width="2"/>` +
    `<ellipse cx="0" cy="22" rx="9" ry="7" fill="${pal.dark}"/>${claws ? [-5, 0, 5].map(dx => `<path d="M${dx} 26 L${dx + 1.5} 35" stroke="${pal.light}" stroke-width="2.4" stroke-linecap="round"/>`).join('') : ''}</g>`;
}

function head(p, pal) {
  const eyeX = 82, eyeY = -14;
  const eyes = p.hurt
    ? [[eyeX, eyeY], [eyeX - 30, eyeY - 2]].map(([x, y]) => `<path d="M${x - 6} ${y - 6} L${x + 6} ${y + 6} M${x + 6} ${y - 6} L${x - 6} ${y + 6}" stroke="${pal.belly}" stroke-width="3.5" stroke-linecap="round"/>`).join('')
    : `<ellipse cx="${eyeX}" cy="${eyeY}" rx="8.5" ry="10.5" fill="#fff8ee"/><ellipse cx="${eyeX + 2.5}" cy="${eyeY + 1}" rx="5" ry="6.5" fill="${pal.nose}"/><circle cx="${eyeX + 4}" cy="${eyeY - 2}" r="2" fill="#fff"/>` +
      `<ellipse cx="${eyeX - 30}" cy="${eyeY - 2}" rx="6.5" ry="8.5" fill="#fff8ee"/><ellipse cx="${eyeX - 28}" cy="${eyeY - 1}" rx="3.8" ry="5.3" fill="${pal.nose}"/><circle cx="${eyeX - 27}" cy="${eyeY - 3}" r="1.6" fill="#fff"/>`;
  const mouth = p.mouth === 'open'
    ? `<path d="M104 14 Q116 34 130 14 Z" fill="${pal.dark}"/><path d="M110 18 Q116 28 124 18 Z" fill="${pal.ear}"/>`
    : p.mouth === 'frown'
      ? `<path d="M104 22 Q116 12 130 22" fill="none" stroke="${pal.dark}" stroke-width="3.5" stroke-linecap="round"/>`
      : `<path d="M104 14 Q116 28 130 14" fill="none" stroke="${pal.dark}" stroke-width="3.5" stroke-linecap="round"/>`;
  return `<path d="M30 -38 L40 -76 L70 -50 Z" fill="${pal.fur}" stroke="${pal.dark}" stroke-width="3" stroke-linejoin="round"/><path d="M40 -46 L45 -64 L58 -52 Z" fill="${pal.ear}"/>` +
    `<path d="M84 -50 L104 -80 L116 -44 Z" fill="${pal.fur}" stroke="${pal.dark}" stroke-width="3" stroke-linejoin="round"/><path d="M96 -52 L104 -68 L108 -50 Z" fill="${pal.ear}"/>` +
    `<ellipse cx="68" cy="-12" rx="54" ry="44" fill="${pal.fur}" stroke="${pal.dark}" stroke-width="3"/>` +
    `<ellipse cx="102" cy="4" rx="28" ry="20" fill="${pal.belly}" stroke="${pal.dark}" stroke-width="3"/>` +
    // White brow patch, then the dark bandit mask across the eyes.
    `<ellipse cx="74" cy="-40" rx="24" ry="9" fill="${pal.belly}" opacity=".9"/>` +
    `<path d="M32 -16 Q52 -38 84 -32 Q112 -28 118 -6 Q96 4 70 2 Q46 6 32 -16 Z" fill="${pal.dark}"/>` +
    eyes +
    `<ellipse cx="126" cy="-2" rx="9" ry="7" fill="${pal.nose}"/><ellipse cx="124" cy="-4" rx="3" ry="2" fill="#fff" opacity=".5"/>` + mouth +
    `<path d="M92 24 L84 30 M98 25 L92 33" stroke="${pal.dark}" stroke-width="2" stroke-linecap="round" opacity=".55"/>`;
}

function frame(state, col, pal) {
  const phase = (col / COLUMNS) * Math.PI * 2;
  const p = pose(state, phase);
  const swing = Math.sin(phase) * 22 * p.paddle;
  const flail = p.flail ? Math.sin(phase * 2) * 12 : 0;
  const rear = paw(-34, 50, swing + 8, pal) + paw(-6, 54, -swing - 6, pal);
  const frontBack = paw(36, 50, -swing - 10 + flail, pal);
  const frontNear = p.swipe
    ? `<g transform="translate(${f(60 + p.pawFwd * 28)} ${f(36 - p.pawFwd * 10)})"><g transform="rotate(${f(-70 + 18 * Math.sin(phase * 2))})">${paw(0, 0, 0, pal, true).replace('rotate(0)', 'rotate(0)')}</g></g>` +
      `<path d="M148 20 Q168 4 164 -18" fill="none" stroke="${pal.light}" stroke-width="4" stroke-linecap="round" opacity=".8"/>`
    : paw(62, 48, swing * 0.8 + flail, pal);
  const body = `<ellipse cx="-8" cy="22" rx="72" ry="42" fill="${pal.fur}" stroke="${pal.dark}" stroke-width="3"/>` +
    `<ellipse cx="6" cy="40" rx="48" ry="20" fill="${pal.belly}" opacity=".95"/>` +
    [[-40, 4], [-20, -6], [4, -10]].map(([x, y]) => `<path d="M${x} ${y} q8 10 0 22" fill="none" stroke="${pal.dark}" stroke-width="3" stroke-linecap="round" opacity=".3"/>`).join('');
  return `<svg x="${col * W}" y="${STATES.indexOf(state) * H}" width="${W}" height="${H}" viewBox="-192 -128 ${W} ${H}">` +
    `<g transform="translate(0 ${f(p.bodyY - 2)}) rotate(${f((p.rot * 180) / Math.PI)}) scale(${p.sx} ${p.sy})">` +
    `${tail(p, phase, pal)}${rear}${frontBack}${body}${head(p, pal)}${frontNear}</g></svg>`;
}

function sheet(id) {
  const pal = PALETTES[id];
  const cells = STATES.flatMap(state => Array.from({ length: COLUMNS }, (_, col) => frame(state, col, pal)));
  return `<?xml version="1.0" encoding="UTF-8"?>\n<svg xmlns="http://www.w3.org/2000/svg" width="${W * COLUMNS}" height="${H * STATES.length}" viewBox="0 0 ${W * COLUMNS} ${H * STATES.length}">\n` +
    `<title>Raccoon sprite sheet (${id}): rows ${STATES.join(', ')}; ${COLUMNS} frames each</title>\n` + cells.join('\n') + '\n</svg>\n';
}

const dir = path.dirname(fileURLToPath(import.meta.url));
for (const id of Object.keys(PALETTES)) writeFileSync(path.join(dir, `sheet-${id}.svg`), sheet(id));
console.log(`wrote ${Object.keys(PALETTES).length} raccoon sheets to ${dir}`);

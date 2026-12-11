// Generates the octopus sprite sheets (one per palette) as transparent SVG.
//   node src/assets/characters/octopus/generate-sheets.mjs
// Layout (must match src/player/characterManifests.js): 4 columns x 6 rows of 384 x 256 frames.
// Rows: idle, swim, jump, fall, attack, hurt. The octopus faces right; the game mirrors it.
import { writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import path from 'node:path';

const W = 384, H = 256, COLUMNS = 4;
const STATES = ['idle', 'swim', 'jump', 'fall', 'attack', 'hurt'];
const PALETTES = {
  classic: { mantle: '#ff7a4d', light: '#ffb27a', dark: '#c9475a', tent: '#f2625a', sucker: '#ffe3cc', eye: '#2c2234' },
  midnight: { mantle: '#4f63d8', light: '#8ea0ff', dark: '#2c3a96', tent: '#4153c4', sucker: '#dfe6ff', eye: '#141a3a' },
  teal: { mantle: '#17b6a6', light: '#6fe9d3', dark: '#0b6e75', tent: '#10948f', sucker: '#e1fff8', eye: '#082a30' },
  rose: { mantle: '#e86aa0', light: '#ffa9cb', dark: '#a73b72', tent: '#d4558c', sucker: '#ffe6f0', eye: '#3a1328' },
  gold: { mantle: '#f2b632', light: '#ffe07a', dark: '#b4801a', tent: '#e09b22', sucker: '#fff4cf', eye: '#3a2808' }
};

const f = n => Math.round(n * 100) / 100;

/** Pose parameters per state: where tentacles point and how the body is shaped. */
function pose(state, phase) {
  const s = Math.sin(phase), c = Math.cos(phase);
  switch (state) {
    case 'swim': return { dirX: -1, dirY: 0.25, len: 92, amp: 16, speed: 1, spread: 0.5, bodyY: s * 3, rot: -0.05, sx: 1.06, sy: 0.94, mouth: 'smile' };
    case 'jump': return { dirX: -0.25, dirY: 1, len: 78, amp: 6, speed: 1, spread: 0.18, bodyY: 2 + s * 2, rot: -0.12, sx: 0.94, sy: 1.04, mouth: 'smile' };
    case 'fall': return { dirX: 0, dirY: -0.2, len: 78, amp: 12, speed: 1.4, spread: 1.15, bodyY: 0 + c * 2, rot: 0.1, sx: 1.04, sy: 0.96, mouth: 'open' };
    case 'attack': return { dirX: -0.2, dirY: 1, len: 70, amp: 10, speed: 1.2, spread: 0.7, bodyY: s * 2, rot: 0.02, sx: 1, sy: 1, mouth: 'open', thrust: true, thrustAmt: 0.55 + 0.45 * Math.abs(s) };
    case 'hurt': return { dirX: -0.1, dirY: 1, len: 52, amp: 9, speed: 2.5, spread: 0.55, bodyY: 4 + s * 2, rot: 0.2 * s, sx: 1.1, sy: 0.88, mouth: 'frown', hurt: true };
    default: return { dirX: -0.1, dirY: 1, len: 74, amp: 9, speed: 1, spread: 0.6, bodyY: s * 3, rot: 0, sx: 1, sy: 1, mouth: 'smile' };
  }
}

/** One tapered tentacle as a filled polygon plus its suckers. */
function tentacle(i, p, phase, pal) {
  const baseX = -30 + i * 14, baseY = 34 - Math.abs(i - 3.5) * 1.2;
  // Normalised direction; `spread` fans the arms out from the centre line.
  let dx = p.dirX + (i - 3.5) * 0.16 * p.spread, dy = p.dirY - Math.abs(i - 3.5) * 0.05 * p.spread;
  let len = p.len * (0.82 + ((i * 37) % 5) * 0.06);
  if (p.thrust && i >= 5) { dx = 1; dy = -0.1 + (i - 5) * 0.18; len = 92 * p.thrustAmt + 28; }
  const norm = Math.hypot(dx, dy) || 1; dx /= norm; dy /= norm;
  const nx = -dy, ny = dx;
  const left = [], right = [], dots = [];
  const steps = 16;
  for (let k = 0; k <= steps; k++) {
    const t = k / steps;
    const wave = Math.sin(t * Math.PI * 2 * 0.9 + phase * p.speed + i * 0.75) * p.amp * t;
    const curl = p.hurt ? Math.sin(t * 5 + i) * 6 * t : 0;
    const cx = baseX + dx * len * t + nx * (wave + curl);
    const cy = baseY + dy * len * t + ny * (wave + curl);
    const half = (1 - t) * 10.5 + 2.2;
    left.push([cx + nx * half, cy + ny * half]);
    right.push([cx - nx * half, cy - ny * half]);
    if (k > 2 && k < steps - 1 && k % 3 === 0) dots.push([cx, cy, Math.max(1.4, half * 0.34)]);
  }
  const poly = [...left, ...right.reverse()].map(([x, y]) => `${f(x)} ${f(y)}`).join(' L');
  const shade = i % 2 ? pal.tent : pal.dark;
  return `<path fill="${shade}" stroke="${pal.dark}" stroke-width="1.5" stroke-linejoin="round" d="M${poly} Z"/>` +
    dots.map(([x, y, r]) => `<circle cx="${f(x)}" cy="${f(y)}" r="${f(r)}" fill="${pal.sucker}" opacity=".85"/>`).join('');
}

function face(p, pal) {
  if (p.hurt) {
    const cross = (x, y) => `<path d="M${x - 8} ${y - 8} L${x + 8} ${y + 8} M${x + 8} ${y - 8} L${x - 8} ${y + 8}" stroke="${pal.eye}" stroke-width="4" stroke-linecap="round"/>`;
    return cross(62, -6) + cross(26, -2) +
      `<path d="M62 30 Q72 22 84 30" fill="none" stroke="${pal.dark}" stroke-width="3.5" stroke-linecap="round"/>`;
  }
  const eye = (x, y, rx, ry) => `<ellipse cx="${x}" cy="${y}" rx="${rx}" ry="${ry}" fill="#fff8ee"/><ellipse cx="${x + rx * 0.3}" cy="${y + 1}" rx="${rx * 0.55}" ry="${ry * 0.6}" fill="${pal.eye}"/><circle cx="${x + rx * 0.45}" cy="${y - ry * 0.3}" r="${rx * 0.2}" fill="#fff"/>`;
  const mouth = p.mouth === 'open'
    ? `<ellipse cx="76" cy="30" rx="9" ry="10" fill="${pal.dark}"/><ellipse cx="76" cy="34" rx="5" ry="4" fill="${pal.light}" opacity=".8"/>`
    : `<path d="M64 29 Q74 38 86 28" fill="none" stroke="${pal.dark}" stroke-width="3.5" stroke-linecap="round"/>`;
  return eye(62, -8, 16, 20) + eye(27, -4, 12, 16) + mouth +
    `<ellipse cx="52" cy="22" rx="7" ry="4" fill="${pal.light}" opacity=".45"/>`;
}

function frame(state, col, pal) {
  const phase = (col / COLUMNS) * Math.PI * 2;
  const p = pose(state, phase);
  const tentacles = [0, 7, 1, 6, 2, 5, 3, 4].map(i => tentacle(i, p, phase, pal)).join('');
  const mantle =
    `<ellipse cx="12" cy="-20" rx="58" ry="68" fill="url(#m-${pal.id})" stroke="${pal.dark}" stroke-width="2.5" transform="rotate(-8 12 -20)"/>` +
    `<ellipse cx="40" cy="14" rx="56" ry="38" fill="${pal.mantle}" stroke="${pal.dark}" stroke-width="2.5"/>` +
    `<ellipse cx="40" cy="8" rx="48" ry="27" fill="${pal.mantle}"/>` +
    `<ellipse cx="-8" cy="-60" rx="22" ry="11" fill="${pal.light}" opacity=".55" transform="rotate(-25 -8 -60)"/>` +
    [[-22, -34, 6], [-4, -8, 4.5], [-32, -6, 4], [8, -50, 3.5]].map(([x, y, r]) => `<circle cx="${x}" cy="${y}" r="${r}" fill="${pal.dark}" opacity=".35"/>`).join('');
  const ink = state === 'attack'
    ? [[116, 30, 7], [136, 22, 5], [152, 36, 3.5]].map(([x, y, r]) => `<circle cx="${x}" cy="${y}" r="${r}" fill="${pal.light}" opacity=".7" stroke="${pal.dark}" stroke-width="1"/>`).join('')
    : '';
  const x = (col * W), y = STATES.indexOf(state) * H;
  return `<svg x="${x}" y="${y}" width="${W}" height="${H}" viewBox="-192 -128 ${W} ${H}">` +
    `<g transform="translate(0 ${f(p.bodyY - 14)}) rotate(${f((p.rot * 180) / Math.PI)}) scale(${p.sx} ${p.sy})">${tentacles}${mantle}${face(p, pal)}${ink}</g></svg>`;
}

function sheet(id) {
  const pal = { id, ...PALETTES[id] };
  const rows = STATES.flatMap(state => Array.from({ length: COLUMNS }, (_, col) => frame(state, col, pal)));
  return `<?xml version="1.0" encoding="UTF-8"?>\n<svg xmlns="http://www.w3.org/2000/svg" width="${W * COLUMNS}" height="${H * STATES.length}" viewBox="0 0 ${W * COLUMNS} ${H * STATES.length}">\n` +
    `<title>Octopus sprite sheet (${id}): rows ${STATES.join(', ')}; ${COLUMNS} frames each</title>\n` +
    `<defs><radialGradient id="m-${id}" cx="35%" cy="25%" r="85%"><stop offset="0" stop-color="${pal.light}"/><stop offset=".55" stop-color="${pal.mantle}"/><stop offset="1" stop-color="${pal.dark}"/></radialGradient></defs>\n` +
    rows.join('\n') + '\n</svg>\n';
}

const dir = path.dirname(fileURLToPath(import.meta.url));
for (const id of Object.keys(PALETTES)) writeFileSync(path.join(dir, `sheet-${id}.svg`), sheet(id));
console.log(`wrote ${Object.keys(PALETTES).length} octopus sheets to ${dir}`);

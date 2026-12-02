// Generates the orca sprite sheets (one per palette) as transparent SVG.
//   node src/assets/characters/orca/generate-sheets.mjs
// Layout (must match src/player/characterManifests.js): 4 columns x 7 rows of 384 x 256 frames.
// Rows: idle, swim, swimUp, swimDown, attack, hurt, victory. The orca faces right; the game mirrors it.
import { writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import path from 'node:path';

const W = 384, H = 256, COLUMNS = 4;
const STATES = ['idle', 'swim', 'swimUp', 'swimDown', 'attack', 'hurt', 'victory'];
const PALETTES = {
  classic: { body: '#101820', belly: '#f7f8f4', patch: '#f4f7f5', fin: '#0a1119', eye: '#07111a', accent: '#9beaff' },
  midnight: { body: '#142d50', belly: '#eaf6ff', patch: '#dcecff', fin: '#0a1d38', eye: '#07111a', accent: '#7bbcff' },
  teal: { body: '#075b62', belly: '#eafff9', patch: '#e5fff9', fin: '#06444d', eye: '#062d35', accent: '#7ef4df' },
  rose: { body: '#553448', belly: '#fff3f5', patch: '#ffe9f0', fin: '#392433', eye: '#20131b', accent: '#ffb4d0' },
  gold: { body: '#56451b', belly: '#fff9df', patch: '#fff3c2', fin: '#382c0f', eye: '#171205', accent: '#ffdf71' }
};

const f = n => Math.round(n * 100) / 100;

function pose(state, phase) {
  const s = Math.sin(phase), c = Math.cos(phase);
  switch (state) {
    case 'swim': return { rot: -0.03, sx: 1.03, sy: 0.97, y: s * 3, tail: s * 0.4, flipper: s * 14, mouth: 'smile' };
    case 'swimUp': return { rot: -0.32, sx: 1, sy: 1, y: 6 + s * 2, tail: s * 0.35, flipper: 24 + s * 8, mouth: 'smile' };
    case 'swimDown': return { rot: 0.3, sx: 1, sy: 1, y: -6 + s * 2, tail: s * 0.35, flipper: -16 + s * 8, mouth: 'smile' };
    case 'attack': return { rot: 0.02, sx: 1.02, sy: 0.98, y: s * 2, tail: s * 0.3, flipper: 6, mouth: 'open', sonar: true, lunge: 4 + 6 * Math.abs(s) };
    case 'hurt': return { rot: 0.14 * s, sx: 1.03, sy: 0.92, y: 6 + s * 2, tail: 0.3 + s * 0.1, flipper: 26, mouth: 'frown', hurt: true };
    case 'victory': return { rot: -0.34 + s * 0.04, sx: 1, sy: 1, y: -4 + c * 4, tail: s * 0.45, flipper: -40 + s * 22, mouth: 'grin', sparkle: true };
    default: return { rot: 0, sx: 1, sy: 1, y: s * 3, tail: s * 0.22, flipper: s * 6, mouth: 'smile' };
  }
}

const star = (x, y, r, fill) => `<path d="M${x} ${y - r} L${x + r * .3} ${y - r * .3} L${x + r} ${y} L${x + r * .3} ${y + r * .3} L${x} ${y + r} L${x - r * .3} ${y + r * .3} L${x - r} ${y} L${x - r * .3} ${y - r * .3} Z" fill="${fill}"/>`;

function frame(state, col, pal) {
  const phase = (col / COLUMNS) * Math.PI * 2;
  const p = pose(state, phase);
  const stroke = `stroke="${pal.fin}" stroke-width="3" stroke-linejoin="round"`;
  const lunge = p.lunge ?? 0;
  const flukes = `<g transform="rotate(${f((p.tail * 180) / Math.PI)} -108 0)"><path fill="${pal.body}" ${stroke} d="M-100 0 C-124 -18 -148 -36 -172 -38 C-162 -16 -158 -5 -156 0 C-158 5 -162 16 -172 38 C-148 36 -124 18 -100 0 Z"/><path d="M-130 -6 C-142 -12 -152 -20 -160 -28" stroke="${pal.fin}" stroke-width="2" opacity=".35" fill="none"/></g>`;
  const dorsal = `<path fill="${pal.fin}" ${stroke} d="M26 -52 C20 -92 6 -108 -6 -114 C-8 -92 -20 -68 -32 -50 Z"/>`;
  const body = `<path fill="${pal.body}" ${stroke} d="M${128 + lunge} 4 C${116 + lunge} -34 70 -58 8 -58 C-52 -58 -92 -32 -110 -6 L-110 6 C-92 32 -52 52 8 54 C70 54 116 36 ${128 + lunge} 4 Z"/>`;
  const belly = `<path fill="${pal.belly}" d="M${124 + lunge} 12 C108 38 68 52 8 52 C-40 50 -78 34 -98 10 C-70 20 -30 28 22 26 C70 24 102 18 ${124 + lunge} 12 Z"/>`;
  const saddle = `<ellipse cx="-24" cy="-36" rx="28" ry="9" fill="${pal.patch}" opacity=".5" transform="rotate(-8 -24 -36)"/>`;
  const eyePatch = `<ellipse cx="84" cy="-16" rx="26" ry="11" fill="${pal.patch}" transform="rotate(-20 84 -16)"/>`;
  const eye = p.hurt
    ? `<path d="M88 -26 L108 -6 M108 -26 L88 -6" stroke="${pal.eye}" stroke-width="4.5" stroke-linecap="round"/>`
    : `<circle cx="100" cy="-14" r="10" fill="#fff"/><circle cx="103" cy="-13" r="6.5" fill="${pal.eye}"/><circle cx="105" cy="-16" r="2.4" fill="#fff"/>`;
  const mx = 128 + lunge;
  const mouth = ({
    open: `<path d="M${mx - 4} 8 Q${mx - 34} 14 ${mx - 62} 6 Q${mx - 36} 40 ${mx - 4} 8 Z" fill="${pal.fin}"/><path d="M${mx - 14} 22 Q${mx - 34} 30 ${mx - 50} 16 Q${mx - 34} 14 ${mx - 14} 22 Z" fill="#f07f8f"/>`,
    frown: `<path d="M${mx - 8} 20 Q${mx - 36} 8 ${mx - 62} 18" fill="none" stroke="${pal.fin}" stroke-width="3.5" stroke-linecap="round"/>`,
    grin: `<path d="M${mx - 4} 6 Q${mx - 38} 38 ${mx - 66} 8" fill="none" stroke="${pal.fin}" stroke-width="4" stroke-linecap="round"/>`
  })[p.mouth] ?? `<path d="M${mx - 4} 6 Q${mx - 34} 24 ${mx - 62} 10" fill="none" stroke="${pal.fin}" stroke-width="3.5" stroke-linecap="round"/>`;
  const flipper = `<g transform="rotate(${f(p.flipper)} 36 30)"><path fill="${pal.fin}" ${stroke} d="M56 28 C78 56 64 84 38 96 C38 68 24 48 14 34 Z"/></g>`;
  const extras =
    (p.sonar ? [30, 54, 78].map((r, i) => `<path d="M${136 + lunge + i * 10} ${-r * .5} Q${148 + lunge + i * 10} 0 ${136 + lunge + i * 10} ${r * .5}" fill="none" stroke="${pal.accent}" stroke-width="4" stroke-linecap="round" opacity="${f(0.85 - i * 0.22)}"/>`).join('') : '') +
    (p.sparkle ? star(150, -84, 12, pal.accent) + star(-96, -88, 9, pal.accent) + star(170, -40, 7, '#fff') : '') +
    (p.hurt ? `<circle cx="126" cy="-52" r="6" fill="none" stroke="${pal.accent}" stroke-width="2.5"/><circle cx="146" cy="-70" r="9" fill="none" stroke="${pal.accent}" stroke-width="2.5"/>` : '');
  const x = col * W, y = STATES.indexOf(state) * H;
  return `<svg x="${x}" y="${y}" width="${W}" height="${H}" viewBox="-192 -128 ${W} ${H}">` +
    `<g transform="translate(0 ${f(p.y)}) rotate(${f((p.rot * 180) / Math.PI)}) scale(${p.sx} ${p.sy})">${flukes}${dorsal}${body}${belly}${saddle}${eyePatch}${eye}${mouth}${flipper}</g>${extras}</svg>`;
}

function sheet(id) {
  const pal = PALETTES[id];
  const cells = STATES.flatMap(state => Array.from({ length: COLUMNS }, (_, col) => frame(state, col, pal)));
  return `<?xml version="1.0" encoding="UTF-8"?>\n<svg xmlns="http://www.w3.org/2000/svg" width="${W * COLUMNS}" height="${H * STATES.length}" viewBox="0 0 ${W * COLUMNS} ${H * STATES.length}">\n` +
    `<title>Orca sprite sheet (${id}): rows ${STATES.join(', ')}; ${COLUMNS} frames each</title>\n` + cells.join('\n') + '\n</svg>\n';
}

const dir = path.dirname(fileURLToPath(import.meta.url));
for (const id of Object.keys(PALETTES)) writeFileSync(path.join(dir, `sheet-${id}.svg`), sheet(id));
console.log(`wrote ${Object.keys(PALETTES).length} orca sheets to ${dir}`);

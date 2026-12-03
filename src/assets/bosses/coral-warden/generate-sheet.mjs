#!/usr/bin/env node
/**
 * Generates sheet.svg for the Coral Warden (world 1 boss) on the BOSS sprite template:
 * 4 columns x 6 rows of 512 x 512 frames (2048 x 3072), boss facing right, body centred.
 * Rows: idle, move, telegraph, attack, hurt, defeat (see docs/BOSS_SPRITES.md).
 *
 *   node src/assets/bosses/coral-warden/generate-sheet.mjs
 *
 * The artwork is the former procedural "brute" drawing, baked into frames. It is a placeholder
 * you can replace with hand-made or AI-generated art on the same grid. Not needed at runtime.
 */
import { writeFile, mkdir } from 'node:fs/promises';
import { resolve, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

const FS = 512, COLS = 4;
const STATES = ['idle', 'move', 'telegraph', 'attack', 'hurt', 'defeat'];
// Body box = the boss hitbox (96 x 92 game units) scaled so its long side is 5/8 of the frame.
const W = FS * 5 / 8, H = W * 92 / 96, hw = W / 2, hh = H / 2, K = W / 96, TAU = Math.PI * 2;
// Variants reuse the drawing with their own palette: `node generate-sheet.mjs ascendant`.
const VARIANTS = { ascendant: { id: 'coral-warden-ascendant', COLOUR: '#672c62', ACCENT: '#ffb86b', EYE: '#fff2a6', tide: true } };
const VARIANT = VARIANTS[process.argv[2]];
const { COLOUR, ACCENT, EYE } = { COLOUR: '#b03a2e', ACCENT: '#e67e22', EYE: '#ffd166', ...VARIANT };
const n = v => Math.round(v * 100) / 100;
const deg = r => n(r * 180 / Math.PI);
const mix = (hex, other, t) => {
  const a = parseInt(hex.slice(1), 16), b = parseInt(other.slice(1), 16);
  const ch = s => Math.round(((a >> s) & 255) * (1 - t) + ((b >> s) & 255) * t);
  return '#' + [16, 8, 0].map(s => ch(s).toString(16).padStart(2, '0')).join('');
};
const pts = list => list.map(([x, y]) => `${n(x)},${n(y)}`).join(' ');

function pose(state, i) {
  const p = i / COLS * TAU, s = Math.sin(p);
  const base = { dx: 0, dy: 0, sx: 1, sy: 1, rot: 0, pl: .1, pr: .1, crown: 0, eyes: 'open', mouth: false, glow: 0, ember: 0, tint: 0, cracks: 0, shards: 0 };
  switch (state) {
    case 'idle': return { ...base, dy: s * 6, sx: 1 + s * .012, sy: 1 - s * .012, pl: .1 + s * .05, pr: .1 + s * .05, crown: s * .03 };
    case 'move': return { ...base, dy: -Math.abs(s) * 10, rot: s * .03, pl: .1 + Math.max(0, s) * .18, pr: .1 + Math.max(0, -s) * .18, crown: s * .05 };
    case 'telegraph': return { ...base, sx: [1.02, 1.04, 1.05, 1.06][i], sy: [.97, .94, .92, .91][i], dy: [4, 8, 11, 12][i], pl: [.25, .4, .55, .65][i], pr: [.25, .4, .55, .65][i], glow: [.2, .45, .7, 1][i], eyes: 'wide', crown: [.02, .04, .06, .08][i] };
    case 'attack': return [
      { ...base, sx: .97, sy: 1.04, dy: -6, mouth: true, pl: .1, pr: .1, eyes: 'wide' },
      { ...base, sx: .95, sy: 1.06, dy: -8, mouth: true, pl: -.12, pr: -.12, ember: 1, eyes: 'wide' },
      { ...base, sx: 1.01, sy: 1.02, dy: -4, mouth: true, pl: .05, pr: .05, ember: .5 },
      { ...base, dy: 2 }
    ][i];
    case 'hurt': return { ...base, dx: [-14, 10, -6, 3][i], rot: [-.1, .08, -.05, .03][i], sy: .97, eyes: 'squint', mouth: true, tint: [.5, .4, .25, .1][i], pl: .3, pr: .3 };
    case 'defeat': return { ...base, dx: [0, -4, 4, 0][i], dy: [4, 16, 34, 62][i], rot: [0, .06, .12, .2][i], sy: [.98, .93, .85, .7][i], sx: [1, 1.02, 1.05, 1.1][i], eyes: 'x', mouth: true, tint: [.1, .2, .3, .4][i], cracks: i + 1, shards: i >= 2 ? i - 1 : 0, pl: .35, pr: .35 };
    default: throw new Error(state);
  }
}

function boss(q) {
  const body = mix(COLOUR, '#ffffff', q.tint), detail = mix(ACCENT, '#ffffff', q.tint * .6);
  const sw = n(3 * K), o = [];
  const poly = (list, fill, extra = '') => `<polygon points="${pts(list)}" fill="${fill}" stroke="${detail}" stroke-width="${sw}" stroke-linejoin="round" ${extra}/>`;
  // Pincers behind the body.
  for (const [side, open] of [[-1, q.pl], [1, q.pr]]) {
    o.push(`<g transform="translate(${n(side * hw * .72)} ${n(hh * .05)}) rotate(${deg(side * open)})"><line x1="0" y1="0" x2="${n(side * hw * .28)}" y2="${n(hh * .22)}" stroke="${detail}" stroke-width="${n(5 * K)}" stroke-linecap="round"/>${poly([[side * hw * .2, hh * .12], [side * hw * .48, hh * .02], [side * hw * .42, hh * .34]], detail)}</g>`);
  }
  // Shoulder spikes.
  o.push(poly([[-hw * .72, -hh * .08], [-hw - 12 * K, -hh * .55], [-hw - 18 * K, -hh * .25], [-hw * .78, hh * .18]], detail));
  o.push(poly([[hw * .72, -hh * .08], [hw + 12 * K, -hh * .55], [hw + 18 * K, -hh * .25], [hw * .78, hh * .18]], detail));
  // Shell body and brow crest.
  o.push(poly([[-hw * .72, -hh * .42], [-hw * .48, -hh * .82], [0, -hh * .96], [hw * .48, -hh * .82], [hw * .72, -hh * .42], [hw * .65, hh * .52], [0, hh * .78], [-hw * .65, hh * .52]], body));
  o.push(poly([[-hw * .52, -hh * .65], [-hw * .22, -hh * .94], [0, -hh * .68], [hw * .22, -hh * .94], [hw * .52, -hh * .65], [0, -hh * .48]], detail));
  for (const side of [-1, 1]) o.push(poly([[side * hw * .55, hh * .2], [side * hw * .92, hh * .48], [side * hw * .7, hh * .64], [side * hw * .42, hh * .48]], body));
  // Material pass: top light, inner glow, pores, growth ring.
  o.push(`<ellipse cx="0" cy="0" rx="${n(hw * .78)}" ry="${n(hh * .78)}" fill="url(#enamel)"/>`);
  o.push(`<ellipse cx="0" cy="${n(-hh * .1)}" rx="${n(hw * .62)}" ry="${n(hw * .62)}" fill="url(#core)"/>`);
  for (let i = 0; i < 12; i++) { const a = i * TAU / 12; o.push(`<circle cx="${n(Math.cos(a) * hw * .43)}" cy="${n(Math.sin(a) * hh * .43)}" r="${n((1.7 + (i % 3) * .45) * K)}" fill="#ffeecd" fill-opacity=".5"/>`); }
  o.push(`<path d="M${n(-hw * .36 * Math.cos(.4))} ${n(-hh * .04 - hh * .34 * .9)} A${n(hw * .36)} ${n(hh * .34)} 0 0 1 ${n(hw * .36 * Math.cos(.4))} ${n(-hh * .04 - hh * .34 * .9)}" fill="none" stroke="#fff0d2" stroke-opacity=".32" stroke-width="${n(1.6 * K)}"/>`);
  // Crown of branching coral with a pearl (the Coral Warden's signature).
  o.push(`<g transform="rotate(${deg(q.crown)} 0 ${n(-hh * .7)})">${poly([[-hw * .36, -hh * .7], [-hw * .53, -hh * 1.22], [-hw * .25, -hh * .98], [-hw * .1, -hh * 1.3], [0, -hh * .88], [hw * .16, -hh * 1.27], [hw * .28, -hh * .96], [hw * .52, -hh * 1.18], [hw * .36, -hh * .68]], detail)}<circle cx="0" cy="${n(-hh * .78)}" r="${n(5 * K * (1 + q.glow * .7))}" fill="${q.glow > .5 ? '#ffffff' : '#fff0c2'}"/></g>`);
  // Face.
  const ex = [[-W * .18, -.18], [W * .12, .18]], ey = -hh * .2;
  for (const [x, r] of ex) {
    if (q.eyes === 'squint') o.push(`<path d="M${n(x - 7 * K)} ${n(ey)} L${n(x + 7 * K)} ${n(ey - 2 * K)}" stroke="#17212b" stroke-width="${n(3 * K)}" stroke-linecap="round"/>`);
    else if (q.eyes === 'x') o.push(`<path d="M${n(x - 5 * K)} ${n(ey - 5 * K)} L${n(x + 5 * K)} ${n(ey + 5 * K)} M${n(x + 5 * K)} ${n(ey - 5 * K)} L${n(x - 5 * K)} ${n(ey + 5 * K)}" stroke="#17212b" stroke-width="${n(2.6 * K)}" stroke-linecap="round"/>`);
    else {
      const big = q.eyes === 'wide' ? 1.25 : 1;
      o.push(`<ellipse cx="${n(x)}" cy="${n(ey)}" rx="${n(7 * K * big)}" ry="${n(10 * K * big)}" transform="rotate(${deg(r)} ${n(x)} ${n(ey)})" fill="${EYE}"/><circle cx="${n(x + K)}" cy="${n(ey)}" r="${n(3 * K * (q.eyes === 'wide' ? .8 : 1))}" fill="#17212b"/>`);
    }
  }
  const my = hh * .22;
  o.push(q.mouth
    ? `<path d="M${n(-hw * .28)} ${n(my)} Q0 ${n(hh * .62)} ${n(hw * .28)} ${n(my)} Z" fill="#3a0f0c" stroke="#17212b" stroke-width="${n(3 * K)}" stroke-linejoin="round"/>`
    : `<path d="M${n(-hw * .28)} ${n(my)} Q0 ${n(hh * .43)} ${n(hw * .28)} ${n(my)}" fill="none" stroke="#17212b" stroke-width="${n(3 * K)}" stroke-linecap="round"/>`);
  o.push(`<polygon points="${pts([[-hw * .12, hh * .25], [-hw * .06, hh * .38], [0, hh * .26], [hw * .06, hh * .38], [hw * .12, hh * .25]])}" fill="#f7f2dc"/>`);
  // Crown of Tides: two wave rings around the shell (Ascendant only).
  if (VARIANT?.tide) for (const r of [1.02, 1.18]) o.push(`<path d="M${n(-hw * r)} ${n(hh * .1)} Q${n(-hw * r * .5)} ${n(-hh * r * .9)} 0 ${n(-hh * r * .5)} Q${n(hw * r * .5)} ${n(-hh * r * .9)} ${n(hw * r)} ${n(hh * .1)}" fill="none" stroke="${detail}" stroke-opacity="${n(.55 - (r - 1) * 1.2)}" stroke-width="${n(2.4 * K)}" stroke-linecap="round"/>`);
  // Ember above the crown when a fire lob is launched.
  if (q.ember) o.push(`<circle cx="0" cy="${n(-hh * 1.2)}" r="${n(5 * K * q.ember)}" fill="#ff7043" fill-opacity=".9"/><circle cx="0" cy="${n(-hh * 1.2)}" r="${n(9 * K * q.ember)}" fill="#ffb74d" fill-opacity=".35"/>`);
  // Defeat: fracture lines and drifting shards.
  for (let c = 0; c < q.cracks * 2; c++) { const a = c * TAU / 8 + .2, r0 = hw * .15, r1 = hw * (.35 + q.cracks * .14); o.push(`<path d="M${n(Math.cos(a) * r0)} ${n(Math.sin(a) * r0)} L${n(Math.cos(a + .12) * r1)} ${n(Math.sin(a + .12) * r1)}" stroke="#fff3d6" stroke-width="${n(2 * K)}" stroke-linecap="round"/>`); }
  for (let sh = 0; sh < q.shards * 4; sh++) { const a = sh * TAU / (q.shards * 4) + .3, d = hw * (.7 + q.shards * .22); o.push(`<polygon transform="translate(${n(Math.cos(a) * d)} ${n(Math.sin(a) * d * .8)}) rotate(${deg(a * 2)})" points="0,${n(-8 * K)} ${n(6 * K)},0 0,${n(9 * K)} ${n(-6 * K)},0" fill="${detail}" fill-opacity="${n(1 - q.shards * .22)}"/>`); }
  return `<g transform="translate(${n(q.dx)} ${n(q.dy)}) rotate(${deg(q.rot)}) scale(${q.sx} ${q.sy})">${o.join('')}</g>`;
}

const frames = [];
STATES.forEach((state, r) => { for (let i = 0; i < COLS; i++) frames.push(`<svg x="${i * FS}" y="${r * FS}" width="${FS}" height="${FS}" viewBox="${-FS / 2} ${-FS / 2} ${FS} ${FS}">${boss(pose(state, i))}</svg>`); });
const svg = `<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="${FS * COLS}" height="${FS * STATES.length}" viewBox="0 0 ${FS * COLS} ${FS * STATES.length}">
<title>Coral Warden boss sprite sheet: rows ${STATES.join(', ')}; ${COLS} frames each</title>
<defs>
<linearGradient id="enamel" x1=".4" y1="0" x2=".6" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".34"/><stop offset=".34" stop-color="#fff" stop-opacity=".08"/><stop offset=".72" stop-color="#041022" stop-opacity=".04"/><stop offset="1" stop-color="#030c1c" stop-opacity=".36"/></linearGradient>
<radialGradient id="core"><stop offset="0" stop-color="${ACCENT}" stop-opacity=".25"/><stop offset="1" stop-color="${ACCENT}" stop-opacity="0"/></radialGradient>
</defs>
${frames.join('\n')}
</svg>
`;
const here = dirname(fileURLToPath(import.meta.url));
const out = VARIANT ? resolve(here, '..', VARIANT.id, 'sheet.svg') : resolve(here, 'sheet.svg');
await mkdir(dirname(out), { recursive: true });
await writeFile(out, svg, 'utf8');
console.log(`Wrote ${VARIANT ? VARIANT.id : 'coral-warden'}/sheet.svg`);

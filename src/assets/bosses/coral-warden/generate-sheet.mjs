#!/usr/bin/env node
/** Generate the Coral Warden's 4 x 6 boss sprite sheet (512 px square frames). */
import { writeFile } from 'node:fs/promises';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const SIZE = 512, COLS = 4;
const ROWS = ['idle', 'move', 'telegraph', 'attack', 'hurt', 'defeat'];
const n = value => Math.round(value * 100) / 100;

function drawFrame(state, frame) {
  const phase = frame * Math.PI / 2;
  const wave = Math.sin(phase);
  const pose = {
    idle: [0, wave * 4, 1 + wave * .012, 1 - wave * .012, 0],
    move: [0, -Math.abs(wave) * 9, 1, 1, wave * 5],
    telegraph: [0, 10 + frame * 2, 1.03 + frame * .012, .97 - frame * .012, 0],
    attack: [frame < 2 ? 14 : -4, frame === 1 ? -10 : 0, frame === 1 ? .94 : 1, frame === 1 ? 1.08 : 1, frame < 2 ? -10 : 5],
    hurt: [-12 + frame * 5, 2, .96, .98, -8 + frame * 4],
    defeat: [0, frame * 17, 1 + frame * .025, 1 - frame * .075, frame * 5]
  }[state];
  const [dx, dy, sx, sy, rotate] = pose;
  const glow = state === 'telegraph' ? .15 + frame * .2 : state === 'attack' && frame === 1 ? .9 : .08;
  const hit = state === 'hurt' ? '#fff1e8' : '#b03a2e';
  const claws = state === 'attack' ? [1.35, 1.35] : state === 'telegraph' ? [1.15, 1.15] : [1, 1];
  const leg = state === 'move' ? wave * 13 : state === 'defeat' ? frame * 7 : 0;
  return `<svg x="${frame * SIZE}" y="${ROWS.indexOf(state) * SIZE}" width="${SIZE}" height="${SIZE}" viewBox="0 0 512 512">
    <g transform="translate(${dx} ${dy}) rotate(${rotate} 256 260) translate(256 260) scale(${sx} ${sy}) translate(-256 -260)">
      <ellipse cx="256" cy="266" rx="190" ry="180" fill="#ffb86b" opacity="${n(glow)}"/>
      <g fill="#e67e22" stroke="#7d3029" stroke-width="12" stroke-linejoin="round">
        <path d="M170 300 Q120 345 112 405 L158 390 L190 334Z" transform="rotate(${leg} 160 340)"/>
        <path d="M342 300 Q392 345 400 405 L354 390 L322 334Z" transform="rotate(${-leg} 352 340)"/>
        <path d="M200 320 Q166 365 184 420 L225 398 L236 332Z" transform="rotate(${-leg*.7} 210 360)"/>
        <path d="M312 320 Q346 365 328 420 L287 398 L276 332Z" transform="rotate(${leg*.7} 302 360)"/>
        <path d="M144 224 Q86 178 58 112 Q47 82 72 76 Q99 73 113 105 L181 190Z" transform="rotate(${-claws[0]*12} 150 190)"/>
        <path d="M368 224 Q426 178 454 112 Q465 82 440 76 Q413 73 399 105 L331 190Z" transform="rotate(${claws[1]*12} 362 190)"/>
        <path d="M108 262 Q90 166 165 118 Q256 60 347 118 Q422 166 404 262 Q390 352 256 370 Q122 352 108 262Z" fill="${hit}"/>
        <path d="M151 172 Q256 82 361 172 L328 207 Q256 169 184 207Z" fill="#e67e22"/>
        <path d="M170 270 Q256 330 342 270 Q325 350 256 354 Q187 350 170 270Z" fill="#f3b28a" stroke="#7d3029" stroke-width="7"/>
      </g>
      <path d="M178 140 L160 80 L212 117 L256 54 L300 117 L352 80 L334 140" fill="#e67e22" stroke="#7d3029" stroke-width="10" stroke-linejoin="round"/>
      <circle cx="256" cy="102" r="13" fill="#fff0c2" stroke="#7d3029" stroke-width="5"/>
      <ellipse cx="211" cy="235" rx="19" ry="25" fill="#ffd166"/><ellipse cx="301" cy="235" rx="19" ry="25" fill="#ffd166"/>
      <ellipse cx="214" cy="238" rx="7" ry="12" fill="#17212b"/><ellipse cx="304" cy="238" rx="7" ry="12" fill="#17212b"/>
      <path d="M220 288 Q256 316 292 288" fill="none" stroke="#3a0f0c" stroke-width="9" stroke-linecap="round"/>
      <path d="M232 291 L245 315 L256 295 L267 315 L280 291" fill="#fff0c2"/>
      ${state === 'hurt' ? '<path d="M188 216l-24 -20m24 0-24 20m164 0 24 -20m-24 0 24 20" stroke="#fff" stroke-width="8" stroke-linecap="round"/>' : ''}
      ${state === 'defeat' ? `<path d="M160 180l70 55-32 48m150-100-65 58 35 48" fill="none" stroke="#fff0c2" stroke-width="8" stroke-linecap="round"/>` : ''}
      ${state === 'attack' && frame === 1 ? '<path d="M410 125q45 -45 72 -5" fill="none" stroke="#ff7043" stroke-width="14" stroke-linecap="round"/>' : ''}
    </g>
  </svg>`;
}

function buildSheet() {
  const frames = ROWS.flatMap(state => Array.from({ length: COLS }, (_, frame) => drawFrame(state, frame)));
  return `<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="2048" height="3072" viewBox="0 0 2048 3072">
<title>Coral Warden sprite sheet — 4 columns by 6 rows, 512 px frames</title>
<desc>Transparent crab-knight boss animation: idle, move, telegraph, attack, hurt and defeat.</desc>
<defs><radialGradient id="shell" cx="35%" cy="20%"><stop offset="0" stop-color="#f8a35d"/><stop offset="1" stop-color="#b03a2e"/></radialGradient></defs>
${frames.join('')}
</svg>\n`;
}

const output = resolve(dirname(fileURLToPath(import.meta.url)), 'sheet.svg');
await writeFile(output, buildSheet(), 'utf8');
console.log(`Wrote ${output}`);

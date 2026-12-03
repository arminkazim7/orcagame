import { registerCharacterSprites } from '../player/CharacterSprites.js';

export const BOSS_GRID = Object.freeze({ columns: 4, rows: 6, frameWidth: 512, frameHeight: 512 });
export const BOSS_STATES = Object.freeze({ idle: 0, move: 1, telegraph: 2, attack: 3, hurt: 4, defeat: 5 });
export const BOSS_DRAW_SCALE = 1.6;

const spriteImages = new Map();
const sheetUrl = id => new URL(`../assets/bosses/${id}/sheet.svgz`, import.meta.url).href;

function imageFor(id) {
  if (typeof Image === 'undefined' || typeof fetch === 'undefined') return null;
  let entry = spriteImages.get(id);
  if (entry) return entry.image;
  entry = { image: null, failed: false };
  spriteImages.set(id, entry);
  fetch(sheetUrl(id)).then(response => {
    if (!response.ok) throw new Error(`Boss sprite request failed: ${response.status}`);
    return response.arrayBuffer();
  }).then(async bytes => {
    let svg;
    if (typeof DecompressionStream === 'function') {
      try {
        const stream = new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'));
        svg = await new Response(stream).blob();
      } catch {
        // Some static servers transparently decompress .svgz responses.
        svg = new Blob([bytes], { type: 'image/svg+xml' });
      }
    } else {
      svg = new Blob([bytes], { type: 'image/svg+xml' });
    }
    const image = new Image();
    image.onload = () => { entry.image = image; };
    image.onerror = () => { entry.failed = true; };
    image.src = URL.createObjectURL(new Blob([svg], { type: 'image/svg+xml' }));
  }).catch(() => { entry.failed = true; });
  return null;
}

function drawCompressedSheet(id, ctx, x, y, width, height, options = {}) {
  const image = imageFor(id);
  if (!image || !image.complete || !image.naturalWidth) return false;
  const state = options.state ?? 'idle';
  const row = BOSS_STATES[state] ?? BOSS_STATES.idle;
  const fps = ({ default: 6, move: 7, telegraph: 8, attack: 10, hurt: 24, defeat: 3 })[state] ?? 6;
  const column = Math.floor(Math.max(0, options.time ?? 0) * fps) % BOSS_GRID.columns;
  ctx.save();
  ctx.translate(x + width / 2, y + height / 2);
  ctx.scale(options.facing < 0 ? -1 : 1, 1);
  ctx.drawImage(image, column * 512, row * 512, 512, 512, -width / 2, -height / 2, width, height);
  ctx.restore();
  return true;
}

export function registerBossSprites(id, overrides = {}) {
  registerCharacterSprites(id, {
    layout: BOSS_GRID,
    states: BOSS_STATES,
    fps: { default: 6, move: 7, telegraph: 8, attack: 10, hurt: 24, defeat: 3 },
    draw: (ctx, x, y, w, h, options) => drawCompressedSheet(id, ctx, x, y, w, h, options),
    drawScale: BOSS_DRAW_SCALE,
    ...overrides
  });
}

registerBossSprites('coral-warden');

/**
 * Animated orca sprite sheets.
 * Each palette sheet is 4 columns x 7 rows: idle, swim, swimUp, swimDown,
 * attack, hurt, victory. Artwork remains separate from gameplay hitboxes.
 */
export const ORCA_SPRITE_LAYOUT = Object.freeze({
  columns: 4,
  rows: 7,
  frameWidth: 384,
  frameHeight: 256,
  states: Object.freeze({ idle: 0, swim: 1, swimUp: 2, swimDown: 3, attack: 4, hurt: 5, victory: 6 })
});

const SHEET_PATHS = Object.freeze({
  classic: '../src/assets/characters/orca/sheet-classic.svg',
  midnight: '../src/assets/characters/orca/sheet-midnight.svg',
  teal: '../src/assets/characters/orca/sheet-teal.svg',
  rose: '../src/assets/characters/orca/sheet-rose.svg',
  gold: '../src/assets/characters/orca/sheet-gold.svg'
});
const sheets = new Map();

function getSheet(color) {
  if (typeof Image === 'undefined' || typeof document === 'undefined') return null;
  const palette = Object.hasOwn(SHEET_PATHS, color) ? color : 'classic';
  if (!sheets.has(palette)) {
    const image = new Image();
    image.decoding = 'async';
    image.src = new URL(SHEET_PATHS[palette], document.baseURI).href;
    sheets.set(palette, image);
  }
  return sheets.get(palette);
}

/**
 * Draw one animated frame. Returns false while the SVG is unavailable so the
 * caller can retain its procedural fallback instead of rendering a blank player.
 */
export function drawOrcaSprite(ctx, x, y, width, height, options = {}) {
  const image = getSheet(options.color);
  if (!image?.complete || !image.naturalWidth || !image.naturalHeight) return false;

  const { columns, rows, states, frameWidth, frameHeight } = ORCA_SPRITE_LAYOUT;
  const state = Object.hasOwn(states, options.state) ? options.state : 'idle';
  const column = Math.floor(Math.max(0, options.frame ?? 0) * 8) % columns;
  const row = states[state];
  const sourceWidth = image.naturalWidth / columns;
  const sourceHeight = image.naturalHeight / rows;
  // Use measured sheet dimensions so minor export changes do not distort frames.
  const sx = column * sourceWidth, sy = row * sourceHeight;
  const dw = Math.min(width, height * (frameWidth / frameHeight));
  const dh = Math.min(height, width / (frameWidth / frameHeight));

  ctx.save();
  ctx.translate(x + width / 2, y + height / 2);
  ctx.scale((options.facing < 0 ? -1 : 1) * (options.scale ?? 1), options.scale ?? 1);
  ctx.rotate(options.rotation ?? 0);
  ctx.drawImage(image, sx, sy, sourceWidth, sourceHeight, -dw / 2, -dh / 2, dw, dh);

  if (options.shielded) {
    ctx.strokeStyle = 'rgba(125,231,255,.82)';
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.ellipse(0, 0, width * .54, height * .66, 0, 0, Math.PI * 2);
    ctx.stroke();
    ctx.fillStyle = 'rgba(150,235,255,.09)';
    ctx.fill();
  }
  ctx.restore();
  return true;
}

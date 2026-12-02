/**
 * Generic character sprite system. A character is drawn from a sprite sheet described by a
 * manifest; if the sheet is missing, still loading, or fails to load, drawCharacterSprite
 * returns false and the caller draws its fallback. Adding a character therefore needs only
 * a sheet (and a manifest entry) - no new loader or draw code.
 *
 * Manifest: {
 *   layout:  { columns, rows, frameWidth, frameHeight },   // uniform grid, one row per state
 *   states:  { idle: 0, swim: 1, ... },                    // state name -> row (idle is required)
 *   fps:     8 | { default: 8, attack: 12 },               // optional animation speed
 *   sheet:   (color) => url,                               // optional; default convention below
 *   draw:    (ctx, x, y, w, h, options) => boolean         // optional custom drawer (non-grid art)
 * }
 * Default sheet convention: assets/characters/<id>/sheet-<color>.svg  (one sheet per palette,
 * `classic` is used when a palette has no sheet of its own).
 */
export const DEFAULT_SPRITE_COLOR = 'classic';

/** If a character has no row for a state, try these in order (so a sheet may supply only some rows). */
export const STATE_FALLBACKS = Object.freeze({
  victory: ['attack', 'idle'],
  hurt: ['idle'],
  attack: ['swim', 'idle'],
  swimUp: ['jump', 'swim', 'idle'],
  swimDown: ['fall', 'swim', 'idle'],
  jump: ['swimUp', 'swim', 'idle'],
  fall: ['swimDown', 'swim', 'idle'],
  swim: ['idle']
});

const manifests = new Map();
const images = new Map(); // url -> { image, failed }

export function registerCharacterSprites(id, manifest) {
  if (typeof id !== 'string' || !id) throw new TypeError('character id must be a non-empty string');
  if (typeof manifest?.draw !== 'function') {
    const { layout, states } = manifest ?? {};
    const positive = n => Number.isInteger(n) && n > 0;
    if (!layout || !positive(layout.columns) || !positive(layout.rows) || !positive(layout.frameWidth) || !positive(layout.frameHeight)) throw new TypeError(`sprite layout for "${id}" is invalid`);
    if (!states || !Number.isInteger(states.idle)) throw new TypeError(`sprite states for "${id}" must include idle`);
    for (const [name, row] of Object.entries(states)) if (!Number.isInteger(row) || row < 0 || row >= layout.rows) throw new RangeError(`state "${name}" of "${id}" is outside the sheet`);
  }
  manifests.set(id, Object.freeze({ ...manifest }));
}
export const hasCharacterSprites = id => manifests.has(id);
export const getCharacterSprites = id => manifests.get(id) ?? null;

/** The row name to use for `state`, following STATE_FALLBACKS. */
export function resolveSpriteState(manifest, state) {
  if (Object.hasOwn(manifest.states, state)) return state;
  return (STATE_FALLBACKS[state] ?? []).find(name => Object.hasOwn(manifest.states, name)) ?? 'idle';
}

function sheetUrl(id, manifest, color) {
  if (manifest.sheet) return manifest.sheet(color);
  return new URL(`../assets/characters/${id}/sheet-${color}.svg`, import.meta.url).href;
}

function loadImage(url) {
  let entry = images.get(url);
  if (!entry) {
    entry = { image: new Image(), failed: false };
    entry.image.decoding = 'async';
    entry.image.onerror = () => { entry.failed = true; };
    entry.image.src = url;
    images.set(url, entry);
  }
  return entry;
}

const isReady = entry => !entry.failed && entry.image.complete && entry.image.naturalWidth > 0 && entry.image.naturalHeight > 0;

function pickSheet(id, manifest, color) {
  if (typeof Image === 'undefined') return null;
  const own = loadImage(sheetUrl(id, manifest, color));
  if (!own.failed || color === DEFAULT_SPRITE_COLOR) return isReady(own) ? own.image : null;
  const fallback = loadImage(sheetUrl(id, manifest, DEFAULT_SPRITE_COLOR));
  return isReady(fallback) ? fallback.image : null;
}

/**
 * Draw one frame of `id`. options: { color, state, time (seconds), facing, rotation, scale, shielded, ... }.
 * Returns false when nothing was drawn so the caller can use its fallback.
 */
export function drawCharacterSprite(ctx, id, x, y, width, height, options = {}) {
  const manifest = manifests.get(id);
  if (!manifest) return false;
  if (manifest.draw) return Boolean(manifest.draw(ctx, x, y, width, height, options));
  const image = pickSheet(id, manifest, options.color ?? DEFAULT_SPRITE_COLOR);
  if (!image) return false;
  const { columns, rows, frameWidth, frameHeight } = manifest.layout;
  const state = resolveSpriteState(manifest, options.state);
  const fps = typeof manifest.fps === 'number' ? manifest.fps : (manifest.fps?.[state] ?? manifest.fps?.default ?? 8);
  const column = ((Math.floor(Math.max(0, options.time ?? 0) * fps) % columns) + columns) % columns;
  const sw = image.naturalWidth / columns, sh = image.naturalHeight / rows; // measured, so re-exports can't distort
  const aspect = frameWidth / frameHeight;
  const dw = Math.min(width, height * aspect), dh = Math.min(height, width / aspect);
  ctx.save();
  ctx.translate(x + width / 2, y + height / 2);
  ctx.scale((options.facing < 0 ? -1 : 1) * (options.scale ?? 1), options.scale ?? 1);
  ctx.rotate(options.rotation ?? 0);
  ctx.drawImage(image, column * sw, manifest.states[state] * sh, sw, sh, -dw / 2, -dh / 2, dw, dh);
  if (options.shielded) {
    ctx.strokeStyle = 'rgba(125,231,255,.82)';
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.ellipse(0, 0, width * .54, height * .66, 0, 0, Math.PI * 2);
    ctx.stroke();
  }
  ctx.restore();
  return true;
}

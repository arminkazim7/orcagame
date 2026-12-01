// Four-row, four-frame illustrated octopus sprite sheet.
// Rows: idle, swim, jump, attack. Each cell is an image frame, not procedural geometry.
let sheet;
function getSheet() {
  if (sheet || typeof Image === 'undefined') return sheet;
  sheet = new Image();
  sheet.src = new URL('../assets/octopus-spirit-companions.svg', import.meta.url).href;
  return sheet;
}

export function drawOctopusSprite(ctx, x, y, width, height, frame = 0, animation = 'idle', facing = 1, rotation = 0, scale = 1) {
  const image = getSheet();
  if (!image?.complete || !image.naturalWidth) return false;
  const columns = 4, rows = 4;
  const frameWidth = image.naturalWidth / columns;
  const frameHeight = image.naturalHeight / rows;
  const row = ({ idle: 0, swim: 1, jump: 2, fall: 2, attack: 3 })[animation] ?? 0;
  const column = ((Math.floor(frame) % columns) + columns) % columns;
  ctx.save();
  ctx.translate(x + width / 2, y + height / 2);
  ctx.scale(facing * scale, scale);
  ctx.rotate(rotation);
  ctx.drawImage(image, column * frameWidth, row * frameHeight, frameWidth, frameHeight,
    -width / 2, -height / 2, width, height);
  ctx.restore();
  return true;
}

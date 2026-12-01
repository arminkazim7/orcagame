// Four-frame illustrated octopus sprite sheet. Frames are drawn as an image, not rebuilt from canvas polygons.
let sheet;
function getSheet() {
  if (sheet || typeof Image === 'undefined') return sheet;
  sheet = new Image();
  sheet.src = new URL('../assets/octopus-spirit-companions.svg', import.meta.url).href;
  return sheet;
}

export function drawOctopusSprite(ctx, x, y, width, height, frame = 0, facing = 1, rotation = 0, scale = 1) {
  const image = getSheet();
  if (!image?.complete || !image.naturalWidth) return false;
  const frameWidth = image.naturalWidth / 4;
  ctx.save();
  ctx.translate(x + width / 2, y + height / 2);
  ctx.scale(facing * scale, scale);
  ctx.rotate(rotation);
  ctx.drawImage(image, (frame % 4) * frameWidth, 0, frameWidth, image.naturalHeight,
    -width / 2, -height / 2, width, height);
  ctx.restore();
  return true;
}

/** Shared world-space geometry for environmental survival zones. */
export const isFiniteRect = rect => Boolean(rect && [rect.x, rect.y, rect.w, rect.h].every(Number.isFinite) &&
  rect.w > 0 && rect.h > 0);

export const intersectsRect = (a, b) => a.x < b.x + b.w && a.x + a.w > b.x &&
  a.y < b.y + b.h && a.y + a.h > b.y;

export function validateSurvivalBounds(bounds, label = 'survival zone') {
  if (!isFiniteRect(bounds)) throw new TypeError(`Invalid ${label} bounds`);
  return { x: bounds.x, y: bounds.y, w: bounds.w, h: bounds.h };
}

export function findSafePocket(playerRect, pockets, isPowered = () => true) {
  return pockets.find(pocket => isPowered(pocket) && intersectsRect(playerRect, pocket)) ?? null;
}

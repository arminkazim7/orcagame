/**
 * First authored Expedition Journal entries. Enemy type is the stable source key;
 * later slices can add fish, bosses and ambient creatures without changing the scanner.
 */
export const SPECIES_CATALOG = Object.freeze([
  Object.freeze({ id: 'reef-crab', name: 'Reef crab', realm: 'Coral Coast', sourceType: 'walker',
    fact: 'Many crabs walk sideways because their legs are jointed and oriented for a sideways gait.',
    source: 'https://oceanservice.noaa.gov/facts/crab.html' }),
  Object.freeze({ id: 'reef-fish', name: 'Reef fish', realm: 'Coral Coast', sourceType: 'flyer',
    fact: 'Coral reefs provide food, shelter and nursery habitat for many fish species.',
    source: 'https://oceanservice.noaa.gov/education/tutorial_corals/coral01_intro.html' }),
  Object.freeze({ id: 'clownfish', name: 'Clownfish', realm: 'Coral Coast', sourceType: 'clownfish',
    fact: 'Clownfish live among sea anemones; a protective mucus coating helps them avoid the anemone’s stinging cells.',
    source: 'https://ocean.si.edu/ocean-life/fish/clownfish-and-sea-anemones' })
]);
export const SPECIES_IDS = new Set(SPECIES_CATALOG.map(species => species.id));
const SPECIES_BY_TYPE = new Map(SPECIES_CATALOG.map(species => [species.sourceType, species]));

export function sanitizeSpeciesIds(values) {
  if (!Array.isArray(values)) return [];
  return [...new Set(values.filter(id => typeof id === 'string' && SPECIES_IDS.has(id)))];
}

/** Return the nearest living, not-yet-logged catalog creature within sonar range. */
export function resolveSpeciesScan(enemies, origin, range = 680, discovered = []) {
  if (!Array.isArray(enemies) || !origin || !Number.isFinite(origin.x) || !Number.isFinite(origin.y) ||
      !Number.isFinite(range) || range <= 0) return null;
  const known = new Set(sanitizeSpeciesIds(discovered));
  let nearest = null, nearestDistance = range;
  for (const enemy of enemies) {
    if (!enemy || enemy.dead || !Number.isFinite(enemy.x) || !Number.isFinite(enemy.y)) continue;
    const species = SPECIES_BY_TYPE.get(enemy.type);
    if (!species || known.has(species.id)) continue;
    const x = enemy.x + (Number.isFinite(enemy.w) ? enemy.w / 2 : 0);
    const y = enemy.y + (Number.isFinite(enemy.h) ? enemy.h / 2 : 0);
    const distance = Math.hypot(x - origin.x, y - origin.y);
    if (distance <= nearestDistance) { nearestDistance = distance; nearest = { species, x, y, distance }; }
  }
  return nearest;
}

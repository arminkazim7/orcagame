/**
 * Data-driven Expedition Journal. Enemy type and boss ID are stable runtime keys;
 * field notes are short paraphrases with an authoritative reference where applicable.
 */
export const SPECIES_CATALOG = Object.freeze([
  // Coral Coast
  { id:'reef-crab', name:'Reef crab', realm:'Coral Coast', kind:'enemy', sourceType:'walker',
    fact:'Sideways locomotion is a defining feature of true crabs; comparative research traces this gait to a shared ancestor.',
    source:'https://pubmed.ncbi.nlm.nih.gov/18089130/' },
  { id:'reef-fish', name:'Reef butterflyfish', realm:'Coral Coast', kind:'enemy', sourceType:'flyer',
    fact:'Reef butterflyfish have compressed bodies that help them manoeuvre around reefs and poke into crevices for invertebrates.',
    source:'https://www.floridamuseum.ufl.edu/discover-fish/species-profiles/reef-butterflyfish/' },
  { id:'reef-snapper', name:'Gray snapper', realm:'Coral Coast', kind:'enemy', sourceType:'shooter',
    fact:'Gray snappers are opportunistic predators; adults feed on small fish, shrimp, crabs and other invertebrates.',
    source:'https://www.floridamuseum.ufl.edu/discover-fish/species-profiles/gray-snapper/' },
  { id:'clownfish', name:'Clownfish', realm:'Coral Coast', kind:'enemy', sourceType:'clownfish',
    fact:'Clownfish live among sea anemones; a protective mucus coating helps them avoid the anemone’s stinging cells.',
    source:'https://ocean.si.edu/ocean-life/fish/clownfish-their-host-anemone' },
  { id:'coral-warden', name:'Coral Warden', realm:'Coral Coast', kind:'guardian', sourceBossId:'coral-warden',
    fact:'Guardian record: lobs arcing fire volleys and increases the volley size when its second phase begins.' },

  // Sunken Ruins
  { id:'razorfin', name:'Razorfin', realm:'Sunken Ruins', kind:'enemy', sourceType:'razorfin',
    fact:'Fast pelagic predators often have streamlined bodies that reduce drag as they swim.',
    source:'https://repository.library.noaa.gov/view/noaa/40596/noaa_40596_DS1.pdf' },
  { id:'queen-angelfish', name:'Queen angelfish', realm:'Sunken Ruins', kind:'enemy', sourceType:'angelfish',
    fact:'Queen angelfish are associated with tropical western Atlantic reefs and feed mainly on sponges.',
    source:'https://www.floridamuseum.ufl.edu/discover-fish/species-profiles/queen-angelfish/' },
  { id:'piranha', name:'Red-bellied piranha', realm:'Sunken Ruins', kind:'enemy', sourceType:'piranha',
    fact:'Red-bellied piranhas are South American freshwater fish; they are not reef or ocean animals.',
    source:'https://wildlife.ca.gov/Conservation/Invasives/Species/Characidae' },
  { id:'ruin-colossus', name:'Ruin Colossus', realm:'Sunken Ruins', kind:'guardian', sourceBossId:'ruin-colossus',
    fact:'Guardian record: fires a spreading fan of ice shards and becomes more aggressive in phase two.' },

  // Deep Sea Trench
  { id:'electric-ray', name:'Electric ray', realm:'Deep Sea Trench', kind:'enemy', sourceType:'electricRay',
    fact:'Electric rays can produce an electrical discharge using specialised organs derived from muscle tissue.',
    source:'https://www.floridamuseum.ufl.edu/discover-fish/species-profiles/pacific-electric-ray/' },
  { id:'moray-eel', name:'Moray eel', realm:'Deep Sea Trench', kind:'enemy', sourceType:'undertowEel',
    fact:'Moray eels are secretive fish that shelter in caves and crevices, often waiting with only their heads exposed.',
    source:'https://ocean.si.edu/ocean-life/fish/eel-embedded' },
  { id:'swordfish', name:'Swordfish', realm:'Deep Sea Trench', kind:'enemy', sourceType:'swordfish',
    fact:'Swordfish are powerful open-ocean swimmers and use their long bill when hunting prey.',
    source:'https://www.fisheries.noaa.gov/species/north-atlantic-swordfish' },
  { id:'abyss-emperor', name:'Abyss Emperor', realm:'Deep Sea Trench', kind:'guardian', sourceBossId:'abyss-emperor',
    fact:'Guardian record: alternates aimed projectiles with a high-speed arena charge.' },

  // Kelp Forest
  { id:'pufferfish', name:'Pufferfish', realm:'Kelp Forest', kind:'enemy', sourceType:'bubbleMine',
    fact:'Many pufferfish inflate by taking water into an expandable stomach when threatened.',
    source:'https://ocean.si.edu/ocean-life/fish/pufferfishes-and-their-relatives' },
  { id:'lionfish', name:'Lionfish', realm:'Kelp Forest', kind:'enemy', sourceType:'lionfish',
    fact:'Lionfish use broad, fan-like fins to corner prey; their separated spines are venomous.',
    source:'https://oceanservice.noaa.gov/facts/lionfish-facts.html' },
  { id:'lanternfish', name:'Lanternfish', realm:'Kelp Forest', kind:'enemy', sourceType:'lanternfish',
    fact:'Lanternfish have light-producing organs called photophores and are important participants in deep-ocean food webs.',
    source:'https://ocean.si.edu/ocean-life/fish/lanternfish' },
  { id:'kelp-guardian', name:'Kelp Guardian', realm:'Kelp Forest', kind:'guardian', sourceBossId:'kelp-guardian',
    fact:'Guardian record: alternates radial attacks with summoned minions.' },

  // Arctic Ice Shelf
  // Retain the original discovery ID so existing portable saves keep this entry.
  { id:'antarctic-icefish', name:'Arctic cod', realm:'Arctic Ice Shelf', kind:'enemy', sourceType:'frostWisp',
    fact:'Arctic cod are abundant pelagic fish of Arctic and sub-Arctic marine ecosystems; they are also associated with sea ice.',
    source:'https://www.fisheries.noaa.gov/resource/document/arctic-cod-boreogadus-saida-age-and-growth-research' },
  { id:'ice-leviathan', name:'Ice Leviathan', realm:'Arctic Ice Shelf', kind:'guardian', sourceBossId:'ice-leviathan',
    fact:'Guardian record: teleports around its arena and releases a radial barrage.' },

  // Hadal Depths
  { id:'hadal-sovereign', name:'Hadal Sovereign', realm:'Hadal Depths', kind:'guardian', sourceBossId:'hadal-sovereign',
    fact:'Guardian record: interrupts its pressure attacks when the arena’s pressure countermeasure is triggered.' },

  // Nordic Realms
  { id:'great-barracuda', name:'Great barracuda', realm:'Nordic Realms', kind:'enemy', sourceType:'barracuda',
    fact:'Great barracuda inhabit tropical and subtropical seas, commonly around coral reefs, seagrass beds and mangroves.',
    source:'https://www.floridamuseum.ufl.edu/discover-fish/species-profiles/great-barracuda/' },
  { id:'frost-jotunn', name:'Frost Jötunn', realm:'Nordic Realms', kind:'guardian', sourceBossId:'frost-jotunn',
    fact:'Guardian record: attacks with a fan of ice shards, with a denser pattern in its second phase.' }
].map(entry => Object.freeze(entry)));

export const SPECIES_IDS = new Set(SPECIES_CATALOG.map(species => species.id));

/** Visual pod-marking crests awarded when every entry in a realm is discovered. */
export const JOURNAL_REALM_REWARDS = Object.freeze([
  Object.freeze({ realm:'Coral Coast', name:'Coral Bloom', mark:'✿' }),
  Object.freeze({ realm:'Sunken Ruins', name:'Ruins Sigil', mark:'◇' }),
  Object.freeze({ realm:'Deep Sea Trench', name:'Abyss Star', mark:'✧' }),
  Object.freeze({ realm:'Kelp Forest', name:'Kelp Spiral', mark:'❧' }),
  Object.freeze({ realm:'Arctic Ice Shelf', name:'Ice Flake', mark:'❄' }),
  Object.freeze({ realm:'Hadal Depths', name:'Hadal Eye', mark:'◉' }),
  Object.freeze({ realm:'Nordic Realms', name:'Runic Wave', mark:'ᚱ' })
]);

/** Progress and reward state are derived from the portable discovery IDs. */
export function getJournalRealmProgress(discovered = []) {
  const known = new Set(sanitizeSpeciesIds(discovered));
  return JOURNAL_REALM_REWARDS.map(reward => {
    const realmEntries = SPECIES_CATALOG.filter(entry => entry.realm === reward.realm);
    const found = realmEntries.filter(entry => known.has(entry.id)).length;
    const total = realmEntries.length;
    return Object.freeze({
      ...reward,
      found,
      total,
      complete: total > 0 && found === total,
      percent: total > 0 ? Math.round(found / total * 100) : 0
    });
  });
}
const SPECIES_BY_TYPE = new Map(SPECIES_CATALOG.filter(s => s.kind === 'enemy').map(species => [species.sourceType, species]));
const SPECIES_BY_BOSS = new Map(SPECIES_CATALOG.filter(s => s.kind === 'guardian').map(species => [species.sourceBossId, species]));

export function sanitizeSpeciesIds(values) {
  if (!Array.isArray(values)) return [];
  return [...new Set(values.filter(id => typeof id === 'string' && SPECIES_IDS.has(id)))];
}

/** Select the nearest living, not-yet-logged catalogue creature or active guardian. */
export function resolveSpeciesScan(enemies, origin, range = 680, discovered = [], guardians = []) {
  if (!Array.isArray(enemies) || !origin || !Number.isFinite(origin.x) || !Number.isFinite(origin.y) ||
      !Number.isFinite(range) || range <= 0) return null;
  const known = new Set(sanitizeSpeciesIds(discovered));
  let nearest = null, nearestDistance = range;
  const consider = (target, species, guardian = false) => {
    if (!target || !species || known.has(species.id) || target.dead || target.defeated ||
        !Number.isFinite(target.x) || !Number.isFinite(target.y) ||
        (guardian && Number.isFinite(target.health) && target.health <= 0)) return;
    const x = target.x + (Number.isFinite(target.w) ? target.w / 2 : 0);
    const y = target.y + (Number.isFinite(target.h) ? target.h / 2 : 0);
    const distance = Math.hypot(x - origin.x, y - origin.y);
    if (distance <= nearestDistance) { nearestDistance = distance; nearest = { species, x, y, distance }; }
  };
  for (const enemy of enemies) consider(enemy, SPECIES_BY_TYPE.get(enemy?.type));
  for (const boss of guardians) consider(boss, SPECIES_BY_BOSS.get(boss?.id), true);
  return nearest;
}

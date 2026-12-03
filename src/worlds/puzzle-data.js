/**
 * Interactive puzzle definitions for campaign levels 1–21.
 * Coordinates are world-space device centres in each authored 4,800px level.
 * Definitions use only PuzzleSystem primitives; future mechanics live in the backlog.
 */
const device = (id, type, x, y, label, extra = {}) => ({ id, type, x, y, label, ...extra });
const all = (...ids) => ids.map(deviceId => ({ deviceId, value: true }));

export const PUZZLE_LEVELS = Object.freeze({
  1: {
    id: 'living-reef', title: 'Awaken the Reef Gate',
    devices: [
      device('outer-bud', 'activate', 620, 350, 'Outer coral bud'),
      device('shell-organism', 'activate', 1510, 330, 'Open the shell nursery'),
      device('nursery-bud', 'activate', 2130, 350, 'Nursery coral bud'),
      device('reef-anemone', 'activate', 3020, 340, 'Wake the reef anemone'),
      device('gate-bud', 'activate', 3900, 350, 'Final coral bud')
    ],
    required: all('outer-bud', 'shell-organism', 'nursery-bud', 'reef-anemone', 'gate-bud')
  },
  2: {
    id: 'anemone-gardens', title: 'Illuminate the Garden Lantern',
    sequence: ['blue-anemone', 'crosscurrent-anemone', 'hollow-anemone'],
    devices: [
      device('blue-anemone', 'activate', 700, 345, 'Blue basin anemone'),
      device('crosscurrent-anemone', 'activate', 2100, 350, 'Crosscurrent anemone'),
      device('hollow-anemone', 'activate', 3300, 340, 'Lantern hollow anemone'),
      device('garden-lantern', 'activate', 4100, 315, 'Light the garden lantern', { requiresSequence: true })
    ],
    schools: [{ id: 'glowfish-school', x: 430, y: 275, speed: 145, route: [{ x: 700, y: 345 }, { x: 2100, y: 350 }, { x: 3300, y: 340 }, { x: 4100, y: 315 }] }],
    required: all('blue-anemone', 'crosscurrent-anemone', 'hollow-anemone', 'garden-lantern')
  },
  3: {
    id: 'heart-of-the-reef', title: 'Restore the Three Reef Hearts',
    devices: [device('tide-heart', 'activate', 820, 330, 'Tide heart'), device('glow-heart', 'activate', 2250, 330, 'Glow heart'), device('root-heart', 'activate', 3650, 330, 'Root heart')],
    required: all('tide-heart', 'glow-heart', 'root-heart'),
    bossWeakness: { label: 'Coral Warden core', windowMs: 2200 }
  },
  4: {
    id: 'forgotten-entrance', title: 'Align the Guardian Mirrors',
    devices: [device('forecourt-mirror', 'rotate', 760, 340, 'Forecourt statue', { target: 1 }), device('gallery-mirror', 'rotate', 2180, 340, 'Gallery mirror', { target: 3 }), device('court-mirror', 'rotate', 3630, 340, 'Guardian statue', { target: 2 })],
    beams: [{ deviceId: 'forecourt-mirror', target: 1, from: { x: 180, y: 235 }, to: { x: 760, y: 340 } }, { deviceId: 'gallery-mirror', target: 3, from: { x: 760, y: 340 }, to: { x: 2180, y: 340 } }, { deviceId: 'court-mirror', target: 2, from: { x: 2180, y: 340 }, to: { x: 3630, y: 340 } }],
    required: [{ deviceId: 'forecourt-mirror', value: 1 }, { deviceId: 'gallery-mirror', value: 3 }, { deviceId: 'court-mirror', value: 2 }]
  },
  5: {
    id: 'flooded-archives', title: 'Restore Power to the Archive Lift',
    devices: [
      device('reservoir-gate', 'toggle', 720, 340, 'Lower reservoir sluice'),
      device('west-current-gate', 'toggle', 1900, 340, 'West current valve'),
      device('east-waterwheel-gate', 'toggle', 3050, 340, 'East waterwheel sluice'),
      device('archive-weight', 'move', 3860, 350, 'Move the stone weight to its cradle', { positions: 3, target: 2, pushable: true, w: 48, h: 38, bounds: { minX: 3800, maxX: 4310, minY: 300, maxY: 420 }, stops: [{ x: 3860, y: 350 }, { x: 4050, y: 350 }, { x: 4250, y: 350 }] }),
      device('archive-cradle', 'plate', 4250, 350, 'Archive pressure cradle', { w: 90, h: 42, linkedObject: 'archive-weight' })
    ],
    currents: [{ x: 1050, y: 285, w: 760, h: 170, vx: 115, vy: 0, when: { deviceId: 'reservoir-gate', value: true } }, { x: 1950, y: 285, w: 760, h: 170, vx: -130, vy: 0, when: { deviceId: 'west-current-gate', value: true } }, { x: 2850, y: 285, w: 720, h: 170, vx: 145, vy: 0, when: { deviceId: 'east-waterwheel-gate', value: true } }, { x: 3800, y: 280, w: 420, h: 175, vx: 130, vy: 0, when: { deviceId: 'east-waterwheel-gate', value: true } }],
    required: [{ deviceId: 'reservoir-gate', value: true }, { deviceId: 'west-current-gate', value: true }, { deviceId: 'east-waterwheel-gate', value: true }, { deviceId: 'archive-weight', value: 2 }, { deviceId: 'archive-cradle', value: true }]
  },
  6: {
    id: 'colossus-sanctuary', title: 'Awaken the Colossus',
    devices: [device('weight-gallery', 'move', 850, 345, 'Set the sanctuary weight', { positions: 2, target: 1, pushable: true, w: 52, h: 42, bounds: { minX: 800, maxX: 1210, minY: 300, maxY: 420 }, stops: [{ x: 850, y: 345 }, { x: 1150, y: 345 }] }), device('colossus-pressure-plate', 'plate', 1150, 345, 'Colossus pressure plate', { w: 96, h: 44, linkedObject: 'weight-gallery' }), device('observatory-mirror', 'rotate', 2300, 330, 'Focus the observatory mirror', { target: 2 }), device('engine-valve-a', 'toggle', 3400, 340, 'Open the first pressure valve'), device('engine-valve-b', 'toggle', 3900, 340, 'Open the second pressure valve')],
    beams: [{ deviceId: 'observatory-mirror', target: 2, from: { x: 1750, y: 205 }, to: { x: 2300, y: 330 } }],
    required: [{ deviceId: 'weight-gallery', value: 1 }, { deviceId: 'colossus-pressure-plate', value: true }, { deviceId: 'observatory-mirror', value: 2 }, { deviceId: 'engine-valve-a', value: true }, { deviceId: 'engine-valve-b', value: true }],
    bossWeakness: { label: 'Colossus rune core', windowMs: 1800 }
  },
  7: {
    id: 'echo-caverns', title: 'Activate the Three Echo Beacons', sonarRange: 760,
    devices: [device('mouth-beacon', 'activate', 760, 340, 'Mouth echo receiver', { hidden: true }), device('gallery-beacon', 'activate', 2220, 335, 'Resonance gallery receiver', { hidden: true }), device('vault-beacon', 'activate', 3820, 330, 'Beacon vault receiver', { hidden: true })],
    required: all('mouth-beacon', 'gallery-beacon', 'vault-beacon')
  },
  8: {
    id: 'vent-labyrinth', title: 'Stabilize the Rift Gate',
    devices: [device('basalt-baffle-a', 'rotate', 780, 340, 'First basalt baffle', { target: 1 }), device('basalt-baffle-b', 'rotate', 2180, 340, 'Second basalt baffle', { target: 3 }), device('crystal-regulator', 'activate', 3300, 330, 'Activate the crystal regulator'), device('rift-vent', 'rotate', 4080, 340, 'Final vent deflector', { target: 2 })],
    currents: [{ x: 560, y: 280, w: 850, h: 180, vx: 110, vy: 0, when: { deviceId: 'basalt-baffle-a', value: 1 } }, { x: 1850, y: 280, w: 850, h: 180, vx: -120, vy: 0, when: { deviceId: 'basalt-baffle-b', value: 3 } }, { x: 3000, y: 280, w: 850, h: 180, vx: 135, vy: 0, when: { deviceId: 'crystal-regulator', value: true } }],
    required: [{ deviceId: 'basalt-baffle-a', value: 1 }, { deviceId: 'basalt-baffle-b', value: 3 }, { deviceId: 'crystal-regulator', value: true }, { deviceId: 'rift-vent', value: 2 }]
  },
  9: {
    id: 'rift-below', title: 'Stabilize the Three Rift Anchors',
    devices: [device('echo-anchor', 'activate', 900, 335, 'Echo anchor'), device('current-anchor', 'activate', 2300, 335, 'Current anchor'), device('light-anchor', 'activate', 3700, 335, 'Light anchor')],
    required: all('echo-anchor', 'current-anchor', 'light-anchor'),
    bossWeakness: { label: 'Abyss Emperor echo core', windowMs: 1500 }
  },
  10: {
    id: 'tangled-forest', title: 'Open the Rootbound Passage',
    devices: [device('spring-bulb', 'activate', 650, 340, 'Wake the spring bulb'), device('upper-root-valve', 'toggle', 1780, 340, 'Open the upper root valve'), device('lower-root-valve', 'toggle', 2780, 340, 'Open the lower root valve'), device('root-heart', 'activate', 4100, 330, 'Awaken the passage heart')],
    currents: [{ x: 820, y: 285, w: 760, h: 175, vx: 105, vy: -12, when: { deviceId: 'spring-bulb', value: true } }, { x: 1900, y: 285, w: 760, h: 175, vx: -95, vy: 18, when: { deviceId: 'upper-root-valve', value: true } }, { x: 2860, y: 285, w: 760, h: 175, vx: 120, vy: 0, when: { deviceId: 'lower-root-valve', value: true } }],
    required: all('spring-bulb', 'upper-root-valve', 'lower-root-valve', 'root-heart')
  },
  11: {
    id: 'spore-gardens', title: 'Balance the Three Spore Vents',
    sequence: ['west-spore', 'high-spore', 'hollow-spore'],
    devices: [device('west-spore', 'activate', 650, 340, 'West spore bloom'), device('high-spore', 'activate', 2050, 330, 'High canopy bloom'), device('hollow-spore', 'activate', 3300, 340, 'Hollow bloom'), device('garden-conduit', 'rotate', 4200, 340, 'Turn the garden conduit', { target: 2 })],
    currents: [{ x: 920, y: 270, w: 680, h: 185, vx: 0, vy: -105, when: { deviceId: 'west-spore', value: true } }, { x: 2200, y: 270, w: 680, h: 185, vx: 95, vy: 0, when: { deviceId: 'high-spore', value: true } }],
    required: [{ deviceId: 'west-spore', value: true }, { deviceId: 'high-spore', value: true }, { deviceId: 'hollow-spore', value: true }, { deviceId: 'garden-conduit', value: 2 }]
  },
  12: {
    id: 'kelp-cathedral', title: 'Restore the Cathedral Heart',
    devices: [device('west-root', 'activate', 720, 335, 'West cathedral root'), device('central-root', 'activate', 2250, 335, 'Central cathedral root'), device('east-root', 'activate', 3730, 335, 'East cathedral root'), device('heart-conduit', 'rotate', 4250, 330, 'Focus the living conduit', { target: 1 })],
    beams: [{ deviceId: 'heart-conduit', target: 1, from: { x: 2250, y: 190 }, to: { x: 4250, y: 330 } }],
    required: [{ deviceId: 'west-root', value: true }, { deviceId: 'central-root', value: true }, { deviceId: 'east-root', value: true }, { deviceId: 'heart-conduit', value: 1 }],
    bossWeakness: { label: 'Kelp Guardian heart', windowMs: 2200 }
  },
  13: {
    id: 'frozen-labyrinth', title: 'Align the Iceflow Mirrors',
    devices: [device('shore-mirror', 'rotate', 700, 340, 'Shore ice mirror', { target: 1 }), device('blue-mirror', 'rotate', 2130, 335, 'Blue cavern mirror', { target: 3 }), device('aurora-mirror', 'rotate', 3980, 335, 'Aurora mirror', { target: 2 })],
    beams: [{ deviceId: 'shore-mirror', target: 1, from: { x: 180, y: 225 }, to: { x: 700, y: 340 } }, { deviceId: 'blue-mirror', target: 3, from: { x: 700, y: 340 }, to: { x: 2130, y: 335 } }, { deviceId: 'aurora-mirror', target: 2, from: { x: 2130, y: 335 }, to: { x: 3980, y: 335 } }],
    required: [{ deviceId: 'shore-mirror', value: 1 }, { deviceId: 'blue-mirror', value: 3 }, { deviceId: 'aurora-mirror', value: 2 }]
  },
  14: {
    id: 'drifting-ice-fields', title: 'Guide the Ice Core to the Pressure Nest',
    devices: [device('ice-core', 'move', 920, 345, 'Guide the ice core', { positions: 3, target: 2, pushable: true, w: 54, h: 46, bounds: { minX: 820, maxX: 1510, minY: 300, maxY: 420 }, stops: [{ x: 920, y: 345 }, { x: 1190, y: 345 }, { x: 1460, y: 345 }] }), device('ice-nest', 'plate', 1460, 345, 'Ice pressure nest', { w: 100, h: 48, linkedObject: 'ice-core' }), device('north-valve', 'toggle', 2050, 340, 'Open the northern flow'), device('south-valve', 'toggle', 3260, 340, 'Open the southern flow'), device('ice-deflector', 'rotate', 4100, 335, 'Turn the ice deflector', { target: 3 })],
    currents: [{ x: 840, y: 280, w: 650, h: 175, vx: 100, vy: 0, when: { deviceId: 'north-valve', value: true } }, { x: 1900, y: 280, w: 760, h: 175, vx: -115, vy: 0, when: { deviceId: 'south-valve', value: true } }],
    required: [{ deviceId: 'ice-core', value: 2 }, { deviceId: 'ice-nest', value: true }, { deviceId: 'north-valve', value: true }, { deviceId: 'south-valve', value: true }, { deviceId: 'ice-deflector', value: 3 }]
  },
  15: {
    id: 'aurora-vault', title: 'Light the Three Aurora Beacons',
    devices: [device('low-beacon', 'activate', 760, 335, 'Low aurora beacon'), device('vault-beacon', 'activate', 2240, 335, 'Vault aurora beacon'), device('crown-beacon', 'activate', 3730, 335, 'Crown aurora beacon'), device('prism-wheel', 'rotate', 4230, 330, 'Align the prism wheel', { target: 2 })],
    beams: [{ deviceId: 'prism-wheel', target: 2, from: { x: 2240, y: 185 }, to: { x: 4230, y: 330 } }],
    required: [{ deviceId: 'low-beacon', value: true }, { deviceId: 'vault-beacon', value: true }, { deviceId: 'crown-beacon', value: true }, { deviceId: 'prism-wheel', value: 2 }],
    bossWeakness: { label: 'Ice Leviathan heart', windowMs: 1900 }
  },
  16: {
    id: 'pressure-stations', title: 'Equalize the Hadal Stations',
    devices: [device('west-station', 'toggle', 700, 340, 'Open west pressure station'), device('mid-station', 'toggle', 2100, 340, 'Open middle pressure station'), device('deep-station', 'toggle', 3500, 340, 'Open deep pressure station'), device('relief-wheel', 'rotate', 4250, 330, 'Set the relief wheel', { target: 1 })],
    currents: [{ x: 820, y: 280, w: 800, h: 180, vx: 120, vy: 0, when: { deviceId: 'west-station', value: true } }, { x: 2050, y: 280, w: 800, h: 180, vx: -125, vy: 0, when: { deviceId: 'mid-station', value: true } }, { x: 3280, y: 280, w: 800, h: 180, vx: 110, vy: 0, when: { deviceId: 'deep-station', value: true } }],
    required: [{ deviceId: 'west-station', value: true }, { deviceId: 'mid-station', value: true }, { deviceId: 'deep-station', value: true }, { deviceId: 'relief-wheel', value: 1 }]
  },
  17: {
    id: 'black-smoker-fields', title: 'Route the Smoker Cores',
    devices: [device('hidden-smoker', 'activate', 760, 335, 'Hidden smoker receiver', { hidden: true }), device('smoker-weight', 'move', 2100, 345, 'Move the basalt core', { positions: 3, target: 2, pushable: true, w: 54, h: 44, bounds: { minX: 1940, maxX: 2580, minY: 295, maxY: 425 }, stops: [{ x: 1990, y: 345 }, { x: 2280, y: 345 }, { x: 2540, y: 345 }] }), device('smoker-cradle', 'plate', 2540, 345, 'Basalt pressure cradle', { w: 100, h: 48, linkedObject: 'smoker-weight' }), device('east-smoker', 'activate', 3670, 335, 'East smoker receiver', { hidden: true })],
    currents: [{ x: 1850, y: 280, w: 800, h: 180, vx: 125, vy: 0, when: { deviceId: 'hidden-smoker', value: true } }],
    required: [{ deviceId: 'hidden-smoker', value: true }, { deviceId: 'smoker-weight', value: 2 }, { deviceId: 'smoker-cradle', value: true }, { deviceId: 'east-smoker', value: true }]
  },
  18: {
    id: 'abyssal-engine', title: 'Restart the Abyssal Engine',
    devices: [device('echo-coil', 'activate', 750, 335, 'Echo coil'), device('pressure-coil', 'toggle', 2150, 340, 'Open pressure coil'), device('light-coil', 'rotate', 3650, 335, 'Align light coil', { target: 3 }), device('engine-heart', 'activate', 4250, 330, 'Restart the engine')],
    beams: [{ deviceId: 'light-coil', target: 3, from: { x: 2150, y: 200 }, to: { x: 3650, y: 335 } }],
    currents: [{ x: 2280, y: 280, w: 780, h: 180, vx: 0, vy: -115, when: { deviceId: 'pressure-coil', value: true } }],
    required: [{ deviceId: 'echo-coil', value: true }, { deviceId: 'pressure-coil', value: true }, { deviceId: 'light-coil', value: 3 }, { deviceId: 'engine-heart', value: true }],
    bossWeakness: { label: 'Hadal Sovereign core', windowMs: 1700 }
  },
  19: {
    id: 'rune-fjords', title: 'Restore the Three Fjord Runes',
    sequence: ['shore-rune', 'tide-rune', 'sky-rune'],
    devices: [device('shore-rune', 'activate', 700, 335, 'Shore rune'), device('tide-rune', 'activate', 2150, 335, 'Tide rune'), device('sky-rune', 'activate', 3650, 335, 'Sky rune'), device('fjord-gate', 'rotate', 4250, 330, 'Turn the fjord gate', { target: 1 })],
    beams: [{ deviceId: 'fjord-gate', target: 1, from: { x: 3650, y: 200 }, to: { x: 4250, y: 330 } }],
    required: [{ deviceId: 'shore-rune', value: true }, { deviceId: 'tide-rune', value: true }, { deviceId: 'sky-rune', value: true }, { deviceId: 'fjord-gate', value: 1 }]
  },
  20: {
    id: 'roots-of-yggdrasil', title: 'Reconnect the World Roots',
    devices: [device('root-weight-west', 'move', 850, 345, 'Set the western root weight', { positions: 2, target: 1, pushable: true, w: 52, h: 42, bounds: { minX: 790, maxX: 1240, minY: 300, maxY: 420 }, stops: [{ x: 850, y: 345 }, { x: 1200, y: 345 }] }), device('west-root-plate', 'plate', 1200, 345, 'Western root plate', { w: 100, h: 48, linkedObject: 'root-weight-west' }), device('root-valve', 'toggle', 2200, 340, 'Open the root current'), device('root-weight-east', 'move', 3300, 345, 'Set the eastern root weight', { positions: 2, target: 1, pushable: true, w: 52, h: 42, bounds: { minX: 3150, maxX: 3650, minY: 300, maxY: 420 }, stops: [{ x: 3200, y: 345 }, { x: 3600, y: 345 }] }), device('east-root-plate', 'plate', 3600, 345, 'Eastern root plate', { w: 100, h: 48, linkedObject: 'root-weight-east' })],
    currents: [{ x: 760, y: 280, w: 500, h: 180, vx: 115, vy: 0, when: { deviceId: 'root-valve', value: true } }, { x: 3100, y: 280, w: 560, h: 180, vx: 115, vy: 0, when: { deviceId: 'root-valve', value: true } }],
    required: [{ deviceId: 'root-weight-west', value: 1 }, { deviceId: 'west-root-plate', value: true }, { deviceId: 'root-valve', value: true }, { deviceId: 'root-weight-east', value: 1 }, { deviceId: 'east-root-plate', value: true }]
  },
  21: {
    id: 'ragnarok-sanctum', title: 'Unseal the Ragnarok Sanctum', sonarRange: 820,
    devices: [device('hidden-fjord-mark', 'activate', 780, 335, 'Hidden fjord mark', { hidden: true }), device('root-mark', 'activate', 2250, 335, 'World-root mark'), device('aurora-mark', 'activate', 3700, 335, 'Aurora mark'), device('sanctum-wheel', 'rotate', 4250, 330, 'Align the sanctum wheel', { target: 2 })],
    beams: [{ deviceId: 'sanctum-wheel', target: 2, from: { x: 2250, y: 190 }, to: { x: 4250, y: 330 } }],
    required: [{ deviceId: 'hidden-fjord-mark', value: true }, { deviceId: 'root-mark', value: true }, { deviceId: 'aurora-mark', value: true }, { deviceId: 'sanctum-wheel', value: 2 }],
    bossWeakness: { label: 'Frost Jotunn rune heart', windowMs: 1600 }
  }
});

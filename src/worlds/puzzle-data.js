/**
 * Interactive puzzle definitions for campaign levels 1–9.
 * Coordinates are world-space device centres in the authored 4,800px level.
 * Values are deliberately data-driven so the runtime can validate and persist them.
 */
const device = (id, type, x, y, label, extra = {}) => ({ id, type, x, y, label, ...extra });
const all = (...ids) => ids.map(deviceId => ({ deviceId, value: true }));
const beamNormals = (target, normal) => Array.from({ length: 4 }, (_, index) => index === target ? normal : { x: 1, y: 0 });

export const PUZZLE_LEVELS = Object.freeze({
  1: {
    id: 'living-reef', title: 'Awaken the Reef Gate',
    gateTarget: { x: 4460, y: 360 },
    schools: [{
      id: 'reef-companion-school', x: 620, y: 326, speed: 210,
      followPlayerAfterDevice: 'outer-bud', followSpeed: 230,
      followDistance: 108, followHeight: -14
    }],
    devices: [
      device('outer-bud', 'activate', 620, 385, 'Outer coral bud'),
      device('shell-organism', 'activate', 1510, 260, 'Open the shell nursery'),
      device('nursery-bud', 'activate', 2130, 395, 'Nursery coral bud'),
      device('reef-anemone', 'activate', 3020, 255, 'Wake the reef anemone'),
      device('gate-bud', 'activate', 3900, 375, 'Final coral bud')
    ],
    currents: [
      { x: 680, y: 245, w: 760, h: 180, vx: 82, vy: -18, when: { deviceId: 'outer-bud', value: true } },
      { x: 1540, y: 250, w: 520, h: 190, vx: 62, vy: 24, when: { deviceId: 'shell-organism', value: true } },
      { x: 2170, y: 245, w: 770, h: 190, vx: 88, vy: -18, when: { deviceId: 'nursery-bud', value: true } },
      { x: 3070, y: 250, w: 760, h: 190, vx: 66, vy: 24, when: { deviceId: 'reef-anemone', value: true } }
    ],
    required: all('outer-bud', 'shell-organism', 'nursery-bud', 'reef-anemone', 'gate-bud')
  },
  2: {
    id: 'anemone-gardens', title: 'Illuminate the Garden Lantern',
    sequence: ['blue-anemone', 'crosscurrent-anemone', 'hollow-anemone'],
    devices: [
      device('blue-anemone', 'activate', 700, 390, 'Blue basin anemone'),
      device('crosscurrent-anemone', 'activate', 2100, 255, 'Crosscurrent anemone'),
      device('hollow-anemone', 'activate', 3300, 390, 'Lantern hollow anemone'),
      device('garden-lantern', 'activate', 4100, 270, 'Light the garden lantern', { requiresSequence: true })
    ],
    schools: [{ id: 'glowfish-school', x: 430, y: 320, speed: 145, route: [{ x: 700, y: 390 }, { x: 2100, y: 255 }, { x: 3300, y: 390 }, { x: 4100, y: 270 }] }],
    required: all('blue-anemone', 'crosscurrent-anemone', 'hollow-anemone', 'garden-lantern')
  },
  3: {
    id: 'heart-of-the-reef', title: 'Restore the Three Reef Hearts',
    schools: [{
      id: 'reef-heart-companion-school', x: 820, y: 205, speed: 210,
      followPlayerAfterDevice: 'tide-heart', followSpeed: 230,
      followDistance: 108, followHeight: -14
    }],
    devices: [
      device('tide-heart', 'activate', 820, 260, 'Tide heart'),
      device('glow-heart', 'activate', 2250, 390, 'Glow heart'),
      device('root-heart', 'activate', 3650, 265, 'Root heart')
    ],
    required: all('tide-heart', 'glow-heart', 'root-heart'),
    bossWeakness: { label: 'Coral Warden core', windowMs: 2200 }
  },
  4: {
    id: 'forgotten-entrance', title: 'Align the Guardian Mirrors',
    devices: [
      device('forecourt-mirror', 'rotate', 760, 340, 'Forecourt statue', { target: 1 }),
      device('gallery-mirror', 'rotate', 2180, 340, 'Gallery mirror', { target: 3 }),
      device('court-mirror', 'rotate', 3630, 340, 'Guardian statue', { target: 2 }),
      device('forecourt-prism', 'receiver', 1450, 340, 'Forecourt prism', { external: true }),
      device('gallery-prism', 'receiver', 2870, 340, 'Gallery prism', { external: true }),
      device('guardian-prism', 'receiver', 4320, 340, 'Guardian prism', { external: true })
    ],
    lightNetwork: {
      maxBounces: 2,
      sources: [
        { id: 'forecourt-lantern', x: 180, y: 235, direction: { x: 580, y: 105 }, maxDistance: 1800 },
        { id: 'gallery-lantern', x: 1600, y: 235, direction: { x: 580, y: 105 }, maxDistance: 1800 },
        { id: 'court-lantern', x: 3050, y: 235, direction: { x: 580, y: 105 }, maxDistance: 1800 }
      ],
      mirrors: [
        { deviceId: 'forecourt-mirror', x: 760, y: 340, radius: 26, normals: [{ x: 1, y: 0 }, { x: -0.089, y: 0.996 }, { x: 0.707, y: 0.707 }, { x: 0.707, y: -0.707 }] },
        { deviceId: 'gallery-mirror', x: 2180, y: 340, radius: 26, normals: [{ x: 1, y: 0 }, { x: 0.707, y: 0.707 }, { x: 0.707, y: -0.707 }, { x: -0.089, y: 0.996 }] },
        { deviceId: 'court-mirror', x: 3630, y: 340, radius: 26, normals: [{ x: 1, y: 0 }, { x: 0.707, y: 0.707 }, { x: -0.089, y: 0.996 }, { x: 0.707, y: -0.707 }] }
      ],
      receivers: [
        { id: 'forecourt-prism', x: 1450, y: 340, radius: 28 },
        { id: 'gallery-prism', x: 2870, y: 340, radius: 28 },
        { id: 'guardian-prism', x: 4320, y: 340, radius: 28 }
      ]
    },
    required: [
      { deviceId: 'forecourt-mirror', value: 1 },
      { deviceId: 'gallery-mirror', value: 3 },
      { deviceId: 'court-mirror', value: 2 },
      { deviceId: 'forecourt-prism', value: true },
      { deviceId: 'gallery-prism', value: true },
      { deviceId: 'guardian-prism', value: true }
    ]
  },
  5: {
    id: 'flooded-archives', title: 'Restore Power to the Archive Lift',
    devices: [
      device('reservoir-gate', 'toggle', 720, 340, 'Lower reservoir sluice'),
      device('west-current-gate', 'toggle', 1900, 340, 'West current valve'),
      device('east-waterwheel-gate', 'toggle', 3050, 340, 'East waterwheel sluice'),
      device('archive-weight', 'move', 3860, 350, 'Push the stone weight into the east current', { positions: 3, target: 2, pushable: true, w: 48, h: 38, bounds: { minX: 3800, maxX: 4280, minY: 300, maxY: 420 }, stops: [{ x: 3860, y: 350 }, { x: 4050, y: 350 }, { x: 4250, y: 350 }] }),
      device('archive-cradle', 'plate', 4250, 350, 'Archive pressure cradle', { w: 90, h: 42, linkedObject: 'archive-weight' })
    ],
    currents: [
      { x: 1050, y: 285, w: 760, h: 170, vx: 115, vy: 0, when: { deviceId: 'reservoir-gate', value: true } },
      { x: 1950, y: 285, w: 760, h: 170, vx: -130, vy: 0, when: { deviceId: 'west-current-gate', value: true } },
      { x: 2850, y: 285, w: 720, h: 170, vx: 145, vy: 0, when: { deviceId: 'east-waterwheel-gate', value: true } },
      { x: 4000, y: 280, w: 280, h: 175, vx: 130, vy: 0, when: { deviceId: 'east-waterwheel-gate', value: true } }
    ],
    required: [
      { deviceId: 'reservoir-gate', value: true },
      { deviceId: 'west-current-gate', value: true },
      { deviceId: 'east-waterwheel-gate', value: true },
      { deviceId: 'archive-weight', value: 2 },
      { deviceId: 'archive-cradle', value: true }
    ]
  },
  6: {
    id: 'colossus-sanctuary', title: 'Awaken the Colossus',
    devices: [
      device('weight-gallery', 'move', 850, 345, 'Set the sanctuary weight', { positions: 2, target: 1, pushable: true, w: 52, h: 42, bounds: { minX: 800, maxX: 1150, minY: 300, maxY: 420 }, stops: [{ x: 850, y: 345 }, { x: 1150, y: 345 }] }),
      device('colossus-pressure-plate', 'plate', 1150, 345, 'Colossus pressure plate', { w: 96, h: 44, linkedObject: 'weight-gallery' }),
      device('observatory-mirror', 'rotate', 2300, 330, 'Focus the observatory mirror', { target: 2 }),
      device('colossus-prism', 'receiver', 2800, 330, 'Colossus prism', { external: true }),
      device('engine-valve-a', 'toggle', 3400, 340, 'Open the first pressure valve'),
      device('engine-valve-b', 'toggle', 3900, 340, 'Open the second pressure valve')
    ],
    lightNetwork: {
      sources: [{ id: 'observatory-lantern', x: 1750, y: 205, direction: { x: 550, y: 125 }, maxDistance: 1800 }],
      mirrors: [{ deviceId: 'observatory-mirror', x: 2300, y: 330, radius: 26, normals: beamNormals(2, { x: -0.11, y: 0.994 }) }],
      receivers: [{ id: 'colossus-prism', x: 2800, y: 330, radius: 28 }]
    },
    currents: [
      { x: 3220, y: 280, w: 500, h: 175, vx: 90, vy: -12, when: { deviceId: 'engine-valve-a', value: true } },
      { x: 3720, y: 280, w: 500, h: 175, vx: 105, vy: 12, when: { deviceId: 'engine-valve-b', value: true } }
    ],
    required: [
      { deviceId: 'weight-gallery', value: 1 },
      { deviceId: 'colossus-pressure-plate', value: true },
      { deviceId: 'observatory-mirror', value: 2 },
      { deviceId: 'colossus-prism', value: true },
      { deviceId: 'engine-valve-a', value: true },
      { deviceId: 'engine-valve-b', value: true }
    ],
    bossWeakness: { label: 'Colossus rune core', windowMs: 1800 }
  },
  7: {
    id: 'echo-caverns', title: 'Activate the Three Echo Beacons',
    sonarRange: 760,
    devices: [
      device('mouth-beacon', 'activate', 760, 340, 'Mouth echo receiver', { hidden: true }),
      device('gallery-beacon', 'activate', 2220, 335, 'Resonance gallery receiver', { hidden: true }),
      device('vault-beacon', 'activate', 3820, 330, 'Beacon vault receiver', { hidden: true })
    ],
    required: all('mouth-beacon', 'gallery-beacon', 'vault-beacon')
  },
  8: {
    id: 'vent-labyrinth', title: 'Stabilize the Rift Gate',
    devices: [
      device('basalt-baffle-a', 'rotate', 780, 340, 'First basalt baffle', { target: 1 }),
      device('basalt-baffle-b', 'rotate', 2180, 340, 'Second basalt baffle', { target: 3 }),
      device('crystal-regulator', 'activate', 3300, 330, 'Activate the crystal regulator'),
      device('rift-vent', 'rotate', 4080, 340, 'Final vent deflector', { target: 2 })
    ],
    currents: [
      { x: 560, y: 280, w: 850, h: 180, vx: 110, vy: 0, when: { deviceId: 'basalt-baffle-a', value: 1 } },
      { x: 1850, y: 280, w: 850, h: 180, vx: -120, vy: 0, when: { deviceId: 'basalt-baffle-b', value: 3 } },
      { x: 3000, y: 280, w: 850, h: 180, vx: 135, vy: 0, when: { deviceId: 'crystal-regulator', value: true } }
    ],
    required: [
      { deviceId: 'basalt-baffle-a', value: 1 },
      { deviceId: 'basalt-baffle-b', value: 3 },
      { deviceId: 'crystal-regulator', value: true },
      { deviceId: 'rift-vent', value: 2 }
    ]
  },
  9: {
    id: 'rift-below', title: 'Stabilize the Three Rift Anchors',
    devices: [
      device('echo-anchor', 'activate', 900, 335, 'Echo anchor'),
      device('current-anchor', 'activate', 2300, 335, 'Current anchor'),
      device('light-anchor', 'activate', 3700, 335, 'Light anchor')
    ],
    required: all('echo-anchor', 'current-anchor', 'light-anchor'),
    bossWeakness: { label: 'Abyss Emperor echo core', windowMs: 1500 }
  },
  10: {
    id: 'tangled-forest', title: 'Open the Three Root Gates',
    sequence: ['seedling-bud', 'side-root-switch'],
    devices: [
      device('seedling-bud', 'activate', 540, 340, 'Wake the seedling bud'),
      device('kelp-fan', 'rotate', 1370, 330, 'Turn the kelp fan', {
        target: 1, requiresDevices: [{ deviceId: 'seedling-bud', value: true }],
        blockedHint: 'Wake the seedling bud before turning the kelp fan.'
      }),
      device('side-root-switch', 'activate', 2350, 340, 'Activate the side-root switch', {
        requiresDevices: [{ deviceId: 'kelp-fan', value: 1 }],
        blockedHint: 'Turn the kelp fan to open the root current first.'
      }),
      device('heart-root-gate', 'activate', 3910, 340, 'Open the heart root gate', {
        requiresSequence: true, requiresDevices: [{ deviceId: 'kelp-fan', value: 1 }],
        blockedHint: 'Open the kelp fan route and activate the side-root switch first.'
      })
    ],
    currents: [
      { x: 920, y: 270, w: 720, h: 190, vx: 105, vy: -18, when: { deviceId: 'kelp-fan', value: 1 } },
      { x: 1640, y: 270, w: 520, h: 190, vx: 90, vy: 12, when: { deviceId: 'kelp-fan', value: 1 } },
      { x: 2400, y: 270, w: 1320, h: 190, vx: 92, vy: -6, when: { deviceId: 'side-root-switch', value: true } }
    ],
    required: [
      { deviceId: 'seedling-bud', value: true },
      { deviceId: 'kelp-fan', value: 1 },
      { deviceId: 'side-root-switch', value: true },
      { deviceId: 'heart-root-gate', value: true }
    ]
  },
  11: {
    id: 'spore-gardens', title: 'Wake the Mooncap Bloom',
    sequence: ['amber-spore-bell', 'teal-spore-bell', 'violet-spore-bell'],
    devices: [
      device('amber-spore-bell', 'activate', 520, 340, 'Amber spore bell'),
      device('teal-spore-bell', 'activate', 1710, 330, 'Teal spore bell'),
      device('crosswind-fan', 'rotate', 2200, 330, 'Align the crosswind fan', {
        target: 1, requiresDevices: [{ deviceId: 'teal-spore-bell', value: true }],
        blockedHint: 'Activate the teal spore bell before aligning the crosswind fan.'
      }),
      device('violet-spore-bell', 'activate', 3020, 335, 'Violet spore bell', {
        requiresDevices: [{ deviceId: 'crosswind-fan', value: 1 }],
        blockedHint: 'Align the crosswind fan to carry the glowfish to the violet bell.'
      }),
      device('mooncap-frond', 'toggle', 3650, 340, 'Fold back the mooncap frond', {
        requiresDevices: [
          { deviceId: 'violet-spore-bell', value: true },
          { deviceId: 'crosswind-fan', value: 1 }
        ],
        blockedHint: 'Restore all three spore bells and align the crosswind fan first.'
      }),
      device('central-bloom', 'activate', 4200, 320, 'Wake the central bloom', {
        requiresSequence: true, requiresDevices: [{ deviceId: 'mooncap-frond', value: true }],
        blockedHint: 'Fold back the mooncap frond after restoring the bells.'
      })
    ],
    schools: [{
      id: 'spore-glowfish',
      x: 330,
      y: 270,
      speed: 150,
      route: [
        { x: 520, y: 340 },
        { x: 1710, y: 330 },
        { x: 2200, y: 330 },
        { x: 3020, y: 335 },
        { x: 3650, y: 340 },
        { x: 4200, y: 320 }
      ],
      routeDevices: [
        'amber-spore-bell', 'teal-spore-bell', 'crosswind-fan',
        'violet-spore-bell', 'mooncap-frond', 'central-bloom'
      ]
    }],
    currents: [
      { x: 1900, y: 270, w: 800, h: 190, vx: 125, vy: 0, when: { deviceId: 'crosswind-fan', value: 1 } }
    ],
    required: [
      { deviceId: 'amber-spore-bell', value: true },
      { deviceId: 'teal-spore-bell', value: true },
      { deviceId: 'violet-spore-bell', value: true },
      { deviceId: 'crosswind-fan', value: 1 },
      { deviceId: 'mooncap-frond', value: true },
      { deviceId: 'central-bloom', value: true }
    ]
  },
  12: {
    id: 'kelp-cathedral', title: 'Restore the Three Root Pillars',
    sequence: ['spore-pillar-a', 'spore-pillar-b', 'spore-pillar-c'],
    devices: [
      device('tide-valve', 'toggle', 470, 340, 'Open the tide pillar valve'),
      device('tide-deflector', 'rotate', 1010, 330, 'Align the tide deflector', {
        target: 1, requiresDevices: [{ deviceId: 'tide-valve', value: true }],
        blockedHint: 'Open the tide valve before adjusting the deflector.'
      }),
      device('tide-receiver', 'receiver', 1580, 330, 'Tide pillar light receiver', { external: true }),
      device('spore-pillar-a', 'activate', 1980, 340, 'First spore pillar', {
        requiresDevices: [{ deviceId: 'tide-receiver', value: true }],
        blockedHint: 'Focus the tide deflector until its beam lights the receiver.'
      }),
      device('spore-pillar-b', 'activate', 2300, 340, 'Second spore pillar'),
      device('spore-pillar-c', 'activate', 2610, 340, 'Third spore pillar'),
      device('root-seed-stone', 'move', 3190, 350, 'Push the seed stone into its root cradle', {
        positions: 2, target: 1, pushable: true, w: 52, h: 42,
        bounds: { minX: 3140, maxX: 3470, minY: 300, maxY: 420 },
        stops: [{ x: 3190, y: 350 }, { x: 3470, y: 350 }],
        requiresDevices: [
          { deviceId: 'spore-pillar-a', value: true },
          { deviceId: 'spore-pillar-b', value: true },
          { deviceId: 'spore-pillar-c', value: true }
        ],
        blockedHint: 'Restore all three root pillars before moving the seed stone.'
      }),
      device('root-cradle', 'plate', 3470, 350, 'Root pillar pressure cradle', {
        w: 104, h: 54, linkedObject: 'root-seed-stone'
      })
    ],
    lightNetwork: {
      sources: [{ id: 'tide-lantern', x: 470, y: 205, direction: { x: 540, y: 125 }, maxDistance: 1800 }],
      mirrors: [{
        deviceId: 'tide-deflector', x: 1010, y: 330, radius: 26,
        normals: beamNormals(1, { x: -0.114, y: 0.994 })
      }],
      receivers: [{ id: 'tide-receiver', x: 1580, y: 330, radius: 28 }]
    },
    currents: [
      { x: 620, y: 270, w: 1050, h: 190, vx: 115, vy: -8, when: { deviceId: 'tide-valve', value: true } }
    ],
    required: [
      { deviceId: 'tide-valve', value: true },
      { deviceId: 'tide-deflector', value: 1 },
      { deviceId: 'tide-receiver', value: true },
      { deviceId: 'spore-pillar-a', value: true },
      { deviceId: 'spore-pillar-b', value: true },
      { deviceId: 'spore-pillar-c', value: true },
      { deviceId: 'root-seed-stone', value: 1 },
      { deviceId: 'root-cradle', value: true }
    ],
    bossWeakness: { label: 'Kelp Guardian heart', windowMs: 2200 }
  },
  13: {
    id: 'frozen-labyrinth', title: 'Align the Iceflow Mirrors', sonarRange: 900,
    devices: [
      device('shore-mirror', 'rotate', 700, 340, 'Shore ice mirror', { target: 1 }),
      device('blue-mirror', 'rotate', 2130, 335, 'Blue cavern mirror', {
        target: 3, requiresDevices: [{ deviceId: 'shore-prism', value: true }],
        blockedHint: 'Light the shore prism before turning the blue cavern mirror.'
      }),
      device('hidden-frost-receiver', 'activate', 2820, 330, 'Hidden frost receiver', {
        hidden: true,
        requiresDevices: [
          { deviceId: 'shore-mirror', value: 1 },
          { deviceId: 'shore-prism', value: true },
          { deviceId: 'blue-mirror', value: 3 },
          { deviceId: 'frost-prism', value: true }
        ],
        blockedHint: 'Align both ice mirrors and light the frost prism before activating the receiver.'
      }),
      device('aurora-mirror', 'rotate', 3980, 335, 'Aurora mirror', { target: 2, requiresDevices: [{ deviceId: 'hidden-frost-receiver', value: true }], blockedHint: 'Activate the frost receiver before focusing the aurora mirror.' }),
      device('shore-prism', 'receiver', 1450, 340, 'Shore prism', { external: true }),
      device('frost-prism', 'receiver', 2920, 335, 'Frost prism', { external: true }),
      device('aurora-prism', 'receiver', 4500, 335, 'Aurora prism', { external: true })
    ],
    lightNetwork: {
      sources: [
        { id: 'shore-lantern', x: 180, y: 225, direction: { x: 520, y: 115 }, maxDistance: 1800 },
        { id: 'blue-lantern', x: 1500, y: 225, direction: { x: 630, y: 110 }, maxDistance: 1800 },
        { id: 'aurora-lantern', x: 3000, y: 225, direction: { x: 980, y: 110 }, maxDistance: 1800 }
      ],
      mirrors: [
        { deviceId: 'shore-mirror', x: 700, y: 340, radius: 26, normals: beamNormals(1, { x: -0.107, y: 0.994 }) },
        { deviceId: 'blue-mirror', x: 2130, y: 335, radius: 26, normals: beamNormals(3, { x: -0.085, y: 0.996 }) },
        { deviceId: 'aurora-mirror', x: 3980, y: 335, radius: 26, normals: beamNormals(2, { x: -0.056, y: 0.998 }) }
      ],
      receivers: [
        { id: 'shore-prism', x: 1450, y: 340, radius: 28 },
        { id: 'frost-prism', x: 2920, y: 335, radius: 28 },
        { id: 'aurora-prism', x: 4500, y: 335, radius: 28 }
      ]
    },
    required: [
      { deviceId: 'shore-mirror', value: 1 },
      { deviceId: 'blue-mirror', value: 3 },
      { deviceId: 'hidden-frost-receiver', value: true },
      { deviceId: 'aurora-mirror', value: 2 },
      { deviceId: 'shore-prism', value: true },
      { deviceId: 'frost-prism', value: true },
      { deviceId: 'aurora-prism', value: true }
    ]
  },
  14: {
    id: 'drifting-ice-fields', title: 'Moor the Three Ice Floes',
    devices: [
      device('west-floe', 'move', 900, 345, 'Push the western floe', {
        positions: 2, target: 1, pushable: true, w: 58, h: 48,
        bounds: { minX: 840, maxX: 1220, minY: 300, maxY: 420 },
        stops: [{ x: 900, y: 345 }, { x: 1220, y: 345 }]
      }),
      device('west-mooring', 'plate', 1220, 345, 'Western floe mooring', { w: 112, h: 52, linkedObject: 'west-floe' }),
      device('west-current-valve', 'toggle', 1690, 340, 'Open western crossing current', {
        requiresDevices: [{ deviceId: 'west-mooring', value: true }],
        blockedHint: 'Moor the western floe before opening its crossing current.'
      }),
      device('middle-floe', 'move', 2200, 345, 'Push the middle floe', {
        positions: 2, target: 1, pushable: true, w: 58, h: 48,
        requiresDevices: [{ deviceId: 'west-current-valve', value: true }],
        blockedHint: 'Open the western crossing current before moving the middle floe.',
        bounds: { minX: 2140, maxX: 2520, minY: 300, maxY: 420 },
        stops: [{ x: 2200, y: 345 }, { x: 2520, y: 345 }]
      }),
      device('middle-mooring', 'plate', 2520, 345, 'Middle floe mooring', { w: 112, h: 52, linkedObject: 'middle-floe' }),
      device('middle-current-valve', 'toggle', 2860, 340, 'Open middle crossing current', {
        requiresDevices: [{ deviceId: 'middle-mooring', value: true }],
        blockedHint: 'Moor the middle floe before opening its crossing current.'
      }),
      device('east-floe', 'move', 3500, 345, 'Push the eastern floe', {
        positions: 2, target: 1, pushable: true, w: 58, h: 48,
        requiresDevices: [{ deviceId: 'middle-current-valve', value: true }],
        blockedHint: 'Open the middle crossing current before moving the eastern floe.',
        bounds: { minX: 3440, maxX: 3820, minY: 300, maxY: 420 },
        stops: [{ x: 3500, y: 345 }, { x: 3820, y: 345 }]
      }),
      device('east-mooring', 'plate', 3820, 345, 'Eastern floe mooring', { w: 112, h: 52, linkedObject: 'east-floe' }),
      device('east-current-valve', 'toggle', 4100, 340, 'Open eastern crossing current', {
        requiresDevices: [{ deviceId: 'east-mooring', value: true }],
        blockedHint: 'Moor the eastern floe before opening the final crossing current.'
      })
    ],
    currents: [
      { x: 1280, y: 285, w: 340, h: 175, vx: 90, vy: 0, when: { deviceId: 'west-current-valve', value: true } },
      { x: 2580, y: 285, w: 240, h: 175, vx: 90, vy: 0, when: { deviceId: 'middle-current-valve', value: true } },
      { x: 4180, y: 285, w: 420, h: 175, vx: 100, vy: 0, when: { deviceId: 'east-current-valve', value: true } }
    ],
    required: [
      { deviceId: 'west-floe', value: 1 }, { deviceId: 'west-mooring', value: true }, { deviceId: 'west-current-valve', value: true },
      { deviceId: 'middle-floe', value: 1 }, { deviceId: 'middle-mooring', value: true }, { deviceId: 'middle-current-valve', value: true },
      { deviceId: 'east-floe', value: 1 }, { deviceId: 'east-mooring', value: true }, { deviceId: 'east-current-valve', value: true }
    ]
  },
  16: {
    id: 'pressure-stations', title: 'Equalize the Three Hadal Stations', sonarRange: 900,
    devices: [
      device('north-station-valve', 'toggle', 700, 340, 'Open the north station valve'),
      device('north-deflector', 'rotate', 1450, 335, 'Align the north pressure deflector', {
        target: 2, requiresDevices: [{ deviceId: 'north-station-valve', value: true }],
        blockedHint: 'Open the north station valve before turning the pressure deflector.'
      }),
      device('hidden-sponge-receiver', 'activate', 2500, 330, 'Wake the sponge gallery receiver', {
        hidden: true, requiresDevices: [{ deviceId: 'north-deflector', value: 2 }],
        blockedHint: 'Align the north pressure deflector to send flow into the sponge gallery.'
      }),
      device('lower-lock-valve', 'toggle', 3500, 340, 'Open the lower transit lock', {
        requiresDevices: [{ deviceId: 'hidden-sponge-receiver', value: true }],
        blockedHint: 'Use sonar to find and activate the sponge gallery relay first.'
      }),
      device('transit-relief-wheel', 'rotate', 4250, 330, 'Set the transit relief wheel', {
        target: 1, requiresDevices: [{ deviceId: 'lower-lock-valve', value: true }],
        blockedHint: 'Open the lower transit lock before setting the relief wheel.'
      })
    ],
    currents: [
      { x: 820, y: 280, w: 820, h: 180, vx: 120, vy: 0, when: { deviceId: 'north-deflector', value: 2 } },
      { x: 1900, y: 280, w: 820, h: 180, vx: 105, vy: 0, when: { deviceId: 'hidden-sponge-receiver', value: true } },
      { x: 3000, y: 280, w: 900, h: 180, vx: 115, vy: 0, when: { deviceId: 'lower-lock-valve', value: true } }
    ],
    required: [
      { deviceId: 'north-station-valve', value: true },
      { deviceId: 'north-deflector', value: 2 },
      { deviceId: 'hidden-sponge-receiver', value: true },
      { deviceId: 'lower-lock-valve', value: true },
      { deviceId: 'transit-relief-wheel', value: 1 }
    ]
  },
  15: {
    id: 'aurora-vault', title: 'Wake the Aurora Vault',
    sequence: ['low-beacon', 'vault-beacon', 'crown-beacon'],
    sonarRange: 900,
    devices: [
      device('low-beacon', 'activate', 760, 335, 'Low aurora beacon'),
      device('vault-beacon', 'activate', 2240, 335, 'Vault aurora beacon', {
        requiresDevices: [{ deviceId: 'low-beacon', value: true }],
        blockedHint: 'Activate the low aurora beacon before the vault beacon.'
      }),
      device('hidden-archive-receiver', 'activate', 4250, 330, 'Hidden archive receiver', {
        hidden: true, requiresDevices: [{ deviceId: 'aurora-prism', value: true }],
        blockedHint: 'Focus the prism wheel and light the aurora prism before activating the archive receiver.'
      }),
      device('crown-beacon', 'activate', 3730, 335, 'Crown aurora beacon', {
        requiresDevices: [{ deviceId: 'vault-beacon', value: true }],
        blockedHint: 'Activate the vault aurora beacon before the crown beacon.'
      }),
      device('prism-wheel', 'rotate', 4050, 330, 'Align the prism wheel', {
        target: 2, requiresSequence: true,
        requiresDevices: [{ deviceId: 'crown-beacon', value: true }],
        blockedHint: 'Restore all three aurora beacons before turning the prism wheel.'
      }),
      device('aurora-prism', 'receiver', 4600, 330, 'Aurora vault prism', { external: true })
    ],
    lightNetwork: {
      sources: [{ id: 'vault-lantern', x: 3400, y: 205, direction: { x: 650, y: 125 }, maxDistance: 1500 }],
      mirrors: [{ deviceId: 'prism-wheel', x: 4050, y: 330, radius: 26, normals: beamNormals(2, { x: -0.095, y: 0.995 }) }],
      receivers: [{ id: 'aurora-prism', x: 4600, y: 330, radius: 28 }]
    },
    required: [
      { deviceId: 'low-beacon', value: true },
      { deviceId: 'vault-beacon', value: true },
      { deviceId: 'hidden-archive-receiver', value: true },
      { deviceId: 'crown-beacon', value: true },
      { deviceId: 'prism-wheel', value: 2 },
      { deviceId: 'aurora-prism', value: true }
    ],
    bossWeakness: { label: 'Ice Leviathan heart', windowMs: 1900 }
  },
  17: {
    id: 'black-smoker-fields', title: 'Stabilize the Three Smoker Vents', sonarRange: 850,
    phases: [{
      id: 'smoker-pulse', periodMs: 4200, activeMs: 1800, offsetMs: 0,
      label: 'SMOKER PULSE', activeLabel: 'SURGE', restLabel: 'QUIET',
      x: 2650, y: 238
    }],
    devices: [
      device('hidden-smoker-receiver', 'activate', 760, 335, 'Hidden smoker receiver', { hidden: true }),
      device('west-basalt-baffle', 'rotate', 1500, 335, 'Turn the western basalt baffle', {
        target: 2, requiresDevices: [{ deviceId: 'hidden-smoker-receiver', value: true }],
        blockedHint: 'Use sonar to find and wake the hidden smoker receiver before turning the western baffle.'
      }),
      device('smoker-core', 'move', 2500, 345, 'Guide the basalt core through the pulse lane', {
        positions: 2, target: 1, pushable: true, w: 56, h: 46,
        bounds: { minX: 2440, maxX: 2840, minY: 295, maxY: 425 },
        stops: [{ x: 2500, y: 345 }, { x: 2840, y: 345 }],
        requiresDevices: [{ deviceId: 'west-basalt-baffle', value: 2 }],
        blockedHint: 'Align the western basalt baffle before guiding the core through the pulse lane.'
      }),
      device('smoker-cradle', 'plate', 2840, 345, 'Basalt smoker cradle', { w: 108, h: 52, linkedObject: 'smoker-core' }),
      device('east-basalt-baffle', 'rotate', 3600, 335, 'Turn the eastern basalt baffle', {
        target: 3, requiresDevices: [{ deviceId: 'smoker-cradle', value: true }],
        blockedHint: 'Seat the basalt core in its cradle before turning the eastern baffle.'
      }),
      device('smoker-regulator', 'activate', 4250, 330, 'Stabilize the smoker regulator', {
        requiresDevices: [{ deviceId: 'east-basalt-baffle', value: 3 }],
        blockedHint: 'Align the eastern basalt baffle before stabilizing the regulator.'
      })
    ],
    currents: [
      { x: 1320, y: 280, w: 560, h: 180, vx: 95, vy: -8, when: { deviceId: 'west-basalt-baffle', value: 2 } },
      { x: 2440, y: 280, w: 440, h: 180, vx: 105, vy: 0, when: { phaseId: 'smoker-pulse', active: true } },
      { x: 3340, y: 280, w: 560, h: 180, vx: 90, vy: 8, when: { deviceId: 'east-basalt-baffle', value: 3 } }
    ],
    required: [
      { deviceId: 'hidden-smoker-receiver', value: true },
      { deviceId: 'west-basalt-baffle', value: 2 },
      { deviceId: 'smoker-core', value: 1 },
      { deviceId: 'smoker-cradle', value: true },
      { deviceId: 'east-basalt-baffle', value: 3 },
      { deviceId: 'smoker-regulator', value: true }
    ]
  },
  18: {
    id: 'abyssal-engine', title: 'Restart the Abyssal Engine', sonarRange: 900,
    devices: [
      device('intake-valve', 'toggle', 700, 340, 'Open the engine intake valve'),
      device('intake-deflector', 'rotate', 1450, 335, 'Align the intake deflector', {
        target: 2, requiresDevices: [{ deviceId: 'intake-valve', value: true }],
        blockedHint: 'Open the engine intake valve before turning the intake deflector.'
      }),
      device('hidden-echo-receiver', 'activate', 2300, 330, 'Wake the hidden echo coil', {
        hidden: true, requiresDevices: [{ deviceId: 'intake-prism', value: true }],
        blockedHint: 'Align the intake deflector until the intake prism lights before waking the echo coil.'
      }),
      device('pressure-coil', 'toggle', 3000, 340, 'Open the pressure coil', {
        requiresDevices: [{ deviceId: 'hidden-echo-receiver', value: true }],
        blockedHint: 'Use sonar to locate and wake the hidden echo coil before opening the pressure coil.'
      }),
      device('light-coil', 'rotate', 3600, 335, 'Focus the engine light coil', {
        target: 3, requiresDevices: [{ deviceId: 'pressure-coil', value: true }],
        blockedHint: 'Open the pressure coil before focusing the engine light coil.'
      }),
      device('intake-prism', 'receiver', 1900, 335, 'Intake prism', { external: true }),
      device('engine-prism', 'receiver', 4400, 335, 'Engine prism', { external: true }),
      device('engine-heart', 'activate', 4250, 330, 'Restart the abyssal engine heart', {
        requiresDevices: [
          { deviceId: 'light-coil', value: 3 },
          { deviceId: 'engine-prism', value: true }
        ],
        blockedHint: 'Focus the light coil until the engine prism is illuminated.'
      })
    ],
    lightNetwork: {
      sources: [
        { id: 'intake-lantern', x: 700, y: 205, direction: { x: 750, y: 130 }, maxDistance: 1800 },
        { id: 'engine-lantern', x: 3000, y: 205, direction: { x: 600, y: 130 }, maxDistance: 1800 }
      ],
      mirrors: [
        { deviceId: 'intake-deflector', x: 1450, y: 335, radius: 26, normals: beamNormals(2, { x: -0.086, y: 0.996 }) },
        { deviceId: 'light-coil', x: 3600, y: 335, radius: 26, normals: beamNormals(3, { x: -0.113, y: 0.994 }) }
      ],
      receivers: [
        { id: 'intake-prism', x: 1900, y: 335, radius: 28 },
        { id: 'engine-prism', x: 4400, y: 335, radius: 28 }
      ]
    },
    currents: [
      { x: 820, y: 280, w: 820, h: 180, vx: 115, vy: 0, when: { deviceId: 'intake-deflector', value: 2 } },
      { x: 2200, y: 280, w: 850, h: 180, vx: 0, vy: -115, when: { deviceId: 'pressure-coil', value: true } },
      { x: 3200, y: 280, w: 850, h: 180, vx: 120, vy: 0, when: { deviceId: 'light-coil', value: 3 } }
    ],
    required: [
      { deviceId: 'intake-valve', value: true },
      { deviceId: 'intake-deflector', value: 2 },
      { deviceId: 'hidden-echo-receiver', value: true },
      { deviceId: 'pressure-coil', value: true },
      { deviceId: 'light-coil', value: 3 },
      { deviceId: 'intake-prism', value: true },
      { deviceId: 'engine-prism', value: true },
      { deviceId: 'engine-heart', value: true }
    ],
    bossWeakness: { label: 'Hadal Sovereign core', windowMs: 1700 }
  },
  19: {
    id: 'rune-fjords', title: 'Restore the Three Fjord Runes', sonarRange: 900,
    sequence: ['shore-rune', 'tide-rune', 'sky-rune'],
    devices: [
      device('shore-rune', 'activate', 700, 335, 'Shore rune'),
      device('tide-rune', 'activate', 2150, 335, 'Tide rune', {
        requiresDevices: [{ deviceId: 'shore-rune', value: true }],
        blockedHint: 'Restore the shore rune before activating the tide rune.'
      }),
      device('sky-rune', 'activate', 3650, 335, 'Hidden sky rune', {
        hidden: true, requiresDevices: [{ deviceId: 'tide-rune', value: true }],
        blockedHint: 'Restore the tide rune before activating the hidden sky rune.'
      }),
      device('fjord-gate', 'rotate', 4250, 330, 'Align the fjord gate', {
        target: 1, requiresSequence: true,
        requiresDevices: [{ deviceId: 'sky-rune', value: true }],
        blockedHint: 'Restore all three fjord runes before aligning the gate.'
      }),
      device('fjord-prism', 'receiver', 4650, 330, 'Fjord prism', { external: true })
    ],
    lightNetwork: {
      sources: [{ id: 'fjord-lantern', x: 3650, y: 205, direction: { x: 600, y: 125 }, maxDistance: 1300 }],
      mirrors: [{ deviceId: 'fjord-gate', x: 4250, y: 330, radius: 26, normals: beamNormals(1, { x: -0.103, y: 0.995 }) }],
      receivers: [{ id: 'fjord-prism', x: 4650, y: 330, radius: 28 }]
    },
    currents: [{ x: 2600, y: 280, w: 700, h: 180, vx: 105, vy: 0, when: { deviceId: 'tide-rune', value: true } }],
    required: [
      { deviceId: 'shore-rune', value: true },
      { deviceId: 'tide-rune', value: true },
      { deviceId: 'sky-rune', value: true },
      { deviceId: 'fjord-gate', value: 1 },
      { deviceId: 'fjord-prism', value: true }
    ]
  },
  20: {
    id: 'roots-of-yggdrasil', title: 'Reconnect the World Roots', sonarRange: 900,
    sequence: ['hidden-root-rune-a', 'hidden-root-rune-b'],
    devices: [
      device('west-root-weight', 'move', 850, 345, 'Seat the western root weight', {
        positions: 2, target: 1, pushable: true, w: 52, h: 42,
        bounds: { minX: 790, maxX: 1200, minY: 300, maxY: 420 },
        stops: [{ x: 850, y: 345 }, { x: 1200, y: 345 }]
      }),
      device('west-root-plate', 'plate', 1200, 345, 'Western root cradle', { w: 104, h: 50, linkedObject: 'west-root-weight' }),
      device('root-current-valve', 'toggle', 2200, 340, 'Open the World Tree current'),
      device('hidden-root-rune-a', 'activate', 2300, 330, 'First hidden root rune', {
        hidden: true, requiresDevices: [{ deviceId: 'root-current-valve', value: true }],
        blockedHint: 'Open the World Tree current before searching for its root runes.'
      }),
      device('hidden-root-rune-b', 'activate', 2650, 330, 'Second hidden root rune', {
        hidden: true, requiresDevices: [{ deviceId: 'hidden-root-rune-a', value: true }],
        blockedHint: 'Activate the first hidden root rune before the second.'
      }),
      device('east-root-weight', 'move', 3300, 345, 'Seat the eastern root weight', {
        positions: 2, target: 1, pushable: true, w: 52, h: 42,
        requiresDevices: [{ deviceId: 'hidden-root-rune-b', value: true }],
        blockedHint: 'Restore both hidden root runes before moving the eastern root weight.',
        bounds: { minX: 3240, maxX: 3600, minY: 300, maxY: 420 },
        stops: [{ x: 3300, y: 345 }, { x: 3600, y: 345 }]
      }),
      device('east-root-plate', 'plate', 3600, 345, 'Eastern root cradle', { w: 104, h: 50, linkedObject: 'east-root-weight' }),
      device('world-tree-mirror', 'rotate', 4150, 335, 'Focus the World Tree mirror', {
        target: 2, requiresDevices: [
          { deviceId: 'west-root-plate', value: true },
          { deviceId: 'east-root-plate', value: true }
        ],
        blockedHint: 'Seat both root weights in their cradles before focusing the World Tree mirror.'
      }),
      device('world-root-prism', 'receiver', 4600, 335, 'World root prism', { external: true })
    ],
    lightNetwork: {
      sources: [{ id: 'world-tree-lantern', x: 2650, y: 205, direction: { x: 1500, y: 130 }, maxDistance: 2200 }],
      mirrors: [{ deviceId: 'world-tree-mirror', x: 4150, y: 335, radius: 26, normals: beamNormals(2, { x: -0.043, y: 0.999 }) }],
      receivers: [{ id: 'world-root-prism', x: 4600, y: 335, radius: 28 }]
    },
    currents: [
      { x: 760, y: 280, w: 500, h: 180, vx: 105, vy: 0, when: { deviceId: 'root-current-valve', value: true } },
      { x: 3160, y: 280, w: 500, h: 180, vx: 105, vy: 0, when: { deviceId: 'root-current-valve', value: true } }
    ],
    required: [
      { deviceId: 'west-root-weight', value: 1 },
      { deviceId: 'west-root-plate', value: true },
      { deviceId: 'root-current-valve', value: true },
      { deviceId: 'hidden-root-rune-a', value: true },
      { deviceId: 'hidden-root-rune-b', value: true },
      { deviceId: 'east-root-weight', value: 1 },
      { deviceId: 'east-root-plate', value: true },
      { deviceId: 'world-tree-mirror', value: 2 },
      { deviceId: 'world-root-prism', value: true }
    ]
  },
  21: {
    id: 'ragnarok-sanctum', title: 'Unseal the Ragnarok Sanctum', sonarRange: 900,
    sequence: ['fjord-rune-a', 'fjord-rune-b', 'fjord-rune-c'],
    devices: [
      device('fjord-rune-a', 'activate', 700, 335, 'First fjord rune'),
      device('fjord-rune-b', 'activate', 1500, 335, 'Second fjord rune', {
        requiresDevices: [{ deviceId: 'fjord-rune-a', value: true }],
        blockedHint: 'Activate the first fjord rune before the second.'
      }),
      device('fjord-rune-c', 'activate', 2500, 335, 'Hidden sky rune', {
        hidden: true, requiresDevices: [{ deviceId: 'fjord-rune-b', value: true }],
        blockedHint: 'Activate the second fjord rune before the hidden sky rune.'
      }),
      device('root-valve', 'toggle', 2850, 340, 'Open the World Root current', {
        requiresSequence: true, requiresDevices: [{ deviceId: 'fjord-rune-c', value: true }],
        blockedHint: 'Restore all three fjord runes before opening the World Root current.'
      }),
      device('root-anchor', 'move', 3000, 345, 'Seat the final root anchor', {
        positions: 2, target: 1, pushable: true, w: 56, h: 46,
        requiresDevices: [{ deviceId: 'root-valve', value: true }],
        blockedHint: 'Open the World Root current before moving the final root anchor.',
        bounds: { minX: 2940, maxX: 3400, minY: 295, maxY: 425 },
        stops: [{ x: 3000, y: 345 }, { x: 3400, y: 345 }]
      }),
      device('root-cradle', 'plate', 3400, 345, 'Sanctum root cradle', { w: 108, h: 52, linkedObject: 'root-anchor' }),
      device('hidden-aurora-receiver', 'activate', 3650, 330, 'Hidden aurora seal', {
        hidden: true, requiresDevices: [
          { deviceId: 'root-cradle', value: true },
          { deviceId: 'sanctum-prism', value: true }
        ],
        blockedHint: 'Seat the root anchor, then align the sanctum wheel and illuminate its prism.'
      }),
      device('sanctum-wheel', 'rotate', 4250, 330, 'Align the Ragnarok wheel', {
        target: 2, requiresDevices: [{ deviceId: 'root-cradle', value: true }],
        blockedHint: 'Seat the final root anchor in its cradle before aligning the Ragnarok wheel.'
      }),
      device('sanctum-prism', 'receiver', 4650, 330, 'Sanctum prism', { external: true })
    ],
    lightNetwork: {
      sources: [{ id: 'sanctum-lantern', x: 2500, y: 205, direction: { x: 1750, y: 125 }, maxDistance: 2300 }],
      mirrors: [{ deviceId: 'sanctum-wheel', x: 4250, y: 330, radius: 26, normals: beamNormals(2, { x: -0.036, y: 0.999 }) }],
      receivers: [{ id: 'sanctum-prism', x: 4650, y: 330, radius: 28 }]
    },
    currents: [{ x: 2940, y: 280, w: 500, h: 180, vx: 105, vy: 0, when: { deviceId: 'root-valve', value: true } }],
    required: [
      { deviceId: 'fjord-rune-a', value: true },
      { deviceId: 'fjord-rune-b', value: true },
      { deviceId: 'fjord-rune-c', value: true },
      { deviceId: 'root-valve', value: true },
      { deviceId: 'root-anchor', value: 1 },
      { deviceId: 'root-cradle', value: true },
      { deviceId: 'hidden-aurora-receiver', value: true },
      { deviceId: 'sanctum-wheel', value: 2 },
      { deviceId: 'sanctum-prism', value: true }
    ],
    bossWeakness: { label: 'Frost Jotunn rune heart', windowMs: 1600 }
  }

});

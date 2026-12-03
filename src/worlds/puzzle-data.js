/**
 * Interactive puzzle definitions for campaign levels 1–9.
 * Coordinates are world-space device centres in the authored 4,800px level.
 * Values are deliberately data-driven so the runtime can validate and persist them.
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
    required: all('blue-anemone', 'crosscurrent-anemone', 'hollow-anemone', 'garden-lantern')
  },
  3: {
    id: 'heart-of-the-reef', title: 'Restore the Three Reef Hearts',
    devices: [
      device('tide-heart', 'activate', 820, 330, 'Tide heart'),
      device('glow-heart', 'activate', 2250, 330, 'Glow heart'),
      device('root-heart', 'activate', 3650, 330, 'Root heart')
    ],
    required: all('tide-heart', 'glow-heart', 'root-heart')
  },
  4: {
    id: 'forgotten-entrance', title: 'Align the Guardian Mirrors',
    devices: [
      device('forecourt-mirror', 'rotate', 760, 340, 'Forecourt statue', { target: 1 }),
      device('gallery-mirror', 'rotate', 2180, 340, 'Gallery mirror', { target: 3 }),
      device('court-mirror', 'rotate', 3630, 340, 'Guardian statue', { target: 2 })
    ],
    required: [
      { deviceId: 'forecourt-mirror', value: 1 },
      { deviceId: 'gallery-mirror', value: 3 },
      { deviceId: 'court-mirror', value: 2 }
    ]
  },
  5: {
    id: 'flooded-archives', title: 'Restore Power to the Archive Lift',
    devices: [
      device('reservoir-gate', 'toggle', 720, 340, 'Lower reservoir sluice'),
      device('west-current-gate', 'toggle', 1900, 340, 'West current valve'),
      device('east-waterwheel-gate', 'toggle', 3050, 340, 'East waterwheel sluice'),
      device('archive-weight', 'move', 3860, 350, 'Move the stone weight to its cradle', { positions: 3 })
    ],
    required: [
      { deviceId: 'reservoir-gate', value: true },
      { deviceId: 'west-current-gate', value: false },
      { deviceId: 'east-waterwheel-gate', value: true },
      { deviceId: 'archive-weight', value: 2 }
    ]
  },
  6: {
    id: 'colossus-sanctuary', title: 'Awaken the Colossus',
    devices: [
      device('weight-gallery', 'move', 850, 345, 'Set the sanctuary weight', { positions: 2 }),
      device('observatory-mirror', 'rotate', 2300, 330, 'Focus the observatory mirror', { target: 2 }),
      device('engine-valve-a', 'toggle', 3400, 340, 'Open the first pressure valve'),
      device('engine-valve-b', 'toggle', 3900, 340, 'Open the second pressure valve')
    ],
    required: [
      { deviceId: 'weight-gallery', value: 1 },
      { deviceId: 'observatory-mirror', value: 2 },
      { deviceId: 'engine-valve-a', value: true },
      { deviceId: 'engine-valve-b', value: true }
    ]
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
    required: all('echo-anchor', 'current-anchor', 'light-anchor')
  }
});

import test from 'node:test';
import assert from 'node:assert/strict';
import { LightBeamSystem } from '../../src/worlds/LightBeamSystem.js';
import { PuzzleSystem } from '../../src/worlds/PuzzleSystem.js';
import { createLevel } from '../../src/worlds/levels.js';

test('harmful statue-eye beams report player contacts with bounded beam width', () => {
  const system = new LightBeamSystem();
  system.configure({ sources: [{ id: 'statue-eye', x: 40, y: 0, direction: { x: 0, y: 1 },
    maxDistance: 180, harmful: true, hazardWidth: 20 }] });
  assert.equal(system.getHazardContacts({ x: 30, y: 70, w: 20, h: 24 })[0].id, 'statue-eye');
  assert.deepEqual(system.getHazardContacts({ x: 90, y: 70, w: 20, h: 24 }), []);
  assert.equal(system.result.segments[0].width, 20);
});

test('pushable shadow blockers stop harmful beams and clear when moved', () => {
  const network = { sources: [{ id: 'eye', x: 50, y: 0, direction: { x: 0, y: 1 },
    maxDistance: 180, harmful: true }] };
  const system = new LightBeamSystem(); system.configure(network);
  const shield = { id: 'relic-shield', x: 26, y: 72, w: 48, h: 36, blocksLight: true };
  const blocked = system.update(new Map(), [shield]);
  assert.equal(blocked.segments[0].hitType, 'obstacle');
  assert.deepEqual(system.getHazardContacts({ x: 40, y: 120, w: 20, h: 20 }), []);
  const clear = system.update(new Map(), [{ ...shield, x: 100 }]);
  assert.equal(clear.segments[0].hitType, 'range');
  assert.equal(system.getHazardContacts({ x: 40, y: 120, w: 20, h: 20 })[0].id, 'eye');
});

test('a mirror redirects a beam onto its authored sentry sensor', () => {
  const network = {
    sources: [{ id: 'sentinel-lamp', x: 0, y: 0, direction: { x: 1, y: 0 }, maxDistance: 240, harmful: true }],
    mirrors: [{ deviceId: 'deflector', x: 100, y: 0, radius: 10, normals: [
      { x: 1, y: 0 }, { x: Math.SQRT1_2, y: -Math.SQRT1_2 }
    ] }],
    receivers: [{ id: 'sentry-sensor', x: 100, y: 90, radius: 12 }]
  };
  const system = new LightBeamSystem(); system.configure(network);
  const result = system.update(new Map([['deflector', 1]]));
  assert.equal(result.receivers[0].active, true);
  assert.equal(system.getHazardContacts({ x: 90, y: 70, w: 20, h: 20 })[0].id, 'sentinel-lamp');
});

test('Level 4 authors an optional shield, harmful eye beam and mirror-to-sensor route', () => {
  const level = createLevel(4);
  const shield = level.puzzle.devices.find(item => item.id === 'sentinel-shield');
  assert.equal(shield.blocksLight, true);
  const puzzle = new PuzzleSystem(); puzzle.start(level.puzzle);
  assert.equal(puzzle.getLightOccluders()[0].id, 'sentinel-shield');
  assert.ok(level.puzzle.lightNetwork.sources.some(source => source.id === 'statue-eye-beam' && source.harmful));
  assert.ok(level.puzzle.lightNetwork.receivers.some(receiver => receiver.id === 'sentinel-sensor'));
  const states = new Map(puzzle.states); states.set('sentinel-deflector', 1);
  const beams = new LightBeamSystem(); beams.configure(level.puzzle.lightNetwork, level.platforms);
  const result = beams.update(states, puzzle.getLightOccluders());
  assert.equal(result.receivers.find(receiver => receiver.id === 'sentinel-sensor').active, true);
});

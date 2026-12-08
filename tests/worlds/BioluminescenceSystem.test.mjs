import test from 'node:test';
import assert from 'node:assert/strict';
import { BioluminescenceSystem, traceLightVisibility } from '../../src/worlds/BioluminescenceSystem.js';
import { createLevel } from '../../src/worlds/levels.js';

test('unoccluded lights reveal a bounded circular visibility region', () => {
  const polygon = traceLightVisibility({ x: 100, y: 80, radius: 140 });
  assert.equal(polygon.length, 32);
  assert.ok(polygon.every(point => Math.hypot(point.x - 100, point.y - 80) <= 140.001));
});

test('solid geometry clips light while explicitly non-blocking geometry does not', () => {
  const light = { x: 0, y: 0, radius: 160 };
  const wall = { id: 'wall', x: 40, y: -20, w: 12, h: 40 };
  const blocked = traceLightVisibility(light, [wall]);
  const open = traceLightVisibility(light, [{ ...wall, blocksLight: false }]);
  assert.ok(blocked.some(point => point.x <= 40.01));
  assert.ok(blocked.every(point => Math.hypot(point.x, point.y) <= 160.001));
  assert.equal(open.length, 32);
  assert.ok(open.some(point => point.x > 150));
});

test('Deep Sea Trench levels author bounded glowfish and an accessible player lantern', () => {
  for (const number of [7, 8, 9]) {
    const level = createLevel(number);
    assert.equal(level.bioluminescence.enabled, true);
    assert.ok(level.bioluminescence.ambientAlpha > 0 && level.bioluminescence.ambientAlpha <= 0.82);
    assert.ok(level.bioluminescence.sources.length >= 2);
    assert.ok(level.bioluminescence.sources.every(source =>
      source.kind === 'glowfish' || source.kind === 'sponge' || source.kind === 'crystal'));
  }
  assert.equal(createLevel(6).bioluminescence, null);
  assert.equal(createLevel(10).bioluminescence, null);
});

test('player lanterns and live seedshots add bounded moving light sources', () => {
  const system = new BioluminescenceSystem();
  const player = { x: 20, y: 30, width: 60, height: 40, alive: true };
  const projectiles = [
    { x: 140, y: 50, kind: 'seedshot', alive: true },
    { x: 180, y: 50, kind: 'seedshot', consumed: true },
    { x: 220, y: 50, kind: 'other', alive: true }
  ];
  const sources = system.update({
    enabled: true, ambientAlpha: 0.7, playerRadius: 180, sporeRadius: 90,
    sources: [{ id: 'fish', x: 300, y: 100, radius: 130, kind: 'glowfish' }]
  }, [player], projectiles, []);
  assert.equal(sources.length, 3);
  assert.equal(sources[1].kind, 'lantern');
  assert.equal(sources[1].x, 50);
  assert.equal(sources[2].kind, 'spore');
  assert.equal(sources[2].radius, 90);
  assert.equal(system.ambientAlpha, 0.7);
});

test('light count and radius are capped and disabled levels clear their light state', () => {
  const system = new BioluminescenceSystem();
  const sources = Array.from({ length: 40 }, (_, index) => ({
    id: `light-${index}`, x: index * 10, y: 0, radius: 900, kind: 'glowfish'
  }));
  const result = system.update({ enabled: true, sources }, [], [], []);
  assert.equal(result.length, 12);
  assert.equal(result[0].radius, 280);
  assert.deepEqual(system.update(null), []);
  assert.equal(system.ambientAlpha, 0);
});

test('render safely skips when a canvas scratch surface is unavailable', () => {
  const system = new BioluminescenceSystem();
  system.update({ enabled: true, sources: [{ x: 20, y: 20, radius: 80 }] });
  assert.equal(system.render({}), false);
});

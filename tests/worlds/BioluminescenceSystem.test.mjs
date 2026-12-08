import test from 'node:test';
import assert from 'node:assert/strict';
import { BioluminescenceSystem, traceLightVisibility } from '../../src/worlds/BioluminescenceSystem.js';
import { createLevel } from '../../src/worlds/levels.js';
import { GAME_CONFIG } from '../../src/game-config.js';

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
  assert.equal(sources[0].kind, 'lantern');
  assert.equal(sources[0].x, 50);
  assert.equal(sources[1].kind, 'glowfish');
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
  assert.equal(result.length, 8, 'authored scenery lights are capped to leave player/spore slots');
  assert.equal(result[0].radius, 280);
  assert.deepEqual(system.update(null), []);
  assert.equal(system.ambientAlpha, 0);
});

test('render safely skips when a canvas scratch surface is unavailable', () => {
  const system = new BioluminescenceSystem();
  system.update({ enabled: true, sources: [{ x: 20, y: 20, radius: 80 }] });
  assert.equal(system.render({}), false);
});


test('co-op lanterns keep reserved source slots ahead of a crowded authored light field', () => {
  const system = new BioluminescenceSystem();
  const players = [
    { x: 10, y: 20, width: 40, height: 30, alive: true },
    { x: 310, y: 20, width: 40, height: 30, alive: true }
  ];
  const authored = Array.from({ length: 30 }, (_, index) => ({
    id: `authored-${index}`, x: index * 12, y: 120, radius: 300, kind: 'crystal'
  }));
  const spores = Array.from({ length: 8 }, (_, index) => ({
    x: index * 20, y: 220, kind: 'seedshot', alive: true
  }));
  const sources = system.update({
    enabled: true, sources: authored, playerRadius: 170, sporeRadius: 100
  }, players, spores, []);
  assert.equal(sources.length, 12);
  assert.deepEqual(sources.slice(0, 2).map(source => source.kind), ['lantern', 'lantern']);
  assert.deepEqual(sources.slice(0, 2).map(source => source.x), [30, 330]);
  assert.equal(sources.filter(source => source.kind === 'crystal').length, 8);
  assert.equal(sources.filter(source => source.kind === 'spore').length, 2);
});

test('darkness mask uses logical dimensions and restores source-over before each frame', () => {
  const system = new BioluminescenceSystem();
  system.update({ enabled: true, sources: [{ x: 100, y: 100, radius: 90 }] });
  let blendAtFill = null;
  let mask;
  const gradient = { addColorStop() {} };
  const layer = {
    globalCompositeOperation: 'source-over',
    fillRect() { blendAtFill = this.globalCompositeOperation; },
    save() {}, restore() {}, beginPath() {}, moveTo() {}, lineTo() {}, closePath() {}, clip() {},
    createRadialGradient() { return gradient; }, fill() {}, arc() {}
  };
  const draws = [];
  const canvas = {
    width: GAME_CONFIG.canvas.width * 2, height: GAME_CONFIG.canvas.height * 2,
    ownerDocument: { createElement() {
      mask = { width: 0, height: 0, getContext() { return layer; } };
      return mask;
    } }
  };
  const ctx = {
    canvas, save() {}, restore() {}, drawImage(...args) { draws.push(args); }, strokeRect() {}
  };
  assert.equal(system.render(ctx), true);
  assert.equal(mask.width, GAME_CONFIG.canvas.width);
  assert.equal(mask.height, GAME_CONFIG.canvas.height);
  assert.equal(blendAtFill, 'source-over');
  assert.equal(draws.length, 1);
  // A second frame must repaint darkness rather than erase the previous mask.
  blendAtFill = null;
  assert.equal(system.render(ctx), true);
  assert.equal(blendAtFill, 'source-over');
  assert.equal(draws.length, 2);
});


test('non-finite lantern and spore tuning falls back to safe bounded defaults', () => {
  const system = new BioluminescenceSystem();
  const player = { x: 0, y: 0, width: 40, height: 30, alive: true };
  const sources = system.update({
    enabled: true, ambientAlpha: Number.NaN, playerRadius: Number.NaN, sporeRadius: Infinity
  }, [player], [{ x: 80, y: 20, kind: 'seedshot', alive: true }], []);
  assert.equal(system.ambientAlpha, 0.66);
  assert.equal(sources[0].radius, 176);
  assert.equal(sources[1].radius, 92);
});


test('overlapping lanterns each cut a fresh visibility window and hazards keep a shape outline', () => {
  const system = new BioluminescenceSystem();
  const players = [
    { x: 40, y: 50, width: 40, height: 30, alive: true },
    { x: 150, y: 50, width: 40, height: 30, alive: true }
  ];
  system.update({ enabled: true, ambientAlpha: 0.7, playerRadius: 180 }, players, [], [
    { id: 'wall', x: 110, y: 0, w: 12, h: 180 },
    { id: 'glass', x: 210, y: 0, w: 12, h: 180, blocksLight: false }
  ]);

  let mask;
  let clips = 0;
  let gradients = 0;
  const layer = {
    globalCompositeOperation: 'source-over',
    fillRect() {},
    save() {}, restore() {}, beginPath() {}, moveTo() {}, lineTo() {}, closePath() {},
    clip() { clips += 1; },
    createRadialGradient() { gradients += 1; return { addColorStop() {} }; },
    fill() {}, arc() {}
  };
  const outlines = [];
  const canvas = {
    width: GAME_CONFIG.canvas.width, height: GAME_CONFIG.canvas.height,
    ownerDocument: { createElement() {
      mask = { width: 0, height: 0, getContext: () => layer };
      return mask;
    } }
  };
  const ctx = {
    canvas, save() {}, restore() {}, drawImage() {},
    strokeRect(...rect) { outlines.push(rect); }
  };

  assert.equal(system.render(ctx, 10, 20, [{ x: 30, y: 45, w: 24, h: 18 }]), true);
  assert.equal(clips, 2, 'each player lantern contributes its own occluded visibility window');
  assert.equal(gradients, 2, 'overlapping light radii are both composited into the same mask');
  assert.deepEqual(outlines, [[20, 25, 24, 18]], 'hazard shape remains outlined after the darkness mask');
  assert.equal(mask.width, GAME_CONFIG.canvas.width);
  assert.equal(mask.height, GAME_CONFIG.canvas.height);
});

test('visibility tracing is deterministic and ignores non-blocking geometry', () => {
  const light = { x: 0, y: 0, radius: 220 };
  const wall = { id: 'wall', x: 60, y: -30, w: 16, h: 60 };
  const window = { id: 'window', x: 120, y: -20, w: 12, h: 40, blocksLight: false };
  const blocked = traceLightVisibility(light, [wall]);
  assert.deepEqual(traceLightVisibility(light, [wall, window]), blocked,
    'non-blocking geometry must not change the shadow polygon');
  assert.deepEqual(traceLightVisibility(light, [wall]), blocked,
    'the same world geometry produces a deterministic polygon');
  assert.ok(blocked.some(point => point.x <= 60.01), 'solid wall clips the visibility boundary');
});

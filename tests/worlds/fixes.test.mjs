import test from 'node:test';
import assert from 'node:assert/strict';
import { createGameRuntime } from '../../src/main.js';
import { EventBus } from '../../src/event-bus.js';
import { GAME_CONFIG } from '../../src/game-config.js';
import { ProgressionManager } from '../../src/progression/ProgressionManager.js';
import { SaveManager } from '../../src/save/index.js';

const cleanup = game => { game.dispose(); game.world.encounters.clearEnemies(); };

test('event bus invokes later listeners even when an earlier listener throws', () => {
  const bus = new EventBus(), seen = [];
  bus.on('tick', () => { throw new Error('first failed'); });
  bus.on('tick', () => seen.push('second'));
  assert.throws(() => bus.emit('tick'), /first failed/);
  assert.deepEqual(seen, ['second']);
});

test('event bus aggregates multiple listener failures after notifying everyone', () => {
  const bus = new EventBus();
  bus.on('tick', () => { throw new Error('one'); });
  bus.on('tick', () => { throw new Error('two'); });
  assert.throws(() => bus.emit('tick'), error => error instanceof AggregateError && error.errors.length === 2);
});

test('input exposes live control state and releases all held controls', () => {
  const game = createGameRuntime({ audioEnabled: false });
  try {
    assert.equal(game.input.left, false);
    game.input.setControl('left', true);
    assert.equal(game.input.left, true);
    assert.equal(game.input.isDown('KeyA'), true);
    game.input.releaseAll();
    assert.equal(game.input.left, false);
  } finally { cleanup(game); }
});

test('level labels are shared for campaign and bonus stages', () => {
  const game = createGameRuntime({ audioEnabled: false, profile: { badges: Array.from({ length: 21 }, (_, i) => i + 1) } });
  try {
    assert.equal(game.world.levelLabel, '');
    game.startLevel(1);
    assert.equal(game.world.levelLabel, 1);
    game.startBonusLevel(4);
    assert.equal(game.world.levelLabel, 'BONUS 4/7');
  } finally { cleanup(game); }
});

test('void-fall recovery timer counts down once per update', () => {
  const game = createGameRuntime({ audioEnabled: false });
  try {
    game.startLevel(1);
    game.world.fallRecoveryMs = 1000;
    game.world.update(0.1, game.state, game.events, game.input);
    assert.ok(Math.abs(game.world.fallRecoveryMs - 900) < 1e-6);
  } finally { cleanup(game); }
});

test('bonus campaign unlock is idempotent', () => {
  const bus = new EventBus(), seen = [];
  bus.on('bonus.unlocked', event => seen.push(event));
  const progression = new ProgressionManager({ events: bus, totalLevels: 21 });
  progression.unlockBonusCampaign({ source: 'all-badges', stages: 7 });
  progression.unlockBonusCampaign({ source: 'all-badges', stages: 7 });
  assert.equal(seen.length, 1);
  assert.deepEqual(seen[0], { stages: 7, source: 'all-badges' });
});

test('campaign level completion announces level.completed once', () => {
  const game = createGameRuntime({ audioEnabled: false }), completed = [];
  game.events.on('level.completed', event => completed.push(event));
  try {
    const level = game.startLevel(1);
    game.player.x = level.exit.x; game.player.y = level.exit.y;
    game.player.vx = 0; game.player.vy = 0;
    game.world.update(1 / 60, game.state, game.events, game.input);
    assert.equal(game.world.completed, true);
    assert.equal(completed.length, 1);
  } finally { cleanup(game); }
});

test('long animation frames are split into bounded simulation steps', () => {
  const realRaf = globalThis.requestAnimationFrame, realCancel = globalThis.cancelAnimationFrame;
  let tick = null;
  globalThis.requestAnimationFrame = callback => { tick = callback; return 1; };
  globalThis.cancelAnimationFrame = () => {};
  const game = createGameRuntime({ audioEnabled: false }), steps = [];
  game.registerSystem({ update: dt => steps.push(dt) });
  try {
    assert.equal(game.start(), true);
    tick(0);
    tick(1000 / 15);
    const hitch = steps.slice(1);
    assert.ok(hitch.length >= 4);
    assert.ok(hitch.every(dt => dt <= GAME_CONFIG.physics.maxStep + 1e-9));
    assert.ok(Math.abs(hitch.reduce((a, b) => a + b, 0) - 1 / 15) < 1e-9);
  } finally {
    cleanup(game);
    if (realRaf === undefined) delete globalThis.requestAnimationFrame; else globalThis.requestAnimationFrame = realRaf;
    if (realCancel === undefined) delete globalThis.cancelAnimationFrame; else globalThis.cancelAnimationFrame = realCancel;
  }
});

test('save manager defaults match the current campaign and playable characters', () => {
  const saves = new SaveManager();
  assert.equal(saves.totalLevels, 21);
  assert.equal(saves.bonusStages, 7);
  assert.deepEqual(saves.characterTypes, ['orca', 'raccoon', 'octopus']);
});

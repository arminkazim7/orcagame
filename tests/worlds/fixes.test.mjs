import test from 'node:test';
import assert from 'node:assert/strict';
import { createGameRuntime } from '../../src/main.js';
import { EventBus } from '../../src/event-bus.js';
import { GAME_CONFIG } from '../../src/game-config.js';
import { ProgressionManager } from '../../src/progression/ProgressionManager.js';
import { SaveManager } from '../../src/save/index.js';
import { solvePuzzles } from '../helpers.js';

const cleanup = game => { game.dispose(); game.world.encounters.clearEnemies(); };

test('event bus dispatches every listener before rethrowing subscriber errors', () => {
  const bus = new EventBus(), seen = [];
  bus.on('sample', () => { throw new Error('first failed'); });
  bus.on('sample', () => seen.push('second'));
  assert.throws(() => bus.emit('sample'), /first failed/);
  assert.deepEqual(seen, ['second']);
});

test('event bus aggregates multiple listener failures', () => {
  const bus = new EventBus();
  bus.on('sample', () => { throw new Error('one'); });
  bus.on('sample', () => { throw new Error('two'); });
  assert.throws(() => bus.emit('sample'), error => error instanceof AggregateError && error.errors.length === 2);
});

test('input accessors reflect live controls and aliases', () => {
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

test('canonical level label is shared by campaign, bonus and final stages', () => {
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

test('bonus unlock notification is emitted once when the final badge is collected', () => {
  const game = createGameRuntime({ audioEnabled: false, profile: { badges: Array.from({ length: 20 }, (_, i) => i + 1) } });
  const unlocked = [];
  game.events.on('bonus.unlocked', event => unlocked.push(event));
  try {
    game.progression.unlockAllLevels();
    game.startLevel(21);
    const badge = game.world.level.collectibles.find(item => item.type === 'badge');
    const collect = () => {
      game.player.x = badge.x; game.player.y = badge.y;
      game.player.vx = 0; game.player.vy = 0;
      game.world.update(1 / 60, game.state, game.events, game.input);
    };
    collect();
    assert.equal(game.progression.bonusCampaignUnlocked, true);
    assert.equal(unlocked.length, 1);
    game.world.collectibleState.clear();
    collect();
    assert.equal(unlocked.length, 1);
  } finally { cleanup(game); }
});

test('bonus campaign unlock method is idempotent', () => {
  const bus = new EventBus(), seen = [];
  bus.on('bonus.unlocked', event => seen.push(event));
  const progression = new ProgressionManager({ events: bus, totalLevels: 21 });
  progression.unlockBonusCampaign();
  progression.unlockBonusCampaign();
  assert.equal(seen.length, 1);
  assert.deepEqual(seen[0], { stages: 7 });
});

test('campaign level completion emits the level-completed event once', () => {
  const game = createGameRuntime({ audioEnabled: false });
  const completed = [];
  game.events.on('level.completed', event => completed.push(event));
  try {
    const level = game.startLevel(1);
    solvePuzzles(game);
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
  const game = createGameRuntime({ audioEnabled: false });
  const steps = [];
  game.registerSystem({ update: dt => steps.push(dt) });
  try {
    assert.equal(game.start(), true);
    tick(0);
    assert.equal(steps.length, 0, 'the first frame only establishes the time base');
    tick(1000 / 15);
    const hitch = steps; // nothing ran on the first frame, so every recorded step belongs to the hitch
    assert.ok(hitch.length >= 4);
    assert.ok(hitch.every(dt => dt <= GAME_CONFIG.physics.maxStep + 1e-9));
    assert.ok(Math.abs(hitch.reduce((a, b) => a + b, 0) - 1 / 15) < 1e-9);
  } finally {
    cleanup(game);
    if (realRaf === undefined) delete globalThis.requestAnimationFrame; else globalThis.requestAnimationFrame = realRaf;
    if (realCancel === undefined) delete globalThis.cancelAnimationFrame; else globalThis.cancelAnimationFrame = realCancel;
  }
});

test('save manager defaults and custom character validation follow campaign config', () => {
  assert.equal(new SaveManager().totalLevels, 21);
  assert.deepEqual(new SaveManager({ characterTypes: ['orca'] }).characterTypes, ['orca']);
});

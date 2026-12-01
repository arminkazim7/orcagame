import test from 'node:test';
import assert from 'node:assert/strict';
import { EventBus } from '../../src/event-bus.js';
import { bindWorldEvents } from '../../src/ui/bindWorldEvents.js';
import { createGameRuntime } from '../../src/main.js';

const recorder = () => {
  const calls = [];
  const ui = new Proxy({}, { get: (_t, name) => (...args) => { calls.push([name, ...args]); } });
  return { ui, calls };
};

test('world events become the matching screens, and unsubscribing stops them', () => {
  const bus = new EventBus();
  const { ui, calls } = recorder();
  const off = bindWorldEvents(bus, ui);
  bus.emit('world.entered', { level: 3, world: 'Coral Coast', difficulty: 'easy' });
  bus.emit('hud.updated', { level: 3, bossHealth: 50 });
  bus.emit('level.completionScreen', { kind: 'boss-victory', level: 3, bossId: 'coral-warden', playerName: 'Mako' });
  bus.emit('level.completionScreen', { kind: 'victory', level: 2, playerName: 'Mako' });
  bus.emit('level.completionScreen', { kind: 'final-ending', playerName: 'Mako', convergence: true });
  bus.emit('level.completionScreen', { kind: 'bonus-victory', bonusIndex: 2, bossId: 'x', playerName: 'Mako' });
  bus.emit('level.completionScreen', { kind: 'unknown-kind' });
  bus.emit('recovery.required', {});
  assert.deepEqual(calls.map(call => call[0]), ['showGameplay', 'updateHUD', 'updateHUD', 'showBossVictory', 'showVictory', 'showFinalEnding', 'showBonusVictory', 'showRecoveryScreen']);
  assert.deepEqual(calls.find(call => call[0] === 'showFinalEnding')[1], { playerName: 'Mako', convergence: true });
  off();
  bus.emit('recovery.required', {});
  assert.equal(calls.length, 8, 'no screens after unbinding');
});

test('binding without a UI is a harmless no-op', () => {
  const bus = new EventBus();
  assert.doesNotThrow(() => bindWorldEvents(bus, null)());
  assert.doesNotThrow(() => bus.emit('recovery.required', {}));
});

test('the headless simulation runs without any UI object', () => {
  const game = createGameRuntime({ audioEnabled: false });
  try {
    assert.equal(game.ui, null);
    assert.equal(Object.hasOwn(game.world, 'ui'), false, 'the world holds no UI reference');
    game.startLevel(1);
    for (let i = 0; i < 3; i++) { game.player.setInvulnerable(0); game.events.emit('player.damaged', { amount: 1, source: 'test' }); }
    assert.equal(game.state.gameplay.paused, true, 'recovery still pauses without a UI to show');
  } finally { game.dispose(); }
});

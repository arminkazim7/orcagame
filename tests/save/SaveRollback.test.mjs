import test from 'node:test';
import assert from 'node:assert/strict';
import { SaveManager } from '../../src/save/SaveManager.js';

const makePlayer = () => ({
  x: 10, y: 20, vx: 0, vy: 0, grounded: false, facing: -1, animationState: 'idle',
  characterType: 'orca', animation: { characterType: 'orca' }
});

test('a save that fails while being applied rolls the player back, including facing', () => {
  const player = makePlayer();
  let calls = 0;
  const manager = new SaveManager({
    player, profile: { name: 'Nori', colour: '#168AAD', badges: [] },
    // First call (applying the save) fails; the second call is the rollback and must succeed.
    setGameplayState: () => { if (calls++ === 0) throw new Error('boom'); }
  });
  const save = manager.createSave();
  assert.equal(save.gameplayState.player.facing, 'left');

  player.x = 500; player.facing = 1;                  // state just before the load attempt
  const result = manager.applySave(save);

  assert.equal(result.applied, false);
  assert.equal(player.x, 500, 'rollback restores the pre-load position');
  assert.equal(player.facing, 1, 'rollback restores the pre-load facing as a number');
});

test('loading a save converts facing back to -1 / 1', () => {
  const player = makePlayer();
  const manager = new SaveManager({ player, profile: { name: 'Nori', colour: '#168AAD', badges: [] } });
  const save = manager.createSave();
  save.gameplayState.player.facing = 'right';
  player.facing = -1;
  assert.equal(manager.applySave(save).applied, true);
  assert.equal(player.facing, 1);
});

test('a save with an invalid facing is rejected', () => {
  const manager = new SaveManager({ player: makePlayer(), profile: { name: 'Nori', colour: '#168AAD', badges: [] } });
  const save = manager.createSave();
  save.gameplayState.player.facing = 'up';
  assert.equal(manager.validateSave(save).valid, false);
});

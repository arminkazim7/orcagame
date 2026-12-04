import test from 'node:test';
import assert from 'node:assert/strict';
import { createGameRuntime } from '../../src/main.js';
import { GAME_CONFIG } from '../../src/game-config.js';
import { solvePuzzles } from '../helpers.js';

test('composition root creates one shared event bus and 21-level progression', () => {
  const game = createGameRuntime({ audioEnabled: false });
  assert.equal(game.config.progression.totalLevels, 21);
  assert.equal(game.progression.totalLevels, 21);
  assert.equal(game.player.events, game.events);
  assert.equal(game.state.player.lives, 3);
  game.dispose();
});

test('player protection consumption synchronizes the progression-owned power-up slot', () => {
  const game = createGameRuntime({ audioEnabled: false });
  game.powerUps.collectPowerUp('golden-krill');
  game.player.takeDamage();
  assert.equal(game.powerUps.protectionHits, 0, 'the shield is spent in both places');
  assert.equal(game.powerUps.getActivePowerUp().id, 'golden-krill', 'the size tier survives the hit');
  assert.equal(game.player.sizeScale, 1.8);
  game.dispose();
});

test('save round trip restores score, player profile, and active power-up', async () => {
  const game = createGameRuntime({ audioEnabled: false });
  game.player.customize({ name: 'Bluefin', color: 'teal' });
  game.score.addScore(500);
  game.powerUps.collectPowerUp('sea-berry');
  const save = game.saves.createSave();
  game.player.customize({ name: 'Changed', color: 'rose' });
  game.score.addScore(250);
  const result = await game.saves.loadSave(JSON.stringify(save));
  assert.equal(result.loaded, true);
  assert.equal(game.player.name, 'Bluefin');
  assert.equal(game.player.color, 'teal');
  assert.equal(game.score.getScore(), 500);
  assert.equal(game.powerUps.getActivePowerUp().id, 'sea-berry');
  game.dispose();
});

test('canonical configuration contains seven worlds with three levels each and seven bosses', () => {
  assert.equal(GAME_CONFIG.worlds.length, 7);
  assert.deepEqual(GAME_CONFIG.worlds.map(w => w.levels.length), [3,3,3,3,3,3,3]);
  assert.equal(GAME_CONFIG.worlds.flatMap(w => w.levels).length, 21);
  assert.equal(GAME_CONFIG.bosses.length, 7);
});

test('runtime selects gameplay music first and then the matching boss track', () => {
  const game = createGameRuntime();
  try {
    game.progression.unlockAllLevels();
    game.startLevel(1);
    assert.equal(game.audio.currentTrack, 'gameplay');
    game.startLevel(3);
    solvePuzzles(game);
    assert.equal(game.audio.currentTrack, 'gameplay', 'boss theme waits for the arena');
    game.player.x = game.world.level.boss.arena.x;
    game.world.update(1 / 60, game.state, game.events, game.input);
    assert.equal(game.audio.currentTrack, 'boss-1');
  } finally { game.dispose(); }
});

test('world event listeners are removed when the runtime is disposed', () => {
  const game = createGameRuntime({ audioEnabled: false });
  assert.equal(game.events.listenerCount('player.damaged'), 1);
  game.dispose();
  assert.equal(game.events.listenerCount('player.damaged'), 0);
});

test('composition root owns UI lifecycle when uiRoot is provided', () => {
  const listeners = new Map();
  const root = { innerHTML: '', replaceChildren(){ this.innerHTML=''; }, querySelector(){ return null; },
    addEventListener(name, handler){ listeners.set(name,handler); }, removeEventListener(name){ listeners.delete(name); } };
  const game = createGameRuntime({ uiRoot: root, audioEnabled: false });
  assert.ok(game.ui, 'runtime exposes its UI manager');
  assert.ok(root.innerHTML.includes('Orca Adventure'), 'runtime mounts main menu');
  assert.ok(listeners.has('click') && listeners.has('pointerdown'), 'UI listeners are registered');
  game.dispose();
  assert.equal(listeners.size, 0, 'dispose removes UI listeners');
});

test('gameplay keyboard controls remain active when a UI button keeps focus', () => {
  const listeners = new Map();
  const previousWindow = globalThis.window;
  globalThis.window = { addEventListener:(name,handler)=>listeners.set(name,handler), removeEventListener:name=>listeners.delete(name) };
  const root = { innerHTML:'', replaceChildren(){this.innerHTML='';}, querySelector(){return null;}, addEventListener(){}, removeEventListener(){}, insertAdjacentHTML(_p,html){this.innerHTML+=html;} };
  const game = createGameRuntime({ uiRoot:root, audioEnabled:false });
  try {
    game.progression.unlockAllLevels();
    game.startLevel(1);
    const focusedButton = { closest:()=>null };
    listeners.get('keydown')({ code:'ArrowRight', target:focusedButton, preventDefault(){} });
    assert.equal(game.input.isDown('right'),true);
    listeners.get('keyup')({ code:'ArrowRight', target:focusedButton });
    listeners.get('keydown')({ code:'KeyX', target:focusedButton, preventDefault(){} });
    assert.equal(game.input.isDown('shoot'),true);
    listeners.get('keyup')({ code:'KeyX', target:focusedButton });
    assert.equal(game.input.isDown('shoot'),false);
  } finally {
    game.dispose();
    if(previousWindow===undefined) delete globalThis.window; else globalThis.window=previousWindow;
  }
});

test('losing all lives shows the recovery screen, and resuming respawns a playable orca', () => {
  const root = { innerHTML:'', replaceChildren(){this.innerHTML='';}, querySelector(){return null;}, addEventListener(){}, removeEventListener(){}, insertAdjacentHTML(_p,html){this.innerHTML+=html;} };
  const game = createGameRuntime({ uiRoot:root, audioEnabled:false });
  try {
    game.startLevel(1);
    for (let i = 0; i < 3; i++) { game.player.setInvulnerable(0); game.events.emit('player.damaged', { amount: 1, source: 'test' }); }
    assert.equal(game.state.gameplay.paused, true, 'game pauses while the recovery screen is open');
    assert.equal(game.ui.screen, 'back-to-the-current', 'recovery screen is shown (ui must be resolved after construction)');
    assert.equal(game.lives.getLives(), 3, 'lives are restored');
    assert.equal(game.player.grounded, true, 'orca is placed on the start floor');
    game.state.gameplay.paused = false;
    const x0 = game.player.x;
    game.input.setControl('right', true);
    for (let i = 0; i < 90; i++) game.world.update(1 / 60, game.state, game.events, game.input);
    assert.ok(game.player.x > x0 + 20, 'player can move after recovery');
  } finally { game.dispose(); }
});

test('dispose removes every document and window listener the runtime added', async () => {
  const { getEventListeners } = await import('node:events');
  const previous = { document: globalThis.document, window: globalThis.window };
  const doc = Object.assign(new EventTarget(), { hidden: false });
  const win = new EventTarget();
  globalThis.document = doc; globalThis.window = win;
  try {
    const counts = () => ['keydown', 'keyup', 'visibilitychange'].map(name => getEventListeners(doc, name).length)
      .concat(['blur', 'keydown', 'keyup'].map(name => getEventListeners(win, name).length));
    const before = counts();
    const game = createGameRuntime({ audioEnabled: false });
    assert.notDeepEqual(counts(), before, 'runtime registers listeners');
    game.dispose();
    assert.deepEqual(counts(), before, 'dispose leaves no listeners behind (a dead runtime must not keep handling keys)');
  } finally {
    for (const [key, value] of Object.entries(previous)) { if (value === undefined) delete globalThis[key]; else globalThis[key] = value; }
  }
});

test('the simulation is frame-rate independent: 30, 60 and 144 fps play out the same', () => {
  const previous = { raf: globalThis.requestAnimationFrame, caf: globalThis.cancelAnimationFrame };
  const run = fps => {
    let callback = null;
    globalThis.requestAnimationFrame = fn => { callback = fn; return 1; };
    globalThis.cancelAnimationFrame = () => {};
    const game = createGameRuntime({ audioEnabled: false });
    try {
      game.startLevel(1);
      game.world.encounters.clearEnemies(); // keep the comparison free of enemy interactions
      game.start();
      let now = 1000;
      callback(now); // first frame only establishes the time base
      game.input.setControl('right', true);
      const frames = fps * 2; // two seconds of real time
      let apexY = Infinity;
      for (let i = 0; i < frames; i++) {
        now += 1000 / fps;
        const t = (i + 1) / fps; // seconds of real time; hold jump for a realistic 120 ms tap
        if (t >= 1 && t < 1.12) game.input.setControl('jump', true); else game.input.setControl('jump', false);
        callback(now);
        apexY = Math.min(apexY, game.player.y);
      }
      return { x: game.player.x, apexY, elapsed: game.state.gameplay.elapsedSeconds };
    } finally { game.dispose(); }
  };
  try {
    const a = run(30), b = run(60), c = run(144);
    for (const other of [a, c]) {
      assert.ok(Math.abs(other.x - b.x) < 6, `distance travelled matches 60 fps (${other.x.toFixed(1)} vs ${b.x.toFixed(1)})`);
      assert.ok(Math.abs(other.apexY - b.apexY) < 0.5, `jump height matches 60 fps (${other.apexY.toFixed(1)} vs ${b.apexY.toFixed(1)})`);
      assert.ok(Math.abs(other.elapsed - b.elapsed) < 0.05, 'simulated time matches real time');
    }
  } finally {
    globalThis.requestAnimationFrame = previous.raf; globalThis.cancelAnimationFrame = previous.caf;
    if (previous.raf === undefined) delete globalThis.requestAnimationFrame;
    if (previous.caf === undefined) delete globalThis.cancelAnimationFrame;
  }
});

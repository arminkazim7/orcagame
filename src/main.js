import { GAME_CONFIG, BOSS_UNLOCKS } from './game-config.js';
import { createGameState } from './game-state.js';
import { EventBus } from './event-bus.js';
import { Orca } from './player/index.js';
import { PowerUpManager, LifeManager, ScoreManager, CheckpointManager, ProgressionManager } from './progression/index.js';
import { SaveManager } from './save/index.js';
import { AudioManager } from './audio/index.js';
import { createUIManager } from './ui/index.js';
import { WorldSystem } from './worlds/WorldSystem.js';
import { bindWorldEvents } from './ui/bindWorldEvents.js';
import { FixedStepper } from './engine/FixedStepper.js';

const { totalLevels: TOTAL_LEVELS, bonusStages: BONUS_STAGES } = GAME_CONFIG.progression;
const FIXED_STEP = GAME_CONFIG.physics.maxStep;
const MAX_FRAME_TIME = 1 / 15; // slower than 15 fps runs in slow motion instead of jumping
const PALETTE_HEX = { classic: '#101820', midnight: '#142d50', teal: '#075b62', rose: '#553448', gold: '#56451b' };
const CONTROL_NAMES = ['left', 'right', 'jump', 'down', 'shoot', 'dropThrough'];
const CONTROL_ALIASES = { ArrowLeft: 'left', KeyA: 'left', a: 'left', A: 'left', ArrowRight: 'right', KeyD: 'right', d: 'right', D: 'right', Space: 'jump', ArrowUp: 'jump', KeyW: 'jump', w: 'jump', W: 'jump', ArrowDown: 'down', KeyS: 'down', s: 'down', S: 'down', KeyX: 'shoot', KeyF: 'shoot', x: 'shoot', X: 'shoot', f: 'shoot', F: 'shoot' };
const KEY_ACTIONS = { ArrowLeft: 'left', KeyA: 'left', ArrowRight: 'right', KeyD: 'right', Space: 'jump', ArrowUp: 'jump', KeyW: 'jump', ArrowDown: 'down', KeyS: 'down', KeyX: 'shoot', KeyF: 'shoot' };
const KEY_FALLBACK = { ArrowLeft: 'ArrowLeft', ArrowRight: 'ArrowRight', ArrowUp: 'ArrowUp', ArrowDown: 'ArrowDown', ' ': 'Space', a: 'KeyA', A: 'KeyA', d: 'KeyD', D: 'KeyD', w: 'KeyW', W: 'KeyW', s: 'KeyS', S: 'KeyS', x: 'KeyX', X: 'KeyX', f: 'KeyF', F: 'KeyF' };
const PREVENT_DEFAULT_CODES = new Set(['Space', 'ArrowLeft', 'ArrowRight', 'ArrowUp', 'ArrowDown']);
const sanitizeBadges = list => [...new Set((list ?? []).filter(n => Number.isInteger(n) && n >= 1 && n <= TOTAL_LEVELS))];
function createInputController() {
  const controls = Object.fromEntries(CONTROL_NAMES.map(name => [name, false]));
  const input = {
    isDown(action) { const key = CONTROL_ALIASES[action] ?? action; return Boolean(controls[key]); },
    setControl(action, pressed) { if (!Object.hasOwn(controls, action)) return false; controls[action] = Boolean(pressed); if (action === 'dropThrough') { controls.down = Boolean(pressed); controls.jump = Boolean(pressed); } return true; },
    releaseAll() { for (const action of Object.keys(controls)) controls[action] = false; }
  };
  for (const name of CONTROL_NAMES) Object.defineProperty(input, name, { enumerable: true, get: () => controls[name], set: value => { controls[name] = Boolean(value); } });
  return input;
}

/** Compose specialist systems around one state/event bus and one animation loop. */
export function createGameRuntime({ canvas = null, uiRoot = null, profile = {}, audioEnabled = true, onStartLevel = null, onStartBonusLevel = null, onMainMenu = null, onInput = null } = {}) {
  const state = createGameState();
  const input = createInputController();
  let world = null;
  let ui = null;
  const gameplayInfo = () => ({ level: world.levelLabel, world: world.level.world.name });
  const bus = new EventBus();
  const player = new Orca({ x: state.player.x, y: state.player.y, name: profile.name ?? state.player.name, color: profile.color ?? state.player.color, characterType: profile.characterType ?? state.player.characterType ?? 'orca', events: bus });
  const checkpoints = new CheckpointManager({ events: bus });
  const powerUps = new PowerUpManager({ player, events: bus });
  const lives = new LifeManager({ player, powerUps, checkpoints, events: bus, levelStart: { ...GAME_CONFIG.gameplay.levelStart } });
  const score = new ScoreManager({ lives, events: bus });
  const progression = new ProgressionManager({ events: bus, totalLevels: TOTAL_LEVELS, bonusStages: BONUS_STAGES, bossUnlocks: BOSS_UNLOCKS, orcalordRequiresAllHard: GAME_CONFIG.progression.orcalordRequiresAllHard });
  const badgeCollection = sanitizeBadges(profile.badges);
  const playerProfile = Object.defineProperties({}, {
    name: { enumerable: true, get: () => player.name, set: value => player.customize({ name: value }) },
    colour: { enumerable: true, get: () => PALETTE_HEX[player.color] ?? PALETTE_HEX.classic, set: value => { const match = Object.entries(PALETTE_HEX).find(([, hex]) => hex.toLowerCase() === String(value).toLowerCase()); player.customize({ color: match?.[0] ?? 'classic' }); } },
    characterType: { enumerable: true, get: () => player.characterType, set: value => player.customize({ characterType: value }) },
    cheatUnlocked: { enumerable: true, get: () => Boolean(state.progression.cheatUnlocked), set: value => { state.progression.cheatUnlocked = Boolean(value); } },
    badges: { enumerable: true, get: () => badgeCollection, set: value => { badgeCollection.splice(0, badgeCollection.length, ...new Set((value ?? []).filter(n => Number.isInteger(n) && n >= 1 && n <= TOTAL_LEVELS))); } }
  });
  const audio = audioEnabled ? new AudioManager({ musicEnabled: state.settings.musicEnabled, soundEnabled: state.settings.soundEnabled }) : null;
  if (audio) {
    bus.on('player.jump', () => audio.playSound('jump'));
    bus.on('player.shoot', () => audio.playSound('shoot'));
    bus.on('enemy.defeated', () => audio.playSound('enemyDefeat'));
    bus.on('powerup.collected', () => audio.playSound('powerUp'));
    bus.on('bonusLife.collected', () => audio.playSound('bonusLife'));
    bus.on('player.damaged', () => audio.playSound('playerDamage'));
    bus.on('checkpoint.activated', () => audio.playSound('checkpoint'));
    bus.on('level.started', ({bonus,bonusIndex,finalStage}) => {
      audio.resumeAudio?.()?.catch?.(() => {});
      return finalStage ? audio.playConvergenceMusic() : bonus ? audio.playBonusMusic(bonusIndex) : audio.playMusic();
    });
    bus.on('boss.started', ({ bossId }) => audio.playBossMusic(bossId));
    bus.on('boss.damaged', () => audio.playSound('bossDamage'));
    bus.on('boss.defeated', () => { audio.playSound('bossDefeat'); });
    bus.on('level.completed', () => { audio.playMusic(); audio.playSound('levelComplete'); audio.playVictoryFanfare(); });
  }
  const saves = new SaveManager({ player, progression, lives, score, powerUps, checkpoints, profile: playerProfile,
    totalLevels: TOTAL_LEVELS, bonusStages: BONUS_STAGES, characterTypes: GAME_CONFIG.playableCharacters.map(c => c.id),
    getGameplayState: () => ({ elapsedSeconds: state.gameplay.elapsedSeconds, cameraX: state.gameplay.cameraX, paused: state.gameplay.paused, player: { x: player.x, y: player.y, vx: player.vx, vy: player.vy, grounded: player.grounded, facing: player.facing < 0 ? 'left' : 'right', animationState: player.animationState, characterType: player.characterType }, world: world?.serializeState?.() ?? null }),
    validateGameplayState: snapshot => world?.validateSnapshot?.(snapshot),
    setGameplayState: snapshot => {
      input.releaseAll();
      world.restore(snapshot.world ?? null);
      state.gameplay.elapsedSeconds = snapshot.elapsedSeconds ?? 0;
      state.gameplay.cameraX = snapshot.cameraX ?? 0;
      state.gameplay.paused = snapshot.paused ?? false;
      if (snapshot.player) {
        for (const key of ['x','y','vx','vy','grounded','animationState','characterType']) if (snapshot.player[key] !== undefined) player[key] = snapshot.player[key];
        if (snapshot.player.facing) player.facing = snapshot.player.facing === 'left' ? -1 : 1;
        if (snapshot.player.characterType && player.animation) player.animation.characterType = snapshot.player.characterType;
      }
      if (world.level) {
        player.x = Math.max(0, Math.min(world.level.width - player.width, player.x));
        player.y = Math.min(player.y, GAME_CONFIG.physics.groundY - player.height);
        player.physics.resetTransientState?.();
        player.shootWasDown = false;
        ui?.showGameplay?.(gameplayInfo());
        ui?.updateHUD?.({ ...gameplayInfo(), difficulty: progression.difficulty });
      } else {
        ui?.showMainMenu?.();
      }
    }
  });
  bus.on('score.changed', ({ score: value }) => { state.player.score = value; });
  bus.on('life.gained', ({ lives: value }) => { state.player.lives = value; });
  bus.on('life.lost', ({ lives: value }) => { state.player.lives = value; });
  bus.on('player.recovered', ({ lives: value, deathCount } = {}) => { if (typeof value !== 'number') return; state.player.lives = value; state.player.deathCount = deathCount; });
  bus.on('checkpoint.activated', checkpoint => { state.checkpoint = checkpoint; });
  bus.on('difficulty.changed', ({ difficulty }) => { state.progression.difficulty = difficulty; });
  bus.on('level.completed', result => { state.progression.currentLevel = Math.min(GAME_CONFIG.progression.totalLevels, result.level + 1); });
  let raf = null, previous = null, running = false;
  // One fixed-step simulation clock: identical physics at 30, 60 or 144 fps.
  const stepper = new FixedStepper({ step: FIXED_STEP, maxFrameTime: MAX_FRAME_TIME, maxSubSteps: 5 });
  const systems = [];
  const handleUIInput = action => {
    if (action?.type === 'control') input.setControl(action.control, action.pressed);
    if (action?.type === 'resume' || action?.type === 'recover') {
      state.gameplay.paused = false;
      if (world.level) ui?.showGameplay?.(gameplayInfo());
    }
    onInput?.(action);
  };
  const runtime = { get profile() { return playerProfile; }, get player() { return player; }, get state() { return state; }, get progression() { return progression; }, get score() { return score; }, get lives() { return lives; }, get powerUps() { return powerUps; }, get saves() { return saves; }, get audio() { return audio; }, get world() { return world; } };
  world = new WorldSystem({ canvas, player, state, events: bus, progression, score, lives, powerUps, checkpoints, profile: playerProfile });
  const startLevel = level => { input.releaseAll(); const result = world.startLevel(level); onStartLevel?.(level); return result; };
  const startBonusLevel=index=>{input.releaseAll();const result=world.startBonusLevel(index);onStartBonusLevel?.(index);return result;};
  const startFinalLevel=()=>{input.releaseAll();return world.startFinalLevel();};
  const returnToMenu = () => { world.stop(); onMainMenu?.(); };
  ui = uiRoot ? createUIManager({ root: uiRoot, runtime, onStartLevel: startLevel, onStartBonusLevel:startBonusLevel, onStartFinalLevel:startFinalLevel, onMainMenu: returnToMenu, onInput: handleUIInput }) : null;
  const unbindUi = bindWorldEvents(bus, ui);
  ui?.showMainMenu();
    const keyTarget = typeof document !== 'undefined' ? document : (typeof window !== 'undefined' ? window : null);
  const blurTarget = typeof window !== 'undefined' ? window : keyTarget;
  const isInteractiveTarget = target => Boolean(target?.closest?.('input,textarea,select,[contenteditable="true"]'));
  const codeFor = event => event.code || (KEY_FALLBACK[event.key] ?? '');
  const onKeyDown = event => {
    if (event.code === 'Escape' && ui && world.level) {
      event.preventDefault();
      if (state.gameplay.paused) {
        state.gameplay.paused = false;
        audio?.resumeAudio?.();
        ui.showGameplay(gameplayInfo());
      } else ui.showPauseMenu();
      return;
    }
    if (!world.level || world.completed || state.gameplay.paused) return;
    if (isInteractiveTarget(event.target)) return;
    const code = codeFor(event);
    const action = KEY_ACTIONS[code];
    if (!action) return;
    input.setControl(action, true);
    if (PREVENT_DEFAULT_CODES.has(code)) event.preventDefault();
  };
  const onKeyUp = event => { const action = KEY_ACTIONS[codeFor(event)]; if (action) input.setControl(action, false); };
  const onBlur = () => input.releaseAll();
  const onVisibilityChange = () => {
    if (typeof document !== 'undefined' && document.hidden) {
      input.releaseAll();
      if (world.level && !state.gameplay.paused) ui?.showPauseMenu?.();
      audio?.pauseAudio?.();
    } else if (!world.level) {
      audio?.resumeAudio?.()?.catch?.(() => {});
    }
  };
  keyTarget?.addEventListener('keydown', onKeyDown, { capture: true });
  keyTarget?.addEventListener('keyup', onKeyUp, { capture: true });
  blurTarget?.addEventListener('blur', onBlur);
  if (typeof document !== 'undefined') document.addEventListener('visibilitychange', onVisibilityChange);
  systems.push(world);
  function frame(timestamp) {
    if (!running) return;
    // Schedule first so a throwing system cannot silently kill the loop (and freeze all input).
    raf = requestAnimationFrame(frame);
    const frameDt = previous === null ? 0 : (timestamp - previous) / 1000; previous = timestamp;
    if (!state.gameplay.paused) {
      stepper.advance(frameDt, stepDt => {
        state.gameplay.elapsedSeconds += stepDt;
        for (const system of systems) system.update?.(stepDt, state, bus, input);
      }, () => !state.gameplay.paused);
    } else stepper.reset();
    if (canvas) {
      const ctx = canvas.getContext('2d');
      ctx.clearRect(0, 0, canvas.width, canvas.height);
      for (const system of systems) system.render?.(ctx, state, bus, input);
      if (!systems.some(s => s.render)) player.render(ctx, state.gameplay.cameraX);
    }
  }
  return {
    config: GAME_CONFIG, state, events: bus, player, profile: playerProfile, checkpoints, powerUps, lives, score, progression, saves, audio, ui, input, world,
    startLevel,
    startBonusLevel, startFinalLevel,
    registerSystem(system) { if (!system || typeof system !== 'object') throw new TypeError('System must be an object'); systems.push(system); return () => { const i = systems.indexOf(system); if (i >= 0) systems.splice(i,1); }; },
    start() { if (running || typeof requestAnimationFrame !== 'function') return false; running = true; previous = null; stepper.reset(); raf = requestAnimationFrame(frame); return true; },
    stop() { running = false; if (raf !== null && typeof cancelAnimationFrame === 'function') cancelAnimationFrame(raf); raf = null; previous = null; input.releaseAll(); },
    async unlockAudio() { return audio?.unlockAudio(); },
    dispose() { this.stop(); keyTarget?.removeEventListener('keydown', onKeyDown, { capture: true }); keyTarget?.removeEventListener('keyup', onKeyUp, { capture: true }); blurTarget?.removeEventListener('blur', onBlur); if (typeof document !== 'undefined') document.removeEventListener('visibilitychange', onVisibilityChange); unbindUi(); world.dispose(); ui?.dispose?.(); audio?.dispose?.(); bus.clear(); }
  };
}

import { GAME_CONFIG } from './game-config.js';
/** One authoritative mutable runtime state. Managers own their domain slices; this is the shared app snapshot. */
export function createGameState(overrides = {}) {
  const { levelStart } = GAME_CONFIG.gameplay;
  return {
    version: GAME_CONFIG.stateVersion, status: 'menu',
    player: { name: 'Orca', color: 'classic', characterType: 'orca', x: levelStart.x, y: levelStart.y, width: 66, height: 43, vx: 0, vy: 0, lives: 3, score: 0, deathCount: 0, activePowerUp: null },
    // Mirror of ProgressionManager; main.js keeps this UI-facing snapshot synchronized.
    progression: { currentLevel: 1, difficulty: 'easy', unlockedLevels: [1], completedLevels: {}, records: { easy: {}, hard: {} }, goldLevels: [], unlockedBosses: [], defeatedBosses: [], orcalordUnlocked: false, cheatUnlocked: false },
    checkpoint: null, bonusLife: { nextThreshold: 10000, awardedThresholds: [] },
    settings: { musicEnabled: true, soundEnabled: true, showLevelIntroductions: true, soundRadarEnabled: true, sonarCaptionsEnabled: true },
    gameplay: { elapsedSeconds: 0, cameraX: 0, paused: false },
    ...overrides
  };
}

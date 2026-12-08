import { createLevel, createBonusLevel, createFinalLevel } from './levels.js';
import { GAME_CONFIG } from '../game-config.js';
import { LevelRenderer } from './LevelRenderer.js';
import { CombatResolver } from './CombatResolver.js';
import { EncounterSystem } from '../enemies/index.js';
import { PuzzleSystem } from './PuzzleSystem.js';
import { LightBeamSystem } from './LightBeamSystem.js';
import { BioluminescenceSystem } from './BioluminescenceSystem.js';
import { BreathSystem } from './BreathSystem.js';
import { PressureDomeSystem } from './PressureDomeSystem.js';
import { NornsShadeSystem } from './NornsShadeSystem.js';
import { resolveSpeciesScan } from '../progression/species.js';
import { validateTideTrialLayout } from './TideTrials.js';
import { WORLD_THEMES } from './level-data.js';

const { gameplay: TUNING, physics: PHYSICS, progression: CAMPAIGN } = GAME_CONFIG;
const overlaps = (a, x, y, w, h) => a.x < x + w && a.x + a.w > x && a.y < y + h && a.y + a.h > y;
const intersects = (a, b) => overlaps(a, b.x, b.y, b.w, b.h);
const allBadgeIds = () => Array.from({ length: CAMPAIGN.totalLevels }, (_, i) => i + 1);
const COOP_SPAWN_SPACING = 72; // px between the two players at a level start or checkpoint

/** Owns the active level lifecycle and composes player, enemies, bosses and progression. */
export class WorldSystem {
  #playerRect = { x: 0, y: 0, w: 0, h: 0 };

  constructor({ canvas, player, state, events, progression, score, lives, powerUps, checkpoints, profile = null }) {
    this.canvas = canvas;
    this.player = player;
    this.state = state;
    this.events = events;
    this.progression = progression;
    this.score = score;
    this.lives = lives;
    this.powerUps = powerUps;
    this.checkpoints = checkpoints;
    this.profile = profile;
    this.level = null;
    this.collectibleState = new Set();
    this.cameraX = 0;
    this.cameraY = 0;
    this.completed = false;
    this.bossEncounterStarted = false;
    this.elapsed = 0;
    this.hudElapsed = 0;
    this.fallRecoveryMs = 0;
    this.encounters = new EncounterSystem(events);
    this.renderer = new LevelRenderer();
    this.puzzles = new PuzzleSystem(events);
    this.lightBeams = new LightBeamSystem();
    this.bioluminescence = new BioluminescenceSystem();
    this.breath = new BreathSystem();
    this.pressureDepth = new PressureDomeSystem();
    this.shades = [new NornsShadeSystem(), new NornsShadeSystem()];
    this.pendingShadeInteractions = [null, null];
    this.shadesEnabled = false;
    this.combat = new CombatResolver({ events, lives, state, player, getLevel: () => this.level });
    // Slot 0 is the main player; slot 1 exists only in local co-op (see setCoop).
    this.slots = [this.#createSlot(player, null, powerUps, 0)];
    this.playerCombatant = this.slots[0].combatant;
    // Reuse frame data structures to avoid per-frame array/object churn.
    this.puzzleActors = [];
    this.combatPlayers = [];
    this.projectileBuffer = [];
    this.encounterWorld = {
      player: this.playerCombatant, players: this.combatPlayers,
      platforms: [], playerProjectiles: this.projectileBuffer,
      gravity: PHYSICS.gravity, bounds: { w: 0, h: 0 }, bossVulnerable: false
    };
    this.puzzleGateLevel = null;
    this.puzzleGateStates = new Map();
    this.puzzleGatePlatforms = new Map();
    this.puzzleGrowthStates = new Map();
    this.puzzleGrowthPlatforms = new Map();
    this.lightMirrorStates = null;
    this.lightBlockerSignature = null;
    this.#refreshSlotCaches();
    this.unsubscribers = [
      events.on('enemy.defeated', () => this.score.addScore(TUNING.enemyDefeatScore)),
      events.on('player.sonarPulse', event => this.#scanSpecies(event)),
      events.on('puzzle.pressureBurst', event => this.encounters.applyPressureBurst(event)),
      events.on('puzzle.deviceInteracted', event => {
        const index = event?.playerIndex ?? 0;
        if (this.shadesEnabled && this.shades[index]?.isRecording &&
            this.shades[index].allowedDeviceIds.has(event?.deviceId)) {
          this.pendingShadeInteractions[index] = event.deviceId;
        }
      }),
      events.on('enemy.stomped', event => {
        const stomper = (this.slots[event?.playerIndex ?? 0] ?? this.slots[0]).player;
        stomper.vy = -300; stomper.grounded = false;
      }),
      // Progression can emit boss.defeated independently; only the active level's boss completes it.
      events.on('boss.defeated', event => { if (this.level?.boss && this.puzzles.isComplete() && (!event?.bossId || event.bossId === this.level.boss.id)) this.#completeLevel(this.level.boss.id); }),
      events.on('player.recovered', () => {
        // All lives are shared, so recovery puts every player back at the checkpoint together.
        for (const slot of this.slots) {
          if (slot.index > 0) { slot.player.recover?.(); slot.powerUps?.clearPowerUp?.('all-lives-lost'); }
          this.#respawnAtStart(TUNING.respawn, { useCheckpoint: true }, slot);
        }
      })
    ];
  }

  #scanSpecies({ originX, originY, range = 680, playerIndex = 0 } = {}) {
    if (!this.level || this.level.bonusIndex || this.level.finalStage) return false;
    const activeBoss = this.level.boss && this.bossEncounterStarted ? this.encounters.getBoss(this.level.boss.id) : null;
    const result = resolveSpeciesScan(
      this.encounters.getEnemiesForCollision(),
      { x: originX, y: originY },
      range,
      this.profile?.journalSpecies ?? [],
      activeBoss ? [activeBoss] : []
    );
    if (!result) return false;
    if (this.profile) this.profile.journalSpecies = [...(this.profile.journalSpecies ?? []), result.species.id];
    this.events.emit('journal.speciesLogged', { id: result.species.id, species: result.species, x: result.x, y: result.y, distance: result.distance, playerIndex, level: this.level.number });
    return true;
  }

  #createSlot(player, input, powerUps, index) {
    const slot = { index, player, input, powerUps, combatant: null, shadeRecordHeld: false, shadePlayHeld: false };
    // Player 1's freeze timer stays on the world (existing API); others keep their own.
    if (index === 0) Object.defineProperty(slot, 'fall', { get: () => this.fallRecoveryMs, set: value => { this.fallRecoveryMs = value; } });
    else slot.fall = 0;
    slot.combatant = {
      index,
      getBounds: () => ({ x: player.x, y: player.y, w: player.width, h: player.height }),
      get x() { return player.x; },
      get y() { return player.y; },
      get vx() { return player.vx; },
      get vy() { return player.vy; },
      // Only timed grace blocks hits; a shield must reach takeDamage() to absorb one.
      isInvulnerable: () => player.invulnerabilityMs > 0,
      onDamaged: (amount, source) => player.takeDamage({ emitEvent: false, source })
    };
    return slot;
  }

  #refreshSlotCaches() {
    this.puzzleActors.length = 0;
    this.combatPlayers.length = 0;
    for (const slot of this.slots) {
      this.puzzleActors.push({ index: slot.index, player: slot.player, input: slot.input, get fall() { return slot.fall; } });
      this.combatPlayers.push(slot.combatant);
    }
  }

  #configureShades(config) {
    this.shadesEnabled = Boolean(config);
    const allowed = config?.deviceIds ?? [];
    for (let index = 0; index < this.shades.length; index += 1) {
      this.shades[index].configure(allowed);
      this.pendingShadeInteractions[index] = null;
      if (this.slots[index]) {
        this.slots[index].shadeRecordHeld = false;
        this.slots[index].shadePlayHeld = false;
      }
    }
  }

  /** Every active player, in slot order (one in single player, two in co-op). */
  get players() { return this.slots.map(slot => slot.player); }
  get coopActive() { return this.slots.length > 1; }

  /** Add (or remove, with null) the second player: { player, input, powerUps }. */
  setCoop(coop) {
    this.slots.length = 1;
    this.breath.reset(1);
    this.pressureDepth.reset(1);
    if (!coop) { this.shades[1].clear(); this.pendingShadeInteractions[1] = null; }
    if (coop) this.slots.push(this.#createSlot(coop.player, coop.input, coop.powerUps ?? null, 1));
    this.#refreshSlotCaches();
    if (this.level) this.alignCoop();
  }

  /** Stand the extra players next to the main player (after loading a save or switching mode). */
  alignCoop() {
    const lead = this.slots[0].player;
    for (const slot of this.slots.slice(1)) {
      const { player } = slot;
      player.x = Math.max(0, Math.min((this.level?.width ?? Infinity) - player.width, lead.x + slot.index * COOP_SPAWN_SPACING));
      player.y = lead.y; player.vx = 0; player.vy = 0; player.grounded = lead.grounded;
      player.alive = true; player.shootWasDown = false; player.projectiles?.clear?.();
      if (this.level) player.physics.gravity = this.level.gravity;
      player.physics.resetTransientState?.(player);
      player.setInvulnerable(TUNING.levelStartInvulnerableMs);
      slot.fall = 0;
    }
  }

  get levelLabel() {
    const level = this.level;
    if (!level) return '';
    if (level.finalStage) return 'FINAL';
    if (level.tideTrial) return 'TIDE TRIAL · ' + String(level.tideTrialTier).toUpperCase();
    if (level.bonus) return `BONUS ${level.bonusIndex}/${CAMPAIGN.bonusStages}`;
    return level.number;
  }

  #playerBounds(player = this.player) {
    const rect = this.#playerRect;
    rect.x = player.x; rect.y = player.y; rect.w = player.width; rect.h = player.height;
    return rect;
  }

  /** Add/remove authored gates and grown kelp gates without trapping an overlapping player. */
  #syncPuzzleGates() {
    if (!this.level) return;
    const gates = this.level.puzzle?.gates ?? [];
    if (this.puzzleGateLevel !== this.level) {
      this.puzzleGateLevel = this.level;
      this.puzzleGateStates.clear();
      this.puzzleGatePlatforms.clear();
      this.puzzleGrowthStates.clear();
      this.puzzleGrowthPlatforms.clear();
      for (const gate of gates) {
        this.puzzleGatePlatforms.set(gate.id, {
          id: `puzzle-gate-${gate.id}`, puzzleGateId: gate.id,
          x: gate.x, y: gate.y, w: gate.w, h: gate.h, oneWay: false
        });
      }
    }

    const platforms = this.level.platforms;
    for (const gate of gates) {
      const open = Boolean(gate.when) && this.puzzles.states.get(gate.when.deviceId) === gate.when.value;
      if (this.puzzleGateStates.get(gate.id) === open) continue;
      const platform = this.puzzleGatePlatforms.get(gate.id);
      if (!platform) continue;
      const index = platforms.indexOf(platform);
      if (open && index >= 0) platforms.splice(index, 1);
      else if (!open && index < 0) platforms.push(platform);
      this.puzzleGateStates.set(gate.id, open);
    }

    for (const growth of this.puzzles.growths ?? []) {
      let platform = this.puzzleGrowthPlatforms.get(growth.id);
      if (!platform) {
        platform = {
          id: `puzzle-growth-${growth.id}`,
          puzzleGrowthId: growth.id,
          x: growth.x, y: growth.y, w: growth.w, h: growth.h,
          oneWay: growth.oneWay !== false
        };
        this.puzzleGrowthPlatforms.set(growth.id, platform);
      }
      const active = this.puzzles.states.get(growth.when.deviceId) === growth.when.value;
      if (this.puzzleGrowthStates.get(growth.id) === active) continue;
      const index = platforms.indexOf(platform);
      if (active && index < 0) platforms.push(platform);
      else if (!active && index >= 0) platforms.splice(index, 1);
      this.puzzleGrowthStates.set(growth.id, active);
    }

    for (const field of this.puzzles.kelpFields ?? []) {
      if (!field.gate) continue;
      const id = `kelp-gate-${field.id}`;
      let platform = this.puzzleGatePlatforms.get(id);
      if (!platform) {
        platform = { id, kelpGateId: field.id, x: field.gate.x, y: field.gate.y, w: field.gate.w, h: field.gate.h, oneWay: false };
        this.puzzleGatePlatforms.set(id, platform);
      }
      const occupied = this.slots.some(({ player, index }) => {
        const spawnX = this.level.start.x + index * COOP_SPAWN_SPACING;
        const spawnY = this.level.start.y - (player.height - 43);
        const overlaps = (x, y) => x < platform.x + platform.w && x + player.width > platform.x &&
          y < platform.y + platform.h && y + player.height > platform.y;
        return overlaps(player.x, player.y) || overlaps(spawnX, spawnY);
      });
      const shouldBlock = field.growth >= (field.gateThreshold ?? 0.92) && !occupied;
      const isBlocking = platforms.includes(platform);
      if (shouldBlock && !isBlocking) platforms.push(platform);
      else if (!shouldBlock && isBlocking) platforms.splice(platforms.indexOf(platform), 1);
      this.puzzleGateStates.set(id, shouldBlock);
    }
  }

  #respawnAtStart({ invulnerableMs, freezeMs }, { useCheckpoint = false } = {}, slot = this.slots[0]) {
    if (!this.level) return;
    const level = this.level, player = slot.player;
    const checkpoint = useCheckpoint ? this.checkpoints?.serialize?.() : null;
    const offset = slot.index * COOP_SPAWN_SPACING;
    let x = level.start.x + offset, floor = null;
    if (checkpoint && (checkpoint.level == null || checkpoint.level === level.number)) {
      const checkpointX = checkpoint.x + offset;
      const feet = checkpoint.y + player.height - 2;
      floor = level.platforms.filter(platform => checkpointX + player.width > platform.x && checkpointX < platform.x + platform.w && platform.y >= feet).sort((a,b)=>a.y-b.y)[0] ?? null;
      if (floor) x = checkpointX;
    }
    if (!floor) floor = level.platforms.find(platform => !platform.oneWay && x + player.width > platform.x && x < platform.x + platform.w) ?? null;
    player.x = x;
    player.y = floor ? floor.y - player.height : level.start.y;
    player.vx = 0; player.vy = 0;
    player.grounded = Boolean(floor);
    player.physics.resetTransientState?.(player);
    this.breath.reset(slot.index);
    this.pressureDepth.reset(slot.index);
    player.setInvulnerable(invulnerableMs);
    slot.fall = freezeMs;
  }

  /** After a fall in co-op, rejoin the partner if they stand on solid ground; otherwise use the checkpoint. */
  #respawnAfterFall(slot) {
    const partner = this.slots.find(other => other !== slot && other.player.grounded && other.player.alive && other.fall <= 0);
    if (!partner) return this.#respawnAtStart(TUNING.voidFall, {}, slot);
    const { player } = slot;
    player.x = partner.player.x; player.y = partner.player.y;
    player.vx = 0; player.vy = 0; player.grounded = true;
    player.physics.resetTransientState?.(player);
    this.breath.reset(slot.index);
    this.pressureDepth.reset(slot.index);
    player.setInvulnerable(TUNING.voidFall.invulnerableMs);
    slot.fall = TUNING.voidFall.freezeMs;
  }

  startLevel(number) { return this.#startLevelData(createLevel(number),false); }
  startTideTrial(trial) {
    const tierCode = ({ easy: 'E', medium: 'M', hard: 'H' })[trial?.tier];
    if (!trial || !trial.puzzle || !trial.layout || !Number.isInteger(trial.seed) ||
        trial.seed < 0 || trial.seed > 0xffffffff || !tierCode ||
        trial.puzzle.realmId !== trial.realm?.id ||
        trial.solution?.verified !== true || trial.solution?.replayed !== true ||
        !Array.isArray(trial.solution.actions) || trial.solution.length !== trial.solution.actions.length ||
        trial.shareCode !== 'TT1-' + trial.seed.toString(36).toUpperCase() + '-' + tierCode) {
      throw new TypeError('A solver-verified generated Tide Trial challenge is required');
    }
    const validation = validateTideTrialLayout(trial.puzzle, trial.layout);
    if (!validation.valid) throw new Error('Tide Trial layout rejected: ' + validation.errors.join('; '));
    const world = GAME_CONFIG.worlds.find(item => item.id === trial.realm?.id);
    if (!world) throw new Error('Tide Trial references an unknown realm');
    const level = {
      id: 'tide-trial-' + trial.seed, number: 1, name: trial.title, world,
      worldIndex: GAME_CONFIG.worlds.indexOf(world) + 1,
      width: trial.layout.width, height: trial.layout.height,
      upperBound: PHYSICS.upperBound, gravity: PHYSICS.gravity,
      platforms: trial.layout.platforms.map(platform => ({ ...platform })),
      hazards: trial.layout.hazards.map(hazard => ({ ...hazard })),
      decorations: [], enemySpawnPoints: [], collectibles: [],
      start: { ...trial.layout.start }, exit: { ...trial.layout.exit },
      puzzle: trial.puzzle, boss: null, background: world.palette, theme: WORLD_THEMES[world.id],
      tideTrial: true, tideTrialTier: trial.tier, tideTrialSeed: trial.seed,
      tideTrialShareCode: trial.shareCode, tideTrialDate: trial.date ?? null
    };
    return this.#startLevelData(level, false, false, true);
  }
  startBonusLevel(index) {
    // Validate the requested stage before changing progression state.
    const level = createBonusLevel(index);
    const owned = new Set(this.profile?.badges ?? []);
    if (allBadgeIds().some(n => !owned.has(n))) throw new Error(`Collect all ${CAMPAIGN.totalLevels} badges to unlock the Seven Echoes`);
    this.progression.unlockBonusCampaign({ source: 'all-badges', stages: CAMPAIGN.bonusStages });
    return this.#startLevelData(level, true);
  }
  startFinalLevel() { if(!this.progression.isFinalStageUnlocked?.()) throw new Error('Complete all seven Echo stages to unlock The Convergence'); return this.#startLevelData(createFinalLevel(),false,true); }
  #startLevelData(level,isBonus,isFinal=false,isTideTrial=false) {
    const number=level.number; if(!isBonus&&!isTideTrial)this.progression.setCurrentLevel(number);
    this.encounters.clearEnemies();
    this.level = level;
    this.breath.configure(level.breathZone ?? null);
    this.pressureDepth.configure(level.pressureZone ?? null);
    this.puzzles.start(level.puzzle ?? null);
    this.#configureShades(level.puzzle?.shade ?? null);
    this.#syncPuzzleGates();
    this.lightBeams.configure(level.puzzle?.lightNetwork ?? null, level.platforms);
    this.lightMirrorStates = null;
    this.lightBlockerSignature = null;
    this.collectibleState = new Set();
    this.completed = false;
    this.bossEncounterStarted = false;
    this.elapsed = 0;
    this.cameraX = 0;
    this.cameraY = 0;
    this.fallRecoveryMs = 0;
    this.hudElapsed = 0;
    this.state.status = 'playing';
    this.state.gameplay.paused = false;
    this.state.gameplay.cameraX = 0;
    this.checkpoints.clear();
    this.lives.levelStart = { ...level.start };
    this.powerUps?.clearPowerUp?.('level-start');
    for (const slot of this.slots) {
      const { player } = slot;
      if (slot.index > 0) slot.powerUps?.clearPowerUp?.('level-start');
      player.sizeScale = 1;
      player.jumpScale = 1;
      player.activePowerUp = null;
      player.protectionHits = 0;
      player.physics.resetTransientState?.(player);
      player.x = level.start.x + slot.index * COOP_SPAWN_SPACING;
      player.y = level.start.y - (player.height - 43);
      player.vx = 0;
      player.vy = 0;
      player.grounded = false;
      player.alive = true;
      player.projectiles.clear();
      player.physics.gravity = level.gravity;
      player.physics.resetTransientState?.(player);
      player.setInvulnerable(TUNING.levelStartInvulnerableMs);
      slot.fall = 0;
    }
    this.events.emit('level.started', { level:number, world:level.world.id, bonus:isBonus, bonusIndex:level.bonusIndex??null, finalStage:isFinal, tideTrial:isTideTrial, ...(isTideTrial ? { tier: level.tideTrialTier, seed: level.tideTrialSeed, shareCode: level.tideTrialShareCode } : {}) });
    this.encounters.spawnEnemies({
      level: number,
      difficulty: this.progression.difficulty,
      platforms: level.platforms,
      spawnPoints: level.enemySpawnPoints
    });
    const label = isFinal ? 'FINAL' : this.levelLabel;
    this.events.emit('world.entered', { level: label, world: level.world.name, difficulty: this.progression.difficulty });
    return level;
  }

  #checkBonusUnlock(badges) {
    if (this.progression.bonusCampaignUnlocked) return;
    if (allBadgeIds().every(n => badges.includes(n))) this.progression.unlockBonusCampaign({ source: 'all-badges', stages: CAMPAIGN.bonusStages });
  }

  /** Level time lives in the shared gameplay state, so the HUD, saves and the world can never disagree. */
  get elapsed() { return this.state.gameplay.elapsedSeconds; }
  set elapsed(seconds) { this.state.gameplay.elapsedSeconds = seconds; }

  update(dt, state, events, input) {
    if (!this.level || this.completed || state.gameplay.paused) return;
    this.elapsed += dt;
    const level = this.level;
    this.slots[0].input = input;
    for (const slot of this.slots) this.#movePlayer(slot, dt, level);
    // The camera follows whoever is furthest ahead; in co-op the others are kept on screen.
    let lead = this.slots[0].player;
    for (let index = 1; index < this.slots.length; index += 1) {
      if (this.slots[index].player.x > lead.x) lead = this.slots[index].player;
    }
    this.cameraX = Math.max(0, Math.min(level.width - GAME_CONFIG.canvas.width,
      lead.x - GAME_CONFIG.canvas.width * TUNING.cameraLead));
    state.gameplay.cameraX = this.cameraX;
    // Campaign levels are side-scrolling and have no vertical traversal; keep the ground near the viewport bottom.
    this.cameraY = 0;
    if (this.coopActive) this.#keepPlayersOnScreen();
    for (let index = 0; index < this.slots.length; index += 1) this.puzzleActors[index].input = this.slots[index].input;
    this.puzzleActors.length = this.slots.length;
    if (this.shadesEnabled) {
      for (const slot of this.slots) {
        const shade = this.shades[slot.index];
        const recordHeld = Boolean(slot.input?.isDown?.('shadeRecord') ?? slot.input?.shadeRecord);
        const playHeld = Boolean(slot.input?.isDown?.('shadePlay') ?? slot.input?.shadePlay);
        if (recordHeld && !slot.shadeRecordHeld) {
          if (shade.isRecording) shade.stopRecording();
          else shade.startRecording(slot.player);
        }
        if (playHeld && !slot.shadePlayHeld && !shade.isRecording && shade.hasTrace) shade.startPlayback();
        slot.shadeRecordHeld = recordHeld;
        slot.shadePlayHeld = playHeld;
        if (shade.isPlaying) {
          shade.update(dt, (deviceId, actor) => this.puzzles.interactFromShade(deviceId, actor, slot.index));
        }
        if (shade.actor) this.puzzleActors.push({
          index: -1, player: null, shadeActor: shade.actor, ownerIndex: slot.index
        });
      }
    }
    const activeBoss = level.boss && this.bossEncounterStarted ? this.encounters.getBoss(level.boss.id) : null;
    const bossCombatState = activeBoss ? this.encounters.getBossCombatState(level.boss.id) : null;
    this.puzzles.update(dt, this.puzzleActors, bossCombatState, this.encounters.getEnemiesForCollision(), level.platforms);
    if (this.shadesEnabled) {
      for (const slot of this.slots) {
        if (this.shades[slot.index].isRecording) {
          this.shades[slot.index].record(dt, slot.player, this.pendingShadeInteractions[slot.index]);
        }
        this.pendingShadeInteractions[slot.index] = null;
      }
    }
    this.#syncPuzzleGates();
    const lightResult = this.#updateLightBeams();
    this.bioluminescence.update(level.bioluminescence, this.players, this.#playerProjectiles(), level.platforms);
    for (const receiver of lightResult.receivers) this.puzzles.setExternalState(receiver.id, receiver.active);

    // The boss encounter begins only when a player reaches the arena boundary.
    // Until then the boss does not exist and cannot patrol or attack from off-screen.
    if (level.boss && this.puzzles.isComplete() && !this.bossEncounterStarted &&
        this.slots.some(slot => slot.player.x + slot.player.width >= level.boss.arena.x)) {
      this.encounters.spawnBoss({
        bossId: level.boss.id,
        difficulty: this.progression.difficulty,
        arena: level.boss.arena
      });
      this.bossEncounterStarted = true;
      this.events.emit('boss.started', { bossId: level.boss.id, world: level.boss.world });
    }

    const world = this.encounterWorld;
    world.player = this.playerCombatant;
    world.platforms = level.platforms;
    world.playerProjectiles = this.#playerProjectiles();
    world.gravity = level.gravity;
    world.bounds.w = level.width;
    world.bounds.h = level.height;
    world.bossVulnerable = this.puzzles.isBossVulnerable();
    this.encounters.updateEnemies(dt, world);
    if (level.boss) this.encounters.updateBoss(dt, world);

    for (const slot of this.slots) {
      this.#updateBreath(slot, dt);
      this.#updatePressureDepth(slot, dt);
      this.#applyHazards(slot, level, lightResult);
      this.#checkVoidFall(slot);
      this.#blockAtEnemies(slot.player);
      this.#collectItems(slot, level);
    }

    const boss = level.boss && this.bossEncounterStarted ? this.encounters.getBoss(level.boss.id) : null;
    const exit = level.exit;
    const atExit = this.slots.some(slot => intersects(this.#playerBounds(slot.player), exit));
    if (atExit && this.puzzles.isComplete() && (!level.boss || boss?.defeatEventSent)) this.#completeLevel(level.boss?.id ?? null);

    this.hudElapsed += dt;
    if (this.hudElapsed >= 0.25) {
      this.hudElapsed = 0;
      this.events.emit('hud.updated', {
        level: this.levelLabel, world: level.world.name,
        difficulty: this.progression.difficulty,
        bossHealth: boss && !boss.defeated ? boss.health / boss.maxHealth * 100 : null
      });
    }
  }

  #updateBreath(slot, dt) {
    if (!slot.player.alive) return;
    const result = this.breath.update(slot.index, slot.player, dt);
    if (!result) return;
    if (result.warningStarted) this.events.emit('player.breathWarning', { playerIndex: slot.index, air: result.air });
    if (result.damage && slot.player.takeDamage({ emitEvent: false, source: 'air-depletion' })) {
      this.events.emit('player.damaged', { amount: 1, source: 'air-depletion', playerIndex: slot.index, applied: true });
    }
  }

  #updatePressureDepth(slot, dt) {
    if (!slot.player.alive) return;
    const result = this.pressureDepth.update(slot.index, slot.player, dt,
      dome => !dome.when || this.puzzles.states.get(dome.when.deviceId) === dome.when.value);
    if (!result) return;
    if (result.warningStarted) this.events.emit('player.pressureWarning', {
      playerIndex: slot.index, exposure: result.exposure, maxExposure: result.maxExposure
    });
    if (result.damage && slot.player.takeDamage({ emitEvent: false, source: 'depth-pressure' })) {
      this.events.emit('player.damaged', { amount: 1, source: 'depth-pressure', playerIndex: slot.index, applied: true });
    }
  }

  #movePlayer(slot, dt, level) {
    const { player } = slot;
    // Briefly freeze player physics after a void respawn. This prevents an
    // immediate second fall while the collision state settles at the spawn floor.
    if (slot.fall > 0) {
      slot.fall = Math.max(0, slot.fall - dt * 1000);
      player.vx = 0;
      player.vy = 0;
      player.grounded = true;
    } else {
      player.update(dt, slot.input, level.platforms, {
        projectileBounds: { left: 0, right: level.width }
      });
    }
    // Enforce the level's authored ceiling for every playable character. Swimming upward
    // stops at the same world-space boundary regardless of camera position or canvas size.
    if (player.y < level.upperBound) {
      player.y = level.upperBound;
      if (player.vy < 0) player.vy = 0;
    }
    player.x = Math.max(0, Math.min(level.width - player.width, player.x));
  }

  /** Co-op: nobody can be left behind or run off the front of the screen. */
  #keepPlayersOnScreen() {
    const left = this.cameraX, right = this.cameraX + GAME_CONFIG.canvas.width;
    for (const { player } of this.slots) {
      if (player.x < left) { player.x = left; if (player.vx < 0) player.vx = 0; }
      else if (player.x + player.width > right) { player.x = right - player.width; if (player.vx > 0) player.vx = 0; }
    }
  }

  #playerProjectiles() {
    if (this.slots.length === 1) return this.player.projectiles.items;
    const projectiles = this.projectileBuffer;
    projectiles.length = 0;
    for (const slot of this.slots) {
      for (const projectile of slot.player.projectiles.items) projectiles.push(projectile);
    }
    return projectiles;
  }

  #updateLightBeams() {
    const mirrors = this.lightBeams.network?.mirrors ?? [];
    const blockers = this.puzzles.getLightOccluders();
    const blockerSignature = blockers.map(item => `${item.id}:${item.x}:${item.y}:${item.w}:${item.h}`).join('|');
    let changed = this.lightMirrorStates === null || this.lightMirrorStates.length !== mirrors.length ||
      blockerSignature !== this.lightBlockerSignature;
    if (!changed) {
      for (let index = 0; index < mirrors.length; index += 1) {
        if (this.lightMirrorStates[index] !== this.puzzles.states.get(mirrors[index].deviceId)) {
          changed = true;
          break;
        }
      }
    }
    if (!changed) return this.lightBeams.result;

    const result = this.lightBeams.update(this.puzzles.states, blockers);
    this.lightMirrorStates = mirrors.map(mirror => this.puzzles.states.get(mirror.deviceId));
    this.lightBlockerSignature = blockerSignature;
    return result;
  }

  // Authored hazards deal ordinary combat damage through the shared event bus.
  #applyHazards(slot, level, lightResult = this.lightBeams.result) {
    const { player } = slot;
    for (const hazard of level.hazards ?? []) {
      if (player.invulnerabilityMs > 0 || !intersects(this.#playerBounds(player), hazard)) continue;
      if (player.takeDamage({ emitEvent: false, source: 'hazard' })) {
        this.events.emit('player.damaged', { amount: 1, source: 'hazard', hazardId: hazard.id, playerIndex: slot.index, applied: true });
      }
      break;
    }
    if (player.invulnerabilityMs > 0) return;
    for (const contact of this.lightBeams.getHazardContacts(this.#playerBounds(player))) {
      if (player.takeDamage({ emitEvent: false, source: 'sentinel-beam' })) {
        this.events.emit('player.damaged', { amount: 1, source: 'sentinel-beam',
          hazardId: contact.id, playerIndex: slot.index, applied: true });
      }
      break;
    }
  }

  // A void fall costs a life and uses the same safe, timed respawn path as recovery.
  #checkVoidFall(slot) {
    if (slot.player.y <= PHYSICS.groundY + PHYSICS.fallMargin) return;
    this.events.emit('player.damaged', { amount: 1, source: 'fall', playerIndex: slot.index, applied: true });
    if (this.coopActive) this.#respawnAfterFall(slot);
    else this.#respawnAtStart(TUNING.voidFall, {}, slot);
  }

  // Enemies are solid obstacles: stop horizontal player movement at their sides.
  // Stomped/dead enemies and upward bounce motion are intentionally not blocked.
  #blockAtEnemies(player) {
    for (const enemy of this.encounters.getEnemiesForCollision()) {
      if (enemy.dead || !overlaps(this.#playerBounds(player), enemy.x, enemy.y, enemy.w, enemy.h)) continue;
      if (player.vy < 0) continue;
      const playerRight = player.x + player.width;
      const enemyRight = enemy.x + enemy.w;
      const centerPlayer = player.x + player.width / 2;
      const centerEnemy = enemy.x + enemy.w / 2;
      if (player.vx >= 0 && centerPlayer <= centerEnemy) player.x = enemy.x - player.width;
      else if (player.vx <= 0 && centerPlayer >= centerEnemy) player.x = enemyRight;
      else if (playerRight > enemy.x && player.x < enemyRight) player.x = centerPlayer < centerEnemy ? enemy.x - player.width : enemyRight;
      player.vx = 0;
    }
  }

  #collectItems(slot, level) {
    const { player } = slot;
    for (const item of level.collectibles) {
      if (this.collectibleState.has(item.id)) continue;
      if (!overlaps(this.#playerBounds(player), item.x, item.y, 30, 30)) continue;
      this.collectibleState.add(item.id);
      if (item.type === 'badge') {
        const badges = this.profile?.badges ?? [];
        if (!badges.includes(item.badgeId)) { badges.push(item.badgeId); this.events.emit('badge.collected', { level: level.number, badgeId: item.badgeId }); }
        this.#checkBonusUnlock(badges);
      } else if (item.type === 'powerup') (slot.powerUps ?? this.powerUps).collectPowerUp(item.powerUp);
      else if (item.type === 'life') this.lives.collectBonusLife(item);
      else if (item.type === 'checkpoint') this.checkpoints.activateCheckpoint({ id: item.id, x: item.x, y: item.y - player.height, level: level.number });
    }
  }

  #completeLevel(bossId = null) {
    if (this.completed || !this.level || !this.puzzles.isComplete()) return false;
    this.completed = true;
    const isTideTrial = this.level.tideTrial === true;
    const isCampaign = !this.level.finalStage && !this.level.bonus && !isTideTrial;
    let result;
    try {
    result = isTideTrial ? {
      tideTrial: true, tier: this.level.tideTrialTier, seed: this.level.tideTrialSeed,
      shareCode: this.level.tideTrialShareCode, score: this.score.getScore(), time: this.elapsed
    } : this.level.finalStage ? this.progression.completeFinalStage() : this.level.bonus ? this.progression.completeBonusLevel(this.level.bonusIndex) : this.progression.completeLevel({
      level: this.level.number,
      difficulty: this.progression.difficulty,
      score: this.score.getScore(),
      time: this.elapsed,
      bossId
    });
    } catch (error) {
      this.completed = false;
      throw error;
    }
    this.state.status = 'victory';
    if (isCampaign && this.level.number < CAMPAIGN.totalLevels) {
      const nextLevel = this.level.number + 1;
      if (nextLevel > this.progression.currentLevel) this.progression.setCurrentLevel(nextLevel);
    } else if (result.newlyUnlocked?.length && result.newlyUnlocked[0] > this.progression.currentLevel) {
      this.progression.setCurrentLevel(result.newlyUnlocked[0]);
    }
    const alreadyAnnounced = isCampaign && this.progression.events === this.events;
    let announceError = null;
    try { if (!alreadyAnnounced) this.events.emit('level.completed', result); } catch (error) { announceError = error; }
    this.showCompletionScreen(bossId);
    if (announceError) throw announceError;
    return result;
  }

  /** Re-display the correct completion screen after a completed save is loaded. */
  showCompletionScreen(bossId = this.level?.boss?.id ?? null) {
    if (!this.level || !this.completed) return false;
    const level = this.level, playerName = this.player.name;
    const screen = level.tideTrial ? {
      kind: 'tide-trial-victory', tier: level.tideTrialTier,
      shareCode: level.tideTrialShareCode, seed: level.tideTrialSeed, realm: level.world.name, playerName
    } : level.finalStage ? { kind: 'final-ending', playerName, convergence: true }
      : level.bonus ? { kind: 'bonus-victory', bonusIndex: level.bonusIndex, bossId, playerName }
      : level.number === CAMPAIGN.totalLevels ? { kind: 'final-ending', playerName }
      : bossId ? { kind: 'boss-victory', level: level.number, bossId, playerName }
      : { kind: 'victory', level: level.number, playerName };
    this.events.emit('level.completionScreen', screen);
    return true;
  }

  serializeState() {
    if (!this.level) return null;
    return {
      level: this.level.number,
      ...(this.level.bonus?{bonusIndex:this.level.bonusIndex}:{}), ...(this.level.finalStage?{finalStage:true}:{}),
      elapsed: this.elapsed,
      cameraX: this.cameraX,
      completed: this.completed,
      ...(this.level.puzzle ? { puzzle: this.puzzles.serialize() } : {}),
      ...(this.breath.enabled ? { breath: this.breath.serialize() } : {}),
      ...(this.pressureDepth.enabled ? { pressureDepth: this.pressureDepth.serialize() } : {}),
      ...(this.shadesEnabled ? { shadeTraces: this.shades.map(shade => shade.hasTrace ? shade.serialize() : null) } : {}),
      collectibles: this.level.collectibles.map(item => ({ id: item.id, collected: this.collectibleState.has(item.id) })),
      encounter: this.encounters.serializeEncounter()
    };
  }

  validateSnapshot(snapshot) {
    if (snapshot == null) return true;
    if (!snapshot || !Number.isInteger(snapshot.level) || snapshot.level < 1 || snapshot.level > GAME_CONFIG.progression.totalLevels ||
        (snapshot.bonusIndex!==undefined&&(!Number.isInteger(snapshot.bonusIndex)||snapshot.bonusIndex<1||snapshot.bonusIndex>CAMPAIGN.bonusStages||snapshot.level!==snapshot.bonusIndex*3)) || (snapshot.finalStage!==undefined&&snapshot.finalStage!==true) || (snapshot.finalStage===true&&(snapshot.bonusIndex!==undefined||snapshot.level!==GAME_CONFIG.progression.totalLevels)) || !Number.isFinite(snapshot.elapsed) || snapshot.elapsed < 0 ||
        !Number.isFinite(snapshot.cameraX) || snapshot.cameraX < 0 ||
        typeof snapshot.completed !== 'boolean' || !Array.isArray(snapshot.collectibles) ||
        !snapshot.encounter || typeof snapshot.encounter !== 'object') {
      throw new TypeError('Invalid saved world state');
    }
    const expected = snapshot.finalStage?createFinalLevel():snapshot.bonusIndex?createBonusLevel(snapshot.bonusIndex):createLevel(snapshot.level);
    if (expected.pressureZone && snapshot.pressureDepth !== undefined) {
      const validator = new PressureDomeSystem(expected.pressureZone);
      validator.validateSnapshot(snapshot.pressureDepth);
    } else if (!expected.pressureZone && snapshot.pressureDepth !== undefined) {
      throw new TypeError('Saved pressure state does not match the active level');
    }
    if (expected.breathZone && snapshot.breath !== undefined) {
      const validator = new BreathSystem(expected.breathZone);
      validator.validateSnapshot(snapshot.breath);
    } else if (!expected.breathZone && snapshot.breath !== undefined) {
      throw new TypeError('Saved breath state does not match the active level');
    }
    if (snapshot.shadeTraces !== undefined) {
      if (!Array.isArray(snapshot.shadeTraces) || snapshot.shadeTraces.length > 2 ||
          (!expected.puzzle?.shade && snapshot.shadeTraces.some(trace => trace != null))) {
        throw new TypeError('Saved Norn shade traces do not match the active level');
      }
      const allowedDeviceIds = expected.puzzle?.shade?.deviceIds ?? [];
      for (const trace of snapshot.shadeTraces) {
        if (trace != null) new NornsShadeSystem({ allowedDeviceIds }).validateSnapshot(trace);
      }
    }
    if (expected.puzzle && snapshot.puzzle !== undefined) {
      const validator = new PuzzleSystem();
      validator.start(expected.puzzle);
      validator.validateSnapshot(snapshot.puzzle);
      if (snapshot.completed && !snapshot.puzzle.completed) throw new TypeError('A completed level must have a completed puzzle');
      if (snapshot.encounter?.bosses?.length && !snapshot.puzzle.completed) throw new TypeError('A boss encounter cannot precede puzzle completion');
    } else if (!expected.puzzle && snapshot.puzzle !== undefined) throw new TypeError('Saved puzzle state does not match the active level');
    const expectedItems = new Map(expected.collectibles.map(item => [item.id, item]));
    if (snapshot.collectibles.length !== expected.collectibles.length ||
        snapshot.collectibles.some(item => !item || !expectedItems.has(item.id) || typeof item.collected !== 'boolean') ||
        new Set(snapshot.collectibles.map(item => item.id)).size !== snapshot.collectibles.length) {
      throw new TypeError('Saved collectibles do not match the active level');
    }
    this.encounters.validateEncounterSnapshot(snapshot.encounter);
    const bosses = snapshot.encounter.bosses;
    if (bosses.length > 1 || bosses.some(boss => !expected.boss || boss.id !== expected.boss.id) ||
        (bosses.length > 0 && snapshot.encounter.activeBossId !== bosses[0].id) ||
        (snapshot.encounter.activeBossId != null && snapshot.encounter.activeBossId !== expected.boss?.id)) {
      throw new TypeError('Saved boss encounter does not match the active level');
    }
    return true;
  }

  restore(snapshot) {
    if (snapshot == null) {
      this.level = null;
      this.breath.configure(null);
      this.pressureDepth.configure(null);
      this.#configureShades(null);
      this.puzzles.start(null);
      this.collectibleState.clear();
      this.encounters.clearEnemies();
      this.completed = false;
      this.bossEncounterStarted = false;
      this.elapsed = 0;
      this.cameraX = 0;
      this.cameraY = 0;
      this.state.status = 'menu';
      this.fallRecoveryMs = 0;
      this.state.gameplay.cameraX = 0;
      return true;
    }
    this.validateSnapshot(snapshot);
    const level = snapshot.finalStage?createFinalLevel():snapshot.bonusIndex?createBonusLevel(snapshot.bonusIndex):createLevel(snapshot.level);
    const collected = new Map(snapshot.collectibles.map(item => [item.id, item.collected]));
    this.collectibleState = new Set([...collected].filter(([,isCollected]) => isCollected).map(([id]) => id));
    this.level = level;
    this.breath.configure(level.breathZone ?? null);
    if (snapshot.breath) this.breath.restore(snapshot.breath);
    this.pressureDepth.configure(level.pressureZone ?? null);
    if (snapshot.pressureDepth) this.pressureDepth.restore(snapshot.pressureDepth);
    this.puzzles.start(level.puzzle ?? null);
    this.#configureShades(level.puzzle?.shade ?? null);
    if (snapshot.shadeTraces) {
      snapshot.shadeTraces.forEach((trace, index) => {
        if (trace) { this.shades[index].restore(trace); this.shades[index].startPlayback(); }
      });
    }
    if (snapshot.puzzle) this.puzzles.restore(snapshot.puzzle);
    this.#syncPuzzleGates();
    this.lightBeams.configure(level.puzzle?.lightNetwork ?? null, level.platforms);
    this.lightMirrorStates = null;
    const lightResult = this.#updateLightBeams();
    for (const receiver of lightResult.receivers) this.puzzles.setExternalState(receiver.id, receiver.active);
    this.elapsed = snapshot.elapsed;
    this.cameraX = Math.max(0, Math.min(level.width - GAME_CONFIG.canvas.width, snapshot.cameraX));
    this.cameraY = 0;
    this.completed = snapshot.completed;
    this.bossEncounterStarted = Boolean(level.boss && snapshot.encounter.bosses.some(boss => boss.id === level.boss.id));
    this.hudElapsed = 0;
    this.fallRecoveryMs = 0;
    this.state.status = this.completed ? 'victory' : 'playing';
    this.state.gameplay.cameraX = this.cameraX;
    this.state.gameplay.paused = false;
    this.player.physics.gravity = level.gravity;
    this.player.physics.resetTransientState?.(this.player);
    this.player.alive = true;
    this.player.invulnerabilityMs = 0;
    this.player.shootWasDown = false;
    this.player.projectiles?.clear?.();
    this.alignCoop(); // extra players are not saved: stand them beside the restored player
    this.encounters.restoreEncounter(snapshot.encounter);
    return true;
  }

  restoreState(snapshot) { return this.restore(snapshot); }

  render(ctx) {
    this.renderer.render(this, ctx);
  }

  stop() {
    this.state.status = 'menu';
    this.fallRecoveryMs = 0;
    this.state.gameplay.paused = true;
    this.level = null;
    this.breath.configure(null);
    this.pressureDepth.configure(null);
    this.#configureShades(null);
    this.puzzles.start(null);
    this.collectibleState.clear();
    this.encounters.clearEnemies();
  }

  dispose() {
    for (const unsubscribe of this.unsubscribers) unsubscribe?.();
    this.combat.dispose();
    this.encounters.clearEnemies();
  }
}

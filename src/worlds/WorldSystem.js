import { createLevel, createBonusLevel, createFinalLevel } from './levels.js';
import { GAME_CONFIG } from '../game-config.js';
import { LevelRenderer } from './LevelRenderer.js';
import { CombatResolver } from './CombatResolver.js';
import { EncounterSystem } from '../enemies/index.js';

const intersects = (a, b) =>
  a.x < b.x + b.w && a.x + a.w > b.x &&
  a.y < b.y + b.h && a.y + a.h > b.y;

/** Owns the active level lifecycle and composes player, enemies, bosses and progression. */
export class WorldSystem {
  constructor({ canvas, player, state, events, progression, score, lives, powerUps, checkpoints, profile = null, ui }) {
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
    this.ui = ui;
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
    this.combat = new CombatResolver({ events, lives, state, player, getUi: () => this.ui, getLevel: () => this.level });
    this.playerCombatant = {
      getBounds: () => ({ x: player.x, y: player.y, w: player.width, h: player.height }),
      get x() { return player.x; },
      get y() { return player.y; },
      get vx() { return player.vx; },
      get vy() { return player.vy; },
      isInvulnerable: () => player.isInvulnerable,
      onDamaged: (amount, source) => player.takeDamage({ emitEvent: false, source })
    };
    this.unsubscribers = [
      events.on('enemy.defeated', () => this.score.addScore(250)),
      events.on('enemy.stomped', () => { this.player.vy = -300; this.player.grounded = false; }),
      events.on('boss.defeated', event => this.#completeLevel(this.level?.boss?.id ?? event?.bossId)),
      events.on('player.recovered', () => this.#placeOnSafeStartFloor())
    ];

  }

  #placeOnSafeStartFloor() {
    if (!this.level) return;
    const level = this.level;
    const x = level.start.x;
    const floor = level.platforms
      .filter(platform => !platform.oneWay && x + this.player.width > platform.x && x < platform.x + platform.w)
      .sort((a, b) => a.y - b.y)[0];
    this.player.x = x;
    this.player.y = floor ? floor.y - this.player.height : level.start.y;
    this.player.vx = 0;
    this.player.vy = 0;
    this.player.grounded = Boolean(floor);
    this.player.physics.resetTransientState?.();
    this.player.setInvulnerable(1500);
    this.fallRecoveryMs = 1500;
  }

  startLevel(number) { return this.#startLevelData(createLevel(number),false); }
  startBonusLevel(index) {
    const owned=new Set(this.profile?.badges??[]);
    if(Array.from({length:GAME_CONFIG.progression.totalLevels},(_,i)=>i+1).some(n=>!owned.has(n))) throw new Error('Collect all 21 badges to unlock the Seven Echoes');
    this.progression.unlockBonusCampaign(); return this.#startLevelData(createBonusLevel(index),true);
  }
  startFinalLevel() { if(!this.progression.isFinalStageUnlocked?.()) throw new Error('Complete all seven Echo stages to unlock The Convergence'); return this.#startLevelData(createFinalLevel(),false,true); }
  #startLevelData(level,isBonus,isFinal=false) {
    const number=level.number; if(!isBonus)this.progression.setCurrentLevel(number);
    this.encounters.clearEnemies();
    this.level = level;
    this.collectibleState = new Set();
    this.completed = false;
    this.bossEncounterStarted = false;
    this.elapsed = 0;
    this.cameraX = 0;
    this.cameraY = 0;
    this.state.status = 'playing';
    this.state.gameplay.paused = false;
    this.state.gameplay.elapsedSeconds = 0;
    this.state.gameplay.cameraX = 0;
    this.checkpoints.clear();
    this.lives.levelStart = { ...level.start };
    this.powerUps?.clearPowerUp?.('level-start');
    this.player.sizeScale = 1;
    this.player.jumpScale = 1;
    this.player.activePowerUp = null;
    this.player.protectionHits = 0;
    this.player.physics.resetTransientState?.();
    this.player.x = level.start.x;
    this.player.y = level.start.y - (this.player.height - 43);
    this.player.vx = 0;
    this.player.vy = 0;
    this.player.grounded = false;
    this.player.alive = true;
    this.player.projectiles.clear();
    this.player.physics.gravity = level.gravity;
    this.player.physics.resetTransientState?.();
    this.player.setInvulnerable(900);
    this.events.emit('level.started', { level:number, world:level.world.id, bonus:isBonus, bonusIndex:level.bonusIndex??null, finalStage:isFinal });
    this.encounters.spawnEnemies({
      level: number,
      difficulty: this.progression.difficulty,
      platforms: level.platforms,
      spawnPoints: level.enemySpawnPoints
    });
    this.ui?.showGameplay?.({ level:isFinal?'FINAL':isBonus?'BONUS '+level.bonusIndex+'/7':number, world:level.world.name });
    this.ui?.updateHUD?.({ level:isFinal?'FINAL':isBonus?'BONUS '+level.bonusIndex+'/7':number, world:level.world.name, difficulty:this.progression.difficulty });
    return level;
  }

  update(dt, state, events, input) {
    if (!this.level || this.completed || state.gameplay.paused) return;
    this.elapsed += dt;
    const level = this.level;
    // Briefly freeze player physics after a void respawn. This prevents an
    // immediate second fall while the collision state settles at the spawn floor.
    if (this.fallRecoveryMs > 0) {
      this.fallRecoveryMs = Math.max(0, this.fallRecoveryMs - dt * 1000);
      this.player.vx = 0;
      this.player.vy = 0;
      this.player.grounded = true;
    } else {
      this.player.update(dt, input, level.platforms, {
        projectileBounds: { left: 0, right: level.width }
      });
    }
    this.player.x = Math.max(0, Math.min(level.width - this.player.width, this.player.x));
    this.cameraX = Math.max(0, Math.min(level.width - GAME_CONFIG.canvas.width,
      this.player.x - GAME_CONFIG.canvas.width * 0.36));
    state.gameplay.cameraX = this.cameraX;
    // Campaign levels are side-scrolling and have no vertical traversal; keep the ground near the viewport bottom.
    this.cameraY = 0;

    // The boss encounter begins only when the player reaches the arena boundary.
    // Until then the boss does not exist and cannot patrol or attack from off-screen.
    if (level.boss && !this.bossEncounterStarted &&
        this.player.x + this.player.width >= level.boss.arena.x) {
      this.encounters.spawnBoss({
        bossId: level.boss.id,
        difficulty: this.progression.difficulty,
        arena: level.boss.arena
      });
      this.bossEncounterStarted = true;
      this.events.emit('boss.started', { bossId: level.boss.id, world: level.boss.world });
    }

    const world = {
      player: this.playerCombatant,
      platforms: level.platforms,
      playerProjectiles: this.player.projectiles.items,
      gravity: level.gravity,
      bounds: { w: level.width, h: level.height }
    };
    this.encounters.updateEnemies(dt, world);
    if (level.boss) this.encounters.updateBoss(dt, world);

    // Authored hazards deal ordinary combat damage through the shared event bus.
    for (const hazard of level.hazards ?? []) {
      if (!intersects(this.playerCombatant.getBounds(), hazard) || this.player.isInvulnerable) continue;
      if (this.player.takeDamage({ emitEvent: false, source: 'hazard' })) {
        this.events.emit('player.damaged', { amount: 1, source: 'hazard', hazardId: hazard.id, applied: true });
      }
      break;
    }

    // Void fall: respawn at the level's canonical start anchor, not the checkpoint.
    // The start floor is always a solid floor (oneWay=false), so place the player
    // exactly on its top and suppress the fall trigger during recovery.
    if (this.player.y > GAME_CONFIG.physics.groundY + 120) {
      this.events.emit('player.damaged', { amount: 1, source: 'fall', applied: true });
      const startFloor = level.platforms
        .filter(platform => !platform.oneWay && this.player.x + this.player.width > platform.x &&
          this.player.x < platform.x + platform.w)
        .sort((a, b) => a.y - b.y)[0];
      const respawnX = level.start.x;
      const safeFloor = level.platforms.find(platform => !platform.oneWay &&
        respawnX + this.player.width > platform.x && respawnX < platform.x + platform.w);
      this.player.x = respawnX;
      this.player.y = (safeFloor ?? startFloor)?.y - this.player.height ?? level.start.y;
      this.player.vx = 0;
      this.player.vy = 0;
      this.player.grounded = Boolean(safeFloor ?? startFloor);
      this.player.physics.resetTransientState?.();
      this.player.setInvulnerable(1100);
      this.fallRecoveryMs = 1200;
    }
    if (this.fallRecoveryMs > 0) this.fallRecoveryMs = Math.max(0, this.fallRecoveryMs - dt * 1000);

    // Enemies are solid obstacles: stop horizontal player movement at their sides.
    // Stomped/dead enemies and upward bounce motion are intentionally not blocked.
    for (const enemy of this.encounters.getEnemiesForCollision()) {
      if (enemy.dead || !intersects(this.playerCombatant.getBounds(), { x: enemy.x, y: enemy.y, w: enemy.w, h: enemy.h })) continue;
      if (this.player.vy < 0) continue;
      const playerRight = this.player.x + this.player.width;
      const enemyRight = enemy.x + enemy.w;
      const centerPlayer = this.player.x + this.player.width / 2;
      const centerEnemy = enemy.x + enemy.w / 2;
      if (this.player.vx >= 0 && centerPlayer <= centerEnemy) this.player.x = enemy.x - this.player.width;
      else if (this.player.vx <= 0 && centerPlayer >= centerEnemy) this.player.x = enemyRight;
      else if (playerRight > enemy.x && this.player.x < enemyRight) this.player.x = centerPlayer < centerEnemy ? enemy.x - this.player.width : enemyRight;
      this.player.vx = 0;
    }


    for (const item of level.collectibles) {
      if (this.collectibleState.has(item.id)) continue;
      const bounds = { x: item.x, y: item.y, w: 30, h: 30 };
      if (!intersects(this.playerCombatant.getBounds(), bounds)) continue;
      this.collectibleState.add(item.id);
      if (item.type === 'badge') {
        const badges = this.profile?.badges ?? [];
        if (!badges.includes(item.badgeId)) { badges.push(item.badgeId); this.events.emit('badge.collected', { level: level.number, badgeId: item.badgeId }); }
        if (!this.progression.bonusCampaignUnlocked && Array.from({length:GAME_CONFIG.progression.totalLevels},(_,i)=>i+1).every(n=>badges.includes(n))) { this.progression.unlockBonusCampaign(); this.events.emit('bonus.unlocked', {stages:7,source:'all-badges'}); }
        const completeSet = new Set(badges);
        if (Array.from({ length: GAME_CONFIG.progression.totalLevels }, (_, i) => i + 1).every(id => completeSet.has(id))) {
          this.progression.unlockBonusCampaign();
          this.events.emit('bonus.unlocked', { stages: 7, source: 'all-badges' });
        }
      } else if (item.type === 'powerup') this.powerUps.collectPowerUp(item.powerUp);
      else if (item.type === 'life') this.lives.collectBonusLife(item);
      else if (item.type === 'checkpoint') this.checkpoints.activateCheckpoint({ id: item.id, x: item.x, y: item.y - this.player.height, level: level.number });
    }

    const boss = level.boss && this.bossEncounterStarted ? this.encounters.getBoss(level.boss.id) : null;
    const exit = level.exit;
    const atExit = intersects(this.playerCombatant.getBounds(), exit);
    if (atExit && (!level.boss || boss?.defeatEventSent)) this.#completeLevel(level.boss?.id ?? null);

    this.hudElapsed += dt;
    if (this.hudElapsed >= 0.25) {
      this.hudElapsed = 0;
      this.ui?.updateHUD?.({
        level: level.bonus ? 'BONUS '+level.bonusIndex+'/7' : level.number, world: level.world.name,
        difficulty: this.progression.difficulty,
        bossHealth: boss && !boss.defeated ? boss.health / boss.maxHealth * 100 : null
      });
    }
  }

  #completeLevel(bossId = null) {
    if (this.completed || !this.level) return false;
    this.completed = true;
    const result = this.level.finalStage ? this.progression.completeFinalStage() : this.level.bonus ? this.progression.completeBonusLevel(this.level.bonusIndex) : this.progression.completeLevel({
      level: this.level.number,
      difficulty: this.progression.difficulty,
      score: this.score.getScore(),
      time: this.elapsed,
      bossId
    });
    this.state.status = 'victory';
    if (result.newlyUnlocked?.length) this.progression.setCurrentLevel(result.newlyUnlocked[0]);
    this.events.emit('level.completed', result);
    if (this.level.finalStage) this.ui?.showFinalEnding?.({playerName:this.player.name,convergence:true});
    else if (this.level.bonus) this.ui?.showBonusVictory?.({bonusIndex:this.level.bonusIndex,bossId,playerName:this.player.name});
    else if (this.level.number === GAME_CONFIG.progression.totalLevels) this.ui?.showFinalEnding?.({ playerName: this.player.name });
    else if (bossId) this.ui?.showBossVictory?.({ level: this.level.number, bossId, playerName: this.player.name });
    else this.ui?.showVictory?.({ level: this.level.number, playerName: this.player.name });
    return result;
  }

  serializeState() {
    if (!this.level) return null;
    return {
      level: this.level.number,
      ...(this.level.bonus?{bonusIndex:this.level.bonusIndex}:{}), ...(this.level.finalStage?{finalStage:true}:{}),
      elapsed: this.elapsed,
      cameraX: this.cameraX,
      completed: this.completed,
      collectibles: this.level.collectibles.map(item => ({ id: item.id, collected: this.collectibleState.has(item.id) })),
      encounter: this.encounters.serializeEncounter()
    };
  }

  validateSnapshot(snapshot) {
    if (snapshot == null) return true;
    if (!snapshot || !Number.isInteger(snapshot.level) || snapshot.level < 1 || snapshot.level > GAME_CONFIG.progression.totalLevels ||
        (snapshot.bonusIndex!==undefined&&(!Number.isInteger(snapshot.bonusIndex)||snapshot.bonusIndex<1||snapshot.bonusIndex>7)) || (snapshot.finalStage!==undefined&&typeof snapshot.finalStage!=='boolean') || !Number.isFinite(snapshot.elapsed) || snapshot.elapsed < 0 ||
        !Number.isFinite(snapshot.cameraX) || snapshot.cameraX < 0 ||
        typeof snapshot.completed !== 'boolean' || !Array.isArray(snapshot.collectibles) ||
        !snapshot.encounter || typeof snapshot.encounter !== 'object') {
      throw new TypeError('Invalid saved world state');
    }
    const expected = snapshot.finalStage?createFinalLevel():snapshot.bonusIndex?createBonusLevel(snapshot.bonusIndex):createLevel(snapshot.level);
    const expectedItems = new Map(expected.collectibles.map(item => [item.id, item]));
    // Older saves contain fewer pickups because campaign routes have since
    // been extended. Accept a valid subset; newly introduced pickups remain fresh.
    if (snapshot.collectibles.length > expected.collectibles.length ||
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
      this.collectibleState.clear();
      this.encounters.clearEnemies();
      this.completed = false;
      this.bossEncounterStarted = false;
      this.elapsed = 0;
      this.cameraX = 0;
      this.cameraY = 0;
      this.state.status = 'menu';
      this.state.gameplay.elapsedSeconds = 0;
      this.state.gameplay.cameraX = 0;
      return true;
    }
    this.validateSnapshot(snapshot);
    const level = snapshot.finalStage?createFinalLevel():snapshot.bonusIndex?createBonusLevel(snapshot.bonusIndex):createLevel(snapshot.level);
    const collected = new Map(snapshot.collectibles.map(item => [item.id, item.collected]));
    this.collectibleState = new Set([...collected].filter(([,isCollected]) => isCollected).map(([id]) => id));
    this.level = level;
    this.elapsed = snapshot.elapsed;
    this.cameraX = Math.max(0, Math.min(level.width - GAME_CONFIG.canvas.width, snapshot.cameraX));
    this.cameraY = 0;
    this.completed = snapshot.completed;
    this.bossEncounterStarted = Boolean(level.boss && snapshot.encounter.bosses.some(boss => boss.id === level.boss.id));
    this.hudElapsed = 0;
    this.state.status = this.completed ? 'victory' : 'playing';
    this.state.gameplay.elapsedSeconds = this.elapsed;
    this.state.gameplay.cameraX = this.cameraX;
    this.state.gameplay.paused = false;
    this.player.physics.gravity = level.gravity;
    this.player.physics.resetTransientState?.();
    this.player.alive = true;
    this.player.invulnerabilityMs = 0;
    this.player.shootWasDown = false;
    this.player.projectiles?.clear?.();
    this.encounters.restoreEncounter(snapshot.encounter);
    return true;
  }

  restoreState(snapshot) { return this.restore(snapshot); }

  render(ctx) {
    this.renderer.render(this, ctx);
  }

  stop() {
    this.state.status = 'menu';
    this.state.gameplay.paused = true;
    this.level = null;
    this.collectibleState.clear();
    this.encounters.clearEnemies();
  }

  dispose() {
    for (const unsubscribe of this.unsubscribers) unsubscribe?.();
    this.combat.dispose();
    this.encounters.clearEnemies();
  }
}

import { EventBus } from '../event-bus.js';
import { GAME_CONFIG } from '../game-config.js';
import { Orca } from './Orca.js';
import { PowerUpManager } from '../progression/PowerUpManager.js';

/** Events that must stay private to the second player so they never act on player 1. */
const LOCAL_EVENTS = new Set(['player.protectionConsumed', 'player.recovered']);

/** An event bus that also forwards everything except the local events to the shared game bus. */
export class ScopedEventBus extends EventBus {
  constructor(parent, local = LOCAL_EVENTS) { super(); this.parent = parent; this.local = local; }
  emit(type, payload) {
    const listeners = super.emit(type, payload);
    if (!this.local.has(type)) this.parent.emit(type, payload);
    return listeners;
  }
}

/** A different character and colour from player 1, so the two are easy to tell apart. */
export function defaultSecondPlayer(first) {
  const characters = GAME_CONFIG.playableCharacters.map(character => character.id);
  const colours = GAME_CONFIG.playerColours;
  return {
    name: 'Player 2',
    characterType: characters[(characters.indexOf(first.characterType) + 1) % characters.length],
    color: colours[(colours.indexOf(first.color) + 2) % colours.length]
  };
}

/**
 * Player 2 for local co-op: its own Orca and power-up slot on a scoped bus. Lives, score and
 * checkpoints stay shared with player 1; power-ups and shields belong to whoever collected them.
 */
export function createCoopPlayer({ events, first }) {
  const bus = new ScopedEventBus(events);
  const options = defaultSecondPlayer(first);
  const player = new Orca({ x: first.x + 72, y: first.y, ...options, events: bus });
  const powerUps = new PowerUpManager({ player, events: bus });
  return { player, powerUps, events: bus, dispose() { bus.clear(); } };
}

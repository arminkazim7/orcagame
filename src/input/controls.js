/** Player controls: the shared controller object and the keyboard layouts for one or two players. */
export const CONTROL_NAMES = ['left', 'right', 'jump', 'down', 'shoot', 'interact', 'sonar', 'callWhistle', 'callPulse', 'callContact', 'shadeRecord', 'shadePlay', 'dropThrough'];
export const CONTROL_ALIASES = { ArrowLeft: 'left', KeyA: 'left', a: 'left', A: 'left', ArrowRight: 'right', KeyD: 'right', d: 'right', D: 'right', Space: 'jump', ArrowUp: 'jump', KeyW: 'jump', w: 'jump', W: 'jump', ArrowDown: 'down', KeyS: 'down', s: 'down', S: 'down', KeyX: 'shoot', KeyF: 'shoot', x: 'shoot', X: 'shoot', f: 'shoot', F: 'shoot', KeyE: 'interact', e: 'interact', E: 'interact', KeyQ: 'sonar', q: 'sonar', Q: 'sonar', KeyC: 'callWhistle', c: 'callWhistle', C: 'callWhistle', NumpadMultiply: 'callWhistle', KeyV: 'callPulse', v: 'callPulse', V: 'callPulse', NumpadAdd: 'callPulse', KeyB: 'callContact', NumpadSubtract: 'callContact', Numpad0: 'interact', NumpadDecimal: 'sonar', KeyR: 'shadeRecord', KeyT: 'shadePlay', NumpadDivide: 'shadeRecord', Numpad5: 'shadePlay' };

/** One player: arrows and WASD both work. */
export const SOLO_KEYS = Object.freeze({ ArrowLeft: 'left', KeyA: 'left', ArrowRight: 'right', KeyD: 'right', Space: 'jump', ArrowUp: 'jump', KeyW: 'jump', ArrowDown: 'down', KeyS: 'down', KeyX: 'shoot', KeyF: 'shoot', KeyE: 'interact', KeyQ: 'sonar', KeyC: 'callWhistle', KeyV: 'callPulse', KeyB: 'callContact', KeyR: 'shadeRecord', KeyT: 'shadePlay' });
/** Two players share the keyboard: player 1 on the left hand, player 2 on the arrows. */
export const COOP_KEYS = Object.freeze([
  Object.freeze({ KeyA: 'left', KeyD: 'right', KeyW: 'jump', Space: 'jump', KeyS: 'down', KeyF: 'shoot', KeyX: 'shoot', KeyE: 'interact', KeyQ: 'sonar', KeyC: 'callWhistle', KeyV: 'callPulse', KeyB: 'callContact', KeyR: 'shadeRecord', KeyT: 'shadePlay' }),
  Object.freeze({ ArrowLeft: 'left', ArrowRight: 'right', ArrowUp: 'jump', ArrowDown: 'down', Enter: 'shoot', NumpadEnter: 'shoot', Slash: 'shoot', Numpad0: 'interact', NumpadDecimal: 'sonar', NumpadMultiply: 'callWhistle', NumpadAdd: 'callPulse', NumpadSubtract: 'callContact', NumpadDivide: 'shadeRecord', Numpad5: 'shadePlay' })
]);
/** Keys the game must stop the browser from acting on (scrolling, quick-find, activating buttons). */
export const PREVENT_DEFAULT_CODES = new Set(['Space', 'ArrowLeft', 'ArrowRight', 'ArrowUp', 'ArrowDown', 'Enter', 'NumpadEnter', 'Slash', 'Numpad0', 'NumpadDecimal', 'KeyC', 'NumpadMultiply', 'NumpadAdd', 'KeyB', 'NumpadSubtract']);
/** Printed key names, for menus and hints. */
export const CONTROL_HINTS = Object.freeze({
  solo: 'Arrows / A-D · Space / W: swim up · S: swim down · X: shoot · E: interact · Q: sonar · C: whistle · V: low pulse · B: contact call · R: record shade · T: play shade',
  players: ['Player 1: A / D move · W or Space: swim up · S: down · F: shoot · E: interact · Q: sonar · C: whistle · V: low pulse · R: record shade · T: play shade', 'Player 2: ← / → move · ↑: swim up · ↓: down · Enter: shoot · Num 0: interact · Num .: sonar · Num *: whistle · Num +: low pulse · Num −: contact call · Num /: record shade · Num 5: play shade']
});

const KEY_FALLBACK = { ArrowLeft: 'ArrowLeft', ArrowRight: 'ArrowRight', ArrowUp: 'ArrowUp', ArrowDown: 'ArrowDown', ' ': 'Space', Enter: 'Enter', '/': 'Slash', a: 'KeyA', A: 'KeyA', d: 'KeyD', D: 'KeyD', w: 'KeyW', W: 'KeyW', s: 'KeyS', S: 'KeyS', x: 'KeyX', X: 'KeyX', f: 'KeyF', F: 'KeyF', e: 'KeyE', E: 'KeyE', q: 'KeyQ', Q: 'KeyQ', c: 'KeyC', C: 'KeyC', v: 'KeyV', V: 'KeyV', b: 'KeyB', B: 'KeyB', '*': 'NumpadMultiply', '+': 'NumpadAdd', '-': 'NumpadSubtract' };
/** Physical key code for an event, with a fallback for synthetic events that only carry `key`. */
export const codeForEvent = event => event.code || (KEY_FALLBACK[event.key] ?? '');

/** The `{ slot, action }` pairs a key press means for the given number of players. */
export function resolveKey(code, playerCount = 1) {
  if (playerCount < 2) return Object.hasOwn(SOLO_KEYS, code) ? [{ slot: 0, action: SOLO_KEYS[code] }] : [];
  return COOP_KEYS.flatMap((map, slot) => (Object.hasOwn(map, code) ? [{ slot, action: map[code] }] : []));
}

/** A set of pressed controls. `linked` controllers are released together with this one (focus loss, pause). */
export function createInputController({ linked = [] } = {}) {
  const controls = Object.fromEntries(CONTROL_NAMES.map(name => [name, false]));
  const input = {
    isDown(action) { const key = CONTROL_ALIASES[action] ?? action; return Boolean(controls[key]); },
    setControl(action, pressed) { if (!Object.hasOwn(controls, action)) return false; controls[action] = Boolean(pressed); if (action === 'dropThrough') { controls.down = Boolean(pressed); controls.jump = Boolean(pressed); } return true; },
    releaseAll() { for (const action of Object.keys(controls)) controls[action] = false; for (const other of linked) other.releaseAll(); }
  };
  for (const name of CONTROL_NAMES) Object.defineProperty(input, name, { enumerable: true, get: () => controls[name], set: value => { controls[name] = Boolean(value); } });
  return input;
}

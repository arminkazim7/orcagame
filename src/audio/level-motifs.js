/**
 * Authored adaptive motifs for the 21 campaign puzzles.
 * The first Coral Coast motifs are hand-authored; later motifs use each
 * puzzle's required-device order and its realm's musical scale.
 */
import { PUZZLE_LEVELS } from '../worlds/puzzle-data.js';

const freezeMotif = motif => Object.freeze({
  ...motif,
  notes: Object.freeze(motif.notes.map(note => Object.freeze(note))),
  completion: Object.freeze(motif.completion)
});

const CAMPAIGN_SCALES = Object.freeze([
  [523.25, 587.33, 659.25, 783.99, 880, 1046.5],
  [493.88, 587.33, 659.25, 739.99, 880, 987.77],
  [440, 523.25, 587.33, 659.25, 783.99, 880],
  [392, 493.88, 587.33, 659.25, 783.99, 987.77],
  [523.25, 622.25, 698.46, 783.99, 932.33, 1046.5],
  [392, 466.16, 587.33, 698.46, 783.99, 932.33],
  [440, 493.88, 587.33, 659.25, 880, 987.77]
]);

function composeMotif(level, puzzle) {
  const scale = CAMPAIGN_SCALES[Math.floor((level - 1) / 3)];
  const required = Array.isArray(puzzle.required) ? puzzle.required : [];
  const notes = required.slice(0, 16).map((target, index) => ({
    deviceId: target.deviceId,
    value: target.value,
    frequency: Number((scale[index % scale.length] * (index >= scale.length ? 2 : 1)).toFixed(2))
  }));
  return freezeMotif({
    puzzleId: puzzle.id,
    label: `Level ${level} motif`,
    bpm: 104 + ((level - 1) % 3) * 4 + Math.floor((level - 1) / 3) * 2,
    notes,
    completion: notes.slice(0, 4).map(note => note.frequency)
  });
}

const CORAL_MOTIFS = {
  1: freezeMotif({
    puzzleId: 'living-reef', label: 'Level 1 motif', bpm: 112,
    notes: [
      { deviceId: 'outer-bud', value: true, frequency: 523.25 },
      { deviceId: 'bubble-vent', value: true, frequency: 659.25 },
      { deviceId: 'shell-organism', value: true, frequency: 783.99 },
      { deviceId: 'nursery-bud', value: true, frequency: 659.25 },
      { deviceId: 'reef-anemone', value: true, frequency: 880 },
      { deviceId: 'gate-bud', value: true, frequency: 1046.5 }
    ],
    completion: [523.25, 659.25, 783.99, 1046.5]
  }),
  2: freezeMotif({
    puzzleId: 'anemone-gardens', label: 'Level 2 motif', bpm: 116,
    notes: [
      { deviceId: 'blue-anemone', value: true, frequency: 587.33 },
      { deviceId: 'crosscurrent-anemone', value: true, frequency: 698.46 },
      { deviceId: 'hollow-anemone', value: true, frequency: 880 },
      { deviceId: 'garden-shell-weight', value: 2, frequency: 698.46 },
      { deviceId: 'shell-plate', value: true, frequency: 783.99 },
      { deviceId: 'garden-lantern', value: true, frequency: 1174.66 }
    ],
    completion: [587.33, 698.46, 880, 1174.66]
  }),
  3: freezeMotif({
    puzzleId: 'heart-of-the-reef', label: 'Level 3 motif', bpm: 108,
    notes: [
      { deviceId: 'tide-heart', value: true, frequency: 523.25 },
      { deviceId: 'glow-heart', value: true, frequency: 659.25 },
      { deviceId: 'deep-echo-shell', value: true, frequency: 783.99 },
      { deviceId: 'root-heart', value: true, frequency: 1046.5 }
    ],
    completion: [523.25, 659.25, 783.99, 1046.5]
  })
};

export const LEVEL_MOTIFS = Object.freeze(Object.fromEntries(
  Object.entries(PUZZLE_LEVELS).map(([key, puzzle]) => {
    const level = Number(key);
    return [level, CORAL_MOTIFS[level] ?? composeMotif(level, puzzle)];
  })
));

export function getLevelMotif(level) {
  return LEVEL_MOTIFS[level] ?? null;
}

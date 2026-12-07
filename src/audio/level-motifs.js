/**
 * Authored Coral Coast adaptive motifs. A solved device permanently adds its
 * note to the repeating eight-step phrase; no motif progress is saved because
 * it is reconstructed from the puzzle's existing device snapshot.
 */
export const LEVEL_MOTIFS = Object.freeze({
  1: Object.freeze({
    puzzleId: 'living-reef',
    bpm: 112,
    notes: Object.freeze([
      Object.freeze({ deviceId: 'outer-bud', frequency: 523.25 }),
      Object.freeze({ deviceId: 'bubble-vent', frequency: 659.25 }),
      Object.freeze({ deviceId: 'shell-organism', frequency: 783.99 }),
      Object.freeze({ deviceId: 'nursery-bud', frequency: 659.25 }),
      Object.freeze({ deviceId: 'reef-anemone', frequency: 880 }),
      Object.freeze({ deviceId: 'gate-bud', frequency: 1046.5 })
    ]),
    completion: Object.freeze([523.25, 659.25, 783.99, 1046.5])
  }),
  2: Object.freeze({
    puzzleId: 'anemone-gardens',
    bpm: 116,
    notes: Object.freeze([
      Object.freeze({ deviceId: 'blue-anemone', frequency: 587.33 }),
      Object.freeze({ deviceId: 'crosscurrent-anemone', frequency: 698.46 }),
      Object.freeze({ deviceId: 'hollow-anemone', frequency: 880 }),
      Object.freeze({ deviceId: 'garden-shell-weight', value: 2, frequency: 698.46 }),
      Object.freeze({ deviceId: 'shell-plate', frequency: 783.99 }),
      Object.freeze({ deviceId: 'garden-lantern', frequency: 1174.66 })
    ]),
    completion: Object.freeze([587.33, 698.46, 880, 1174.66])
  }),
  3: Object.freeze({
    puzzleId: 'heart-of-the-reef',
    bpm: 108,
    notes: Object.freeze([
      Object.freeze({ deviceId: 'tide-heart', frequency: 523.25 }),
      Object.freeze({ deviceId: 'glow-heart', frequency: 659.25 }),
      Object.freeze({ deviceId: 'deep-echo-shell', frequency: 783.99 }),
      Object.freeze({ deviceId: 'root-heart', frequency: 1046.5 })
    ]),
    completion: Object.freeze([523.25, 659.25, 783.99, 1046.5])
  })
});

export function getLevelMotif(level) {
  return LEVEL_MOTIFS[level] ?? null;
}

import test from 'node:test';
import assert from 'node:assert/strict';
import { AudioManager, audioTrackIds, audioSoundIds } from '../../src/audio/AudioManager.js';
import { LEVEL_MOTIFS, BONUS_MOTIFS } from '../../src/audio/level-motifs.js';
import { PUZZLE_LEVELS, BONUS_PUZZLE_LEVELS } from '../../src/worlds/puzzle-data.js';

class FakeParam {
  constructor() { this.value = 0; this.events = []; }
  setValueAtTime(value, time) { this.value = value; this.events.push(['set', value, time]); }
  exponentialRampToValueAtTime(value, time) { this.value = value; this.events.push(['ramp', value, time]); }
  setTargetAtTime(value, time, constant) { this.value = value; this.events.push(['target', value, time, constant]); }
}
class FakeNode {
  constructor() { this.gain = new FakeParam(); this.frequency = new FakeParam(); this.pan = new FakeParam(); this.connections = []; this.type = ''; }
  connect(node) { this.connections.push(node); }
  disconnect() { this.disconnected = true; }
  start(time) { this.startedAt = time; }
  stop(time) { this.stoppedAt = time; }
}
class FakeAudioContext {
  constructor() { this.state = 'suspended'; this.currentTime = 1; this.destination = {}; this.nodes = []; }
  createGain() { const n = new FakeNode(); this.nodes.push(n); return n; }
  createOscillator() { const n = new FakeNode(); this.nodes.push(n); return n; }
  createStereoPanner() { const n = new FakeNode(); this.nodes.push(n); return n; }
  async resume() { this.state = 'running'; }
  async suspend() { this.state = 'suspended'; }
  async close() { this.state = 'closed'; }
}

function makeAudio(options = {}) { return new AudioManager({ AudioContext: FakeAudioContext, ...options }); }

test('exports seven campaign boss themes and seven distinct guardian echo themes',()=>{
  assert.ok(audioTrackIds.includes('gameplay'));
  for(let i=1;i<=7;i++){assert.ok(audioTrackIds.includes(`boss-${i}`));assert.ok(audioTrackIds.includes(`echo-${i}`));}
  assert.equal(new Set(audioTrackIds).size,audioTrackIds.length);
});

test('retains a music request until browser audio is unlocked', async () => {
  const audio = makeAudio();
  audio.playMusic();
  assert.equal(audio.pendingTrack, 'gameplay');
  await audio.unlockAudio();
  assert.equal(audio.pendingTrack, null);
  assert.equal(audio.currentTrack, 'gameplay');
  assert.ok(audio.scheduler);
  await audio.dispose();
});

test('each of the seven campaign boss tracks replaces the previous scheduler', async () => {
  const audio = makeAudio();
  await audio.unlockAudio();
  const openingNotes = [];
  const bossIds = ['coral-warden', 'ruin-colossus', 'abyss-emperor', 'kelp-guardian', 'ice-leviathan', 'hadal-sovereign', 'frost-jotunn'];
  for (let i = 1; i <= 7; i += 1) {
    const oldScheduler = audio.scheduler;
    const previousNodeCount = audio.context.nodes.length;
    audio.playBossMusic(bossIds[i - 1]);
    assert.equal(audio.currentTrack, `boss-${i}`);
    assert.ok(audio.scheduler);
    if (oldScheduler !== null) assert.notEqual(audio.scheduler, oldScheduler);
    const newOscillators = audio.context.nodes.slice(previousNodeCount).filter(node => node.frequency.value > 0);
    openingNotes.push(newOscillators[0]?.frequency.value);
  }
  assert.equal(new Set(openingNotes).size, 7, 'boss themes must have distinct opening notes');
  await audio.dispose();
});

test('campaign boss IDs select their matching distinct music tracks', async () => {
  const audio = makeAudio();
  await audio.unlockAudio();
  const ids = ['coral-warden','ruin-colossus','abyss-emperor','kelp-guardian','ice-leviathan','hadal-sovereign','frost-jotunn'];
  for (let i = 0; i < ids.length; i += 1) {
    audio.playBossMusic(ids[i]);
    assert.equal(audio.currentTrack, `boss-${i + 1}`, ids[i]);
  }
  const echoes=['coral-warden-ascendant','ruin-colossus-echo','abyss-emperor-void','kelp-guardian-thorn','ice-leviathan-whiteout','hadal-sovereign-pressure','frost-jotunn-ragnarok'];
  for(let i=0;i<echoes.length;i++){audio.playBossMusic(echoes[i]);assert.equal(audio.currentTrack,`echo-${i+1}`);}
  for(let i=1;i<=7;i++){audio.playBonusMusic(i);assert.equal(audio.currentTrack,`echo-${i}`);}
  assert.throws(()=>audio.playBonusMusic(0),/Unknown bonus music stage/);
  assert.throws(() => audio.playBossMusic('unknown-boss'), /Unknown boss ID/);
  assert.throws(() => audio.playBossMusic(1), /Unknown boss ID/);
  await audio.dispose();
});

test('music and sound settings are independent', async () => {
  const audio = makeAudio(); await audio.unlockAudio(); audio.playMusic(); audio.setMusicEnabled(false);
  assert.equal(audio.musicEnabled, false); assert.equal(audio.scheduler, null); assert.equal(audio.soundEnabled, true);
  assert.equal(audio.playSound('jump'), true);
  assert.equal(audio.playSound('currentSurf'), true, 'current surfing cue is available while sound is enabled');
  audio.setSoundEnabled(false);
  assert.equal(audio.playSound('jump'), false);
  assert.equal(audio.playSound('currentSurf'), false, 'current surfing cue respects the sound mute setting');
  audio.setMusicEnabled(true); assert.equal(audio.currentTrack, 'gameplay'); await audio.dispose();
});

test('orca calls are synthesized, spatially panned and respect audio lock and mute', async () => {
  const audio = makeAudio();
  assert.equal(audio.playCall('whistle'), false, 'calls are not queued before audio unlock');
  await audio.unlockAudio();
  assert.equal(audio.playCall('whistle', { pan: -0.75, pitch: 1.1 }), true);
  const panner = audio.context.nodes.find(node => node.pan?.events?.length);
  assert.ok(panner, 'the call uses a stereo panner');
  assert.equal(panner.pan.value, -0.75);
  assert.ok(audio.context.nodes.some(node => node.frequency?.value > 0),
    'the whistle is synthesized with oscillator tones');
  assert.ok(audio.context.nodes.some(node => Math.abs(node.frequency?.value - 1174.66 * 1.1) < 0.01),
    'the authored third whistle note (D6) has a defined frequency');
  assert.equal(audio.playCall('pulse'), true);
  assert.equal(audio.playCall('contact'), true);
  assert.equal(audio.playCall('unknown'), false);
  audio.setSoundEnabled(false);
  assert.equal(audio.playCall('whistle'), false, 'call audio respects the sound setting');
  await audio.dispose();
});

test('sonar returns produce short panned ticks and respect mute and audio lock', async () => {
  const audio = makeAudio();
  assert.equal(audio.playSonarPing({ pan: -1 }), false, 'sonar ticks are not queued before audio unlock');
  await audio.unlockAudio();
  assert.equal(audio.playSonarPing({ pan: 0.8, intensity: 0.7, delay: 0.08 }), true);
  const panner = audio.context.nodes.find(node => node.pan?.events?.length);
  assert.ok(panner, 'the sonar return uses a stereo panner');
  assert.equal(panner.pan.value, 0.8);
  assert.ok(audio.context.nodes.some(node => node.frequency?.value >= 920),
    'the sonar tick is synthesized');
  assert.equal(audio.playSonarPing({ pan: 8, intensity: 9, delay: 9 }), true,
    'out-of-range pan, intensity and delay values are safely clamped');
  audio.setSoundEnabled(false);
  assert.equal(audio.playSonarPing(), false);
  await audio.dispose();
});

test('all required effect identifiers are recognized', async () => {
  const audio = makeAudio(); await audio.unlockAudio();
  for (const id of audioSoundIds) assert.equal(audio.playSound(id), true, id);
  assert.equal(audio.playSound('not-a-real-effect'), false); assert.equal(audio.playVictoryFanfare(), true);
  await audio.dispose();
});

test('pause stops scheduling and resume restores the selected track', async () => {
  const audio = makeAudio(); await audio.unlockAudio(); audio.playBossMusic('kelp-guardian-thorn');
  await audio.pauseAudio(); assert.equal(audio.paused, true); assert.equal(audio.scheduler, null);
  await audio.resumeAudio(); assert.equal(audio.paused, false); assert.equal(audio.currentTrack, 'echo-4'); assert.ok(audio.scheduler);
  await audio.dispose();
});

test('stopping music clears active and pending playback', async () => {
  const audio = makeAudio(); audio.playBossMusic('ruin-colossus'); audio.stopMusic();
  assert.equal(audio.currentTrack, null); assert.equal(audio.pendingTrack, null); assert.equal(audio.scheduler, null);
  await audio.dispose();
});

test('all boss bass lines stay in the bass register', async () => {
  const bossIds = ['coral-warden', 'ruin-colossus', 'abyss-emperor', 'kelp-guardian', 'ice-leviathan', 'hadal-sovereign', 'frost-jotunn'];
  const playPhrase = async audio => {
    for (let i = 0; i < 12; i += 1) { audio.context.currentTime += 0.25; await new Promise(resolve => setTimeout(resolve, 30)); }
  };
  for (const bossId of bossIds) {
    const audio = makeAudio();
    try {
      await audio.unlockAudio(); audio.playBossMusic(bossId); await playPhrase(audio);
      const bassOscillators = audio.context.nodes.filter(node => node.type === 'triangle' && node.frequency.value > 0);
      assert.ok(bassOscillators.length > 0, `${bossId} schedules bass notes`);
      assert.ok(bassOscillators.every(node => node.frequency.value <= 220), `${bossId} bass notes should not occupy the mid-range`);
      if (bossId === 'ice-leviathan') {
        const frequencies = audio.context.nodes.filter(node => node.frequency.value > 0).map(node => node.frequency.value);
        assert.ok(frequencies.includes(698.46), 'boss-5 phrase schedules F5');
      }
    } finally { await audio.dispose(); }
  }
});

test('adaptive Coral Coast motifs add solved-device notes and resolve once', async () => {
  const audio = makeAudio();
  await audio.unlockAudio();
  assert.equal(audio.setLevelMotif(1, ['outer-bud', 'not-authored']), true);
  assert.deepEqual([...audio.levelMotif.solved], ['outer-bud']);
  audio.playMusic();
  assert.ok(audio.context.nodes.some(node => node.frequency.value === 523.25),
    'the first solved coral bud contributes its authored motif note');
  audio.setLevelMotif(1, ['outer-bud', 'bubble-vent']);
  assert.deepEqual([...audio.levelMotif.solved], ['outer-bud', 'bubble-vent']);
  assert.equal(audio.completeLevelMotif(), true);
  assert.equal(audio.levelMotif.completed, true);
  const noteCount = audio.context.nodes.filter(node => node.frequency.value === 1046.5).length;
  assert.ok(noteCount >= 1, 'puzzle completion schedules the authored cadence');
  assert.equal(audio.completeLevelMotif(), false, 'completion cadence is one-shot');
  assert.equal(audio.setLevelMotif(99, []), false, 'unsupported levels do not create a motif');
  await audio.dispose();
});

test('adaptive motif progress is rebuilt after restore and completion waits for audio unlock', async () => {
  const audio = makeAudio();
  audio.setLevelMotif(2, ['blue-anemone']);
  assert.equal(audio.completeLevelMotif(), false, 'locked audio defers the cadence');
  assert.equal(audio.levelMotif.pendingCompletion, true);
  await audio.unlockAudio();
  assert.equal(audio.levelMotif.completed, true, 'unlock plays the pending completion cadence');
  audio.setLevelMotif(3, ['tide-heart', 'root-heart']);
  assert.deepEqual([...audio.levelMotif.solved], ['tide-heart', 'root-heart']);
  await audio.dispose();
});

test('adaptive motif completion waits through mute and pause without duplicating playback', async () => {
  const audio = makeAudio();
  await audio.unlockAudio();
  audio.playMusic();
  audio.setLevelMotif(1, ['outer-bud']);
  audio.setMusicEnabled(false);
  assert.equal(audio.completeLevelMotif(), false);
  assert.equal(audio.levelMotif.pendingCompletion, true);
  audio.setMusicEnabled(true);
  assert.equal(audio.levelMotif.completed, true, 'unmuting resolves the pending cadence');

  audio.setLevelMotif(2, ['blue-anemone']);
  await audio.pauseAudio();
  assert.equal(audio.completeLevelMotif(), false);
  assert.equal(audio.levelMotif.pendingCompletion, true);
  await audio.resumeAudio();
  assert.equal(audio.levelMotif.completed, true, 'resuming resolves the pending cadence');
  await audio.dispose();
});

test('all 21 campaign levels have bounded motifs matching their required puzzle targets', () => {
  assert.deepEqual(Object.keys(LEVEL_MOTIFS).map(Number).sort((a, b) => a - b),
    Array.from({ length: 21 }, (_, index) => index + 1));
  for (const [levelKey, motif] of Object.entries(LEVEL_MOTIFS)) {
    const level = Number(levelKey);
    const puzzle = PUZZLE_LEVELS[level];
    assert.equal(motif.puzzleId, puzzle.id, `level ${level} puzzle binding`);
    assert.ok(motif.notes.length > 0 && motif.notes.length <= 16, `level ${level} note bound`);
    assert.equal(motif.notes.length, puzzle.required.length, `level ${level} required-device coverage`);
    for (const note of motif.notes) {
      const target = puzzle.required.find(entry => entry.deviceId === note.deviceId);
      assert.ok(target, `level ${level} note references required device ${note.deviceId}`);
      assert.equal(note.value, target.value, `level ${level} note target for ${note.deviceId}`);
      assert.ok(Number.isFinite(note.frequency) && note.frequency >= 300 && note.frequency <= 2200);
    }
    assert.ok(motif.completion.length > 0 && motif.completion.length <= 4);
  }
});


test('seven Echo adaptive motifs map to each bonus puzzle with bounded note and cadence data', () => {
  assert.deepEqual(Object.keys(BONUS_MOTIFS).map(Number).sort((a, b) => a - b),
    Array.from({ length: 7 }, (_, index) => index + 1));
  for (const [indexKey, motif] of Object.entries(BONUS_MOTIFS)) {
    assert.match(motif.label, /^Echo [1-7] remix$/);
    assert.ok(motif.notes.length > 0 && motif.notes.length <= 16);
    assert.equal(motif.notes.length, BONUS_PUZZLE_LEVELS[Number(indexKey)].required.length);
    assert.equal(motif.puzzleId, BONUS_PUZZLE_LEVELS[Number(indexKey)].id);
    assert.ok(motif.completion.length > 0 && motif.completion.length <= 4);
    for (const note of motif.notes) {
      const target = BONUS_PUZZLE_LEVELS[Number(indexKey)].required.find(entry => entry.deviceId === note.deviceId);
      assert.ok(target, `Echo ${indexKey} references a required device`);
      assert.equal(note.value, target.value);
    }
    for (const note of motif.notes) {
      assert.ok(typeof note.deviceId === 'string' && note.deviceId.length > 0);
      assert.ok(Number.isFinite(note.frequency) && note.frequency >= 300 && note.frequency <= 2200);
    }
  }
});

test('adaptive Echo notes are scheduled over their matching bonus music track', async () => {
  const audio = makeAudio();
  await audio.unlockAudio();
  audio.setLevelMotif('echo-1', [BONUS_MOTIFS[1].notes[0].deviceId]);
  audio.playBonusMusic(1);
  const note = BONUS_MOTIFS[1].notes[0];
  assert.ok(audio.context.nodes.some(node => node.frequency.value === note.frequency),
    'the solved Echo device contributes its motif note');
  assert.equal(audio.currentTrack, 'echo-1');
  await audio.dispose();
});


test('adaptive motifs schedule notes beyond the original eight-step phrase', async () => {
  const [levelKey, motif] = Object.entries(LEVEL_MOTIFS).find(([, item]) => item.notes.length > 8) ?? [];
  assert.ok(motif, 'at least one campaign puzzle has more than eight required devices');
  const note = motif.notes[8];
  const audio = makeAudio();
  try {
    await audio.unlockAudio();
    audio.setLevelMotif(Number(levelKey), [note.deviceId]);
    audio.playMusic();
    for (let step = 0; step < 8; step += 1) {
      audio.context.currentTime += 0.3;
      await new Promise(resolve => setTimeout(resolve, 30));
    }
    assert.ok(audio.context.nodes.some(node => node.frequency.value === note.frequency),
      'the ninth required-device note is scheduled instead of being skipped');
  } finally {
    await audio.dispose();
  }
});

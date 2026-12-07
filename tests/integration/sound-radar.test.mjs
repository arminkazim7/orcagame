import test from 'node:test';
import assert from 'node:assert/strict';
import { createGameRuntime } from '../../src/main.js';

class FakeParam {
  constructor() { this.value = 0; this.events = []; }
  setValueAtTime(value, time) { this.value = value; this.events.push(['set', value, time]); }
  setTargetAtTime(value, time, constant) { this.value = value; this.events.push(['target', value, time, constant]); }
  exponentialRampToValueAtTime(value, time) { this.value = value; this.events.push(['ramp', value, time]); }
}

class FakeNode {
  constructor() {
    this.gain = new FakeParam();
    this.frequency = new FakeParam();
    this.pan = new FakeParam();
    this.connections = [];
  }
  connect(node) { this.connections.push(node); }
  disconnect() { this.disconnected = true; }
  start(time) { this.startedAt = time; }
  stop(time) { this.stoppedAt = time; }
}

class FakeAudioContext {
  constructor() {
    this.state = 'suspended';
    this.currentTime = 1;
    this.destination = {};
    this.nodes = [];
  }
  createGain() { const node = new FakeNode(); this.nodes.push(node); return node; }
  createOscillator() { const node = new FakeNode(); this.nodes.push(node); return node; }
  createStereoPanner() { const node = new FakeNode(); this.nodes.push(node); return node; }
  async resume() { this.state = 'running'; }
  async suspend() { this.state = 'suspended'; }
  async close() { this.state = 'closed'; }
}

function makeRoot() {
  const caption = { hidden: true, textContent: '' };
  return {
    innerHTML: '',
    caption,
    replaceChildren() { this.innerHTML = ''; },
    querySelector(selector) { return selector === '[data-sonar-caption]' ? caption : null; },
    addEventListener() {},
    removeEventListener() {}
  };
}

test('Sound Radar audio and sonar captions remain independently configurable in the integrated runtime', async () => {
  const previousAudioContext = globalThis.AudioContext;
  globalThis.AudioContext = FakeAudioContext;
  const game = createGameRuntime({ uiRoot: makeRoot() });
  const captions = [];
  game.ui.showSonarCaption = (event, player) => { captions.push({ event, player }); return true; };

  const panners = () => game.audio.context.nodes.filter(node => node.pan?.events?.length);
  const target = (x, overrides = {}) => game.events.emit('puzzle.sonarTarget', {
    puzzleId: 'sound-radar-integration',
    x, y: 240, originX: 100, originY: 240, range: 500, intensity: 0.8, source: 'device',
    ...overrides
  });

  try {
    assert.equal(await game.unlockAudio(), true);
    target(600);
    assert.equal(panners().length, 1, 'a revealed target produces one spatial audio return');
    assert.equal(panners()[0].pan.value, 1, 'right-side target pans fully right at the range boundary');
    assert.equal(captions.length, 1, 'the same target is announced in captions');

    target(100);
    assert.equal(panners().length, 2, 'a target on the scan origin still produces one return');
    assert.equal(panners()[1].pan.value, 0, 'a target directly ahead remains centred');

    game.state.settings.soundRadarEnabled = false;
    target(-400);
    assert.equal(panners().length, 2, 'turning Sound Radar off suppresses positional audio');
    assert.equal(captions.length, 2, 'captions remain available when Sound Radar is off');

    game.state.settings.soundRadarEnabled = true;
    game.state.settings.sonarCaptionsEnabled = false;
    target(-400);
    assert.equal(panners().length, 3, 'turning captions off does not disable positional audio');
    assert.equal(panners()[2].pan.value, -1, 'left-side target pans fully left at the range boundary');
    assert.equal(captions.length, 2, 'disabled captions do not announce targets');

    game.state.settings.sonarCaptionsEnabled = true;
    game.audio.setSoundEnabled(false);
    target(350);
    assert.equal(panners().length, 3, 'muting sound effects suppresses sonar audio');
    assert.equal(captions.length, 3, 'captions remain available when sound effects are muted');
  } finally {
    game.dispose();
    if (previousAudioContext === undefined) delete globalThis.AudioContext;
    else globalThis.AudioContext = previousAudioContext;
  }
});

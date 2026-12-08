import test from 'node:test';
import assert from 'node:assert/strict';
import { NornsShadeSystem, SHADE_MAX_SAMPLES } from '../../src/worlds/NornsShadeSystem.js';

const swimmer = (x, y = 100) => ({ x, y, width: 48, height: 36 });

test('Norn shade records a bounded deterministic trace and interpolates its playback actor', () => {
  const shade = new NornsShadeSystem({ allowedDeviceIds: ['memory-switch'] });
  assert.equal(shade.startRecording(swimmer(10)), true);
  for (let index = 1; index <= 20; index += 1) shade.record(0.05, swimmer(10 + index * 5));
  assert.equal(shade.stopRecording(), true);
  assert.equal(shade.startPlayback(), true);
  const midpoint = shade.update(0.5);
  assert.equal(midpoint.shade, true);
  assert.equal(midpoint.alive, true);
  assert.ok(midpoint.x > 10 && midpoint.x < 110);
  let actor;
  for (let index = 0; index < 5; index += 1) actor = shade.update(0.1);
  assert.equal(actor.x, 110);
  assert.equal(shade.isPlaying, false);
  assert.ok(shade.frames.length <= SHADE_MAX_SAMPLES);
});

test('shade replay invokes only explicitly allowlisted recorded interactions once', () => {
  const shade = new NornsShadeSystem({ allowedDeviceIds: ['memory-switch'] });
  shade.startRecording(swimmer(0));
  shade.record(0.05, swimmer(20), 'memory-switch');
  shade.record(0.05, swimmer(40), 'boss-core');
  shade.record(0.05, swimmer(60));
  shade.stopRecording();
  shade.startPlayback();
  const interactions = [];
  shade.update(0.1, id => interactions.push(id));
  shade.update(0.1, id => interactions.push(id));
  assert.deepEqual(interactions, ['memory-switch']);
});

test('shade traces validate allowlists, sample bounds and monotonic timestamps before restore', () => {
  const shade = new NornsShadeSystem({ allowedDeviceIds: ['memory-switch'] });
  shade.startRecording(swimmer(0));
  shade.record(0.05, swimmer(20), 'memory-switch');
  shade.record(0.05, swimmer(40));
  shade.stopRecording();
  const snapshot = shade.serialize();
  const restored = new NornsShadeSystem({ allowedDeviceIds: ['memory-switch'] });
  assert.equal(restored.restore(snapshot), true);
  assert.equal(restored.startPlayback(), true);
  assert.throws(() => restored.validateSnapshot({ ...snapshot, frames: [
    snapshot.frames[0], { ...snapshot.frames[1], interactDeviceId: 'boss-core' }
  ] }), /Norn shade frame/);
  assert.throws(() => restored.validateSnapshot({ ...snapshot, frames: [
    snapshot.frames[0], { ...snapshot.frames[1], t: snapshot.frames[0].t }
  ] }), /Norn shade frame/);
  assert.throws(() => restored.validateSnapshot({ ...snapshot, frames: Array(200).fill(snapshot.frames[0]) }), /Invalid Norn shade trace/);
});

test('shade playback can be cleared without leaving a stale ghost actor', () => {
  const shade = new NornsShadeSystem({ allowedDeviceIds: [] });
  shade.startRecording(swimmer(0));
  shade.record(0.05, swimmer(30));
  shade.stopRecording();
  shade.startPlayback();
  shade.update(0.025);
  shade.clear();
  assert.equal(shade.actor, null);
  assert.equal(shade.isPlaying, false);
  assert.equal(shade.hasTrace, false);
});

test('reconfiguring a shade for another level clears the old trace and interaction allowlist', () => {
  const shade = new NornsShadeSystem({ allowedDeviceIds: ['memory-switch'] });
  shade.startRecording(swimmer(0));
  shade.record(0.05, swimmer(20), 'memory-switch');
  shade.stopRecording();
  assert.equal(shade.hasTrace, true);
  shade.configure(['new-memory-sigil']);
  assert.equal(shade.hasTrace, false);
  assert.equal(shade.actor, null);
  assert.equal(shade.allowedDeviceIds.has('memory-switch'), false);
  assert.equal(shade.allowedDeviceIds.has('new-memory-sigil'), true);
});


test('recording stops at eight seconds and never exceeds the 160-sample or 24-interaction limits', () => {
  const shade = new NornsShadeSystem({ allowedDeviceIds: ['memory-switch'] });
  shade.startRecording(swimmer(0));
  for (let frame = 0; frame < 100; frame += 1) shade.record(0.1, swimmer(frame), 'memory-switch');
  assert.equal(shade.isRecording, false, 'the eight-second cap stops recording automatically');
  assert.equal(shade.recordedMs, 8000);
  assert.ok(shade.frames.length <= SHADE_MAX_SAMPLES);
  assert.equal(shade.frames.filter(frame => frame.interactDeviceId != null).length, 24);
});

test('starting a replacement recording clears the previous trace and playback actor', () => {
  const shade = new NornsShadeSystem();
  shade.startRecording(swimmer(0));
  shade.record(0.05, swimmer(20));
  shade.stopRecording();
  shade.startPlayback();
  assert.ok(shade.actor);
  assert.equal(shade.startRecording(swimmer(200)), true);
  assert.equal(shade.hasTrace, false, 'the previous completed trace is replaced immediately');
  assert.equal(shade.actor, null, 'the old shade disappears when a new recording begins');
  assert.equal(shade.isRecording, true);
});

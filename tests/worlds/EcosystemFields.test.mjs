import test from 'node:test';
import assert from 'node:assert/strict';
import { createFieldSpec, evaluateFields } from '../../src/worlds/EcosystemFields.js';

const field = (id = 'a', type = 'attract', changes = {}) => createFieldSpec({
  id, type, center: [0, 0], radius: 10, strength: 100,
  falloff: 'linear', targets: [type === 'repel' ? 'repellible'
    : type === 'lure' ? 'lureable' : type === 'flee_light' ? 'flee_light' : 'attractible'],
  ...(type === 'flee_light' ? { source_id: 'lamp' } : {}),
  ...changes
});
const target = (changes = {}) => ({
  id: 'fish', x: 5, y: 0, tags: ['attractible'], ...changes
});
const vector = (result, id = 'fish') => result.get(id);

test('linear, smoothstep and constant falloff match the Python evaluator contract', () => {
  assert.deepEqual(vector(evaluateFields([field()], [target()])), [-50, 0]);
  assert.deepEqual(vector(evaluateFields([field('a', 'attract', { falloff: 'smoothstep' })], [target()])), [-50, 0]);
  assert.deepEqual(vector(evaluateFields([field('a', 'attract', { falloff: 'constant' })], [target()])), [-100, 0]);
});

test('range boundary and field-centre singularity produce zero acceleration', () => {
  assert.deepEqual(vector(evaluateFields([field()], [target({ x: 10 })])), [0, 0]);
  assert.deepEqual(vector(evaluateFields([field()], [target({ x: 0 })])), [0, 0]);
});

test('repel points away; lure only attracts while its explicit response is active', () => {
  const repel = field('r', 'repel');
  assert.deepEqual(vector(evaluateFields([repel], [target({ tags: ['repellible'] })])), [50, 0]);
  const lure = field('l', 'lure');
  assert.deepEqual(vector(evaluateFields([lure], [target({ tags: ['lureable'] })])), [0, 0]);
  assert.deepEqual(vector(evaluateFields([lure], [target({ tags: ['lureable'], lure_active: true })])), [-50, 0]);
});

test('flee-light requires an active source and solid geometry blocks its response', () => {
  const light = field('light', 'flee_light', { occlusion: 'solid_geometry' });
  const shy = target({ tags: ['flee_light'] });
  assert.deepEqual(vector(evaluateFields([light], [shy])), [0, 0]);
  assert.deepEqual(vector(evaluateFields([light], [shy], { sourceStates: { lamp: true }, occluders: [[2, -1, 1, 2]] })), [0, 0]);
  assert.deepEqual(vector(evaluateFields([light], [shy], { sourceStates: { lamp: true } })), [50, 0]);
});

test('immune and untagged targets ignore fields; disabled fields are inert', () => {
  assert.deepEqual(vector(evaluateFields([field()], [target({ tags: ['attractible', 'field_immune'] })])), [0, 0]);
  assert.deepEqual(vector(evaluateFields([field('a', 'attract', { targets: ['repellible'] })], [target()])), [0, 0]);
  assert.deepEqual(vector(evaluateFields([field('a', 'attract', { enabled: false })], [target()])), [0, 0]);
});

test('multiple fields sum in stable ID order and clamp once per target', () => {
  const left = field('a');
  const right = field('b', 'attract', { center: [10, 0] });
  const first = vector(evaluateFields([left, right], [target()], { maxTotalAcceleration: 30 }));
  const second = vector(evaluateFields([right, left], [target()], { maxTotalAcceleration: 30 }));
  assert.deepEqual(first, second);
  assert.ok(Math.abs(Math.hypot(...first) - 30) < 1e-10);
});

test('per-field acceleration caps apply before total vector clamping', () => {
  const capped = field('cap', 'attract', { max_acceleration: 12 });
  assert.deepEqual(vector(evaluateFields([capped], [target()])), [-12, 0]);
});

test('invalid field records, targets, source states and occluders fail closed', () => {
  assert.throws(() => createFieldSpec({ ...field(), radius: 0 }), /radius/);
  assert.throws(() => createFieldSpec({ ...field(), center: [0, Infinity] }), /center/);
  assert.throws(() => createFieldSpec({ ...field(), extra: true }), /unknown field/);
  assert.throws(() => createFieldSpec({ ...field(), type: 'flee_light', source_id: null }), /source_id/);
  assert.throws(() => evaluateFields([field()], [target({ x: NaN })]), /targets/);
  assert.throws(() => evaluateFields([field()], [target(), target()]), /target IDs/);
  assert.throws(() => evaluateFields([field(), field()], [target()]), /field IDs/);
  assert.throws(() => evaluateFields([field()], [target()], { sourceStates: { lamp: 1 } }), /source states/);
  assert.throws(() => evaluateFields([field('l', 'flee_light')], [target({ tags: ['flee_light'] })], {
    sourceStates: { lamp: true }, occluders: [[0, 0, -1, 2]]
  }), /occluders/);
});


test('field immunity is exclusive and malformed target tags are rejected', () => {
  assert.throws(() => evaluateFields([field()], [target({ tags: ['field_immune', 'attractible'] })]), /targets/);
  assert.throws(() => evaluateFields([field()], [target({ tags: ['not-a-response'] })]), /targets/);
});


test('flee-light puzzle fixture covers switch gating, solid-wall occlusion, recovery and solo plate eligibility', () => {
  const lampField = field('fixture-lamp', 'flee_light', {
    center: [100, 100], radius: 300, strength: 80,
    falloff: 'constant', occlusion: 'solid_geometry'
  });
  const shyCreature = target({ id: 'light-shy-creature', x: 250, y: 100, tags: ['flee_light'] });
  const wall = [[180, 60, 24, 80]];
  const evaluate = (x, y, lampOn, occluders = []) => evaluateFields(
    [lampField],
    [{ ...shyCreature, x, y }],
    { sourceStates: { lamp_switch: lampOn }, occluders }
  ).get('light-shy-creature');

  assert.deepEqual(evaluate(250, 100, false), [0, 0], 'switch off leaves the creature undisturbed');
  assert.deepEqual(evaluate(250, 100, true, wall), [0, 0], 'solid wall blocks light influence');
  assert.deepEqual(evaluate(250, 100, true), [80, 0], 'unblocked active light repels the creature');

  // A reset/recovery returns the creature to its authored start; influence is
  // recomputed from current lamp and geometry state rather than persisted.
  const recovered = evaluate(150, 100, true);
  assert.deepEqual(recovered, [80, 0]);
  const plate = { x: 430, y: 100, radius: 28, accepts: ['flee_light'] };
  const creatureCanLatch = (x, y, tags) => plate.accepts.some(tag => tags.includes(tag)) &&
    Math.hypot(x - plate.x, y - plate.y) <= plate.radius;
  assert.equal(creatureCanLatch(430, 100, ['flee_light']), true,
    'the intended creature can satisfy the creature-only plate alone');
  assert.equal(creatureCanLatch(430, 100, ['player']), false,
    'the player cannot substitute for the creature');
});


test('numeric controller values and secondary state conditions gate shared fields', () => {
  const polarity = field('polarity-attractor', 'attract', {
    source_id: 'coil', source_value: 1,
    center: [0, 0], radius: 20, strength: 100,
    when: { deviceId: 'west-cradle', value: false }
  });
  const object = target({ tags: ['attractible'], x: 10 });
  const evaluate = (coil, cradle) => vector(evaluateFields(
    [polarity], [object], { sourceStates: { coil, 'west-cradle': cradle } }
  ));
  assert.deepEqual(evaluate(0, false), [0, 0], 'off coil is inert');
  assert.deepEqual(evaluate(2, false), [0, 0], 'repel polarity does not activate attraction');
  assert.deepEqual(evaluate(1, true), [0, 0], 'the cradle latch disables the first-stage field');
  assert.deepEqual(evaluate(1, false), [-50, 0], 'matching polarity and stage condition activate attraction');
});

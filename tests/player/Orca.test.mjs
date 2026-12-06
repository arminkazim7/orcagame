import test from 'node:test';
import assert from 'node:assert/strict';
import { Orca, PALETTES, VICTORY_ANIMATIONS, OrcaAnimation, OrcaPhysics, Projectiles } from '../../src/player/index.js';

const step = (orca, input, platforms, n = 1, dt = 1 / 60) => {
  for (let i = 0; i < n; i++) orca.update(dt, input, platforms);
};

test('orca has an anatomically specified, leg-free body size and customizable name/color', () => {
  const o = new Orca();
  assert.equal(o.width, 66); assert.equal(o.height, 43);
  assert.deepEqual(o.customize({ name: 'Nori', color: 'teal' }), { name: 'Nori', color: 'teal', characterType: 'orca' });
  assert.equal(o.name, 'Nori'); assert.equal(o.color, 'teal');
});

test('left/right controls accelerate and set facing', () => {
  const o = new Orca();
  step(o, { ArrowRight: true }, [], 8);
  assert.ok(o.x > 80); assert.equal(o.facing, 1);
  step(o, { KeyA: true }, [], 8);
  assert.equal(o.facing, -1);
});

test('neutral buoyancy holds depth; jump swims up and S swims down', () => {
  let strokes = 0;
  const o = new Orca({ onEvent: name => { if (name === 'player.jump') strokes++; } });
  o.y = 177;
  step(o, {}, [], 120);
  assert.ok(Math.abs(o.y - 177) < 0.01, 'no input must preserve depth');
  assert.equal(o.vy, 0);
  step(o, { Space: true }, [], 30);
  assert.ok(o.y < 177 - 20, 'holding jump swims upward');
  assert.equal(strokes, 1, 'swim-up event fires once per press');
  const upperDepth = o.y;
  step(o, { Space: true }, [], 10);
  assert.ok(o.y < upperDepth, 'continued hold keeps swimming up');
  step(o, {}, [], 90);
  const heldDepth = o.y;
  assert.ok(Math.abs(o.vy) < 0.1, 'neutral input brakes vertical motion');
  step(o, { KeyS: true }, [], 30);
  assert.ok(o.y > heldDepth + 20, 'holding S swims downward');
});

test('one-way platform allows upward swimming and blocks downward swimming', () => {
  const o = new Orca(); const platform = [{ x: 0, y: 180, width: 300, height: 12, oneWay: true }];
  o.x = 30; o.y = 220;
  step(o, { Space: true }, platform, 35);
  assert.ok(o.y + o.height < 180, 'orca should swim upward through platform');
  step(o, { KeyS: true }, platform, 60);
  assert.equal(o.y, 180 - o.height, 'downward swim stops at the platform');
  assert.equal(o.vy, 0);
});

test('S swims down but cannot pass through a one-way platform', () => {
  const o = new Orca();
  const platform = [{ x: 0, y: 200, width: 300, height: 10, oneWay: true }];
  o.y = 200 - o.height;
  step(o, { KeyS: true }, platform, 30);
  assert.equal(o.y, 200 - o.height);
  assert.equal(o.vy, 0);
});

test('solid platform blocks horizontal traversal and head collision', () => {
  const physics = new OrcaPhysics(); const o = new Orca();
  o.x = 0; o.y = 100; o.vx = 300;
  physics.update(o, 1 / 30, {}, [{ x: 70, y: 80, width: 20, height: 150 }]);
  assert.ok(o.x + o.width <= 70.001);
  o.x = 80; o.y = 105; o.vy = -300;
  physics.update(o, 1 / 30, {}, [{ x: 70, y: 80, width: 100, height: 20 }]);
  assert.equal(o.vy, 0); assert.equal(o.y, 100);
});

test('shooting emits projectiles in facing direction and repeated fire is rate limited', () => {
  const o = new Orca();
  assert.ok(o.shoot()); assert.equal(o.projectiles.items.length, 1);
  assert.equal(o.shoot(), null);
  for (let i = 0; i < 8; i++) o.projectiles.update(1 / 30);
  o.facing = -1;
  const p = o.shoot(); assert.ok(p); assert.ok(p.vx < 0);
});

test('Sea Berry, Golden Krill and Bubble Shell hooks set size, jump and one-hit protection', () => {
  const o = new Orca();
  o.applyPowerUp('sea-berry'); assert.equal(o.sizeScale, 1.4); assert.equal(o.jumpScale, 1); assert.equal(o.protectionHits, 1);
  assert.equal(o.takeDamage(), false); assert.equal(o.protectionHits, 0); assert.equal(o.sizeScale, 1.4, 'losing the shield must not remove the size upgrade');
  o.invulnerabilityMs = 0; o.applyPowerUp('golden-krill'); assert.equal(o.sizeScale, 1.8); assert.equal(o.jumpScale, 1.35);
  o.clearPowerUp(); o.applyPowerUp('bubble-shell'); assert.equal(o.sizeScale, 1); assert.equal(o.jumpScale, 1); assert.equal(o.protectionHits, 1);
});

test('Double Shot fires two diverging projectiles for Orca and alternate characters', () => {
  for (const characterType of ['orca', 'raccoon', 'octopus']) {
    const player = new Orca({ characterType });
    player.applyPowerUp('double-shot');
    const first = player.shoot();
    assert.ok(first);
    assert.equal(player.projectiles.items.length, 2);
    assert.notEqual(player.projectiles.items[0].vy, player.projectiles.items[1].vy);
    player.projectiles.update(1 / 30);
    assert.notEqual(player.projectiles.items[0].y, player.projectiles.items[1].y);
    player.clearPowerUp();
    player.projectiles.clear();
    for (let i = 0; i < 8; i++) player.projectiles.update(1 / 30);
    player.shoot();
    assert.equal(player.projectiles.items.length, 1, 'clearing the power-up restores single-shot fire');
  }
});

test('unprotected damage grants temporary invulnerability and knockback', () => {
  const o = new Orca(); assert.equal(o.takeDamage(), true); assert.ok(o.invulnerabilityMs > 0);
  assert.equal(o.takeDamage(), false);
});

test('size and jump properties are independently adjustable and clamped', () => {
  const o = new Orca(); o.setSize(9); o.setJumpStrength(.1);
  assert.equal(o.sizeScale, 2.25); assert.equal(o.jumpScale, .5);
});

test('all 15 named victory moves have distinct live poses and complete', () => {
  assert.equal(VICTORY_ANIMATIONS.length, 15);
  const signatures = new Set();
  for (const name of VICTORY_ANIMATIONS) {
    const a = new OrcaAnimation(); a.trigger(name, 1); a.update(.35);
    const p = a.getVictoryPose();
    assert.equal(p.name, name); assert.ok(p);
    signatures.add([p.rotation.toFixed(2), p.dx.toFixed(2), p.dy.toFixed(2), p.tail.toFixed(2), p.scale.toFixed(2), p.splash, p.rings, p.bubbles].join('|'));
    let completed = null; for (let i = 0; i < 7; i++) completed = a.update(.1) ?? completed; assert.equal(completed, name);
  }
  assert.equal(signatures.size, 15);
});

test('orca exposes named victory animation trigger and completion event', () => {
  const events = []; const o = new Orca({ onEvent: (name, data) => events.push([name, data]) });
  assert.equal(o.triggerVictoryAnimation('grand victory leap', .6), 'grand victory leap');
  step(o, {}, [], 24, .1);
  assert.ok(events.some(([name]) => name === 'player.victoryAnimationStarted'));
  assert.ok(events.some(([name]) => name === 'player.victoryAnimationComplete'));
});

test('projectiles move in world space and are removed outside bounds', () => {
  const p = new Projectiles(); p.items.push({ x: 5, y: 5, vx: -100, radius: 4, alive: true });
  for (let i = 0; i < 4; i++) p.update(1 / 30, { left: 0, right: 100 }); assert.equal(p.items.length, 0);
});

test('raccoon and octopus characters have dedicated animated motion profiles', () => {
  const raccoon = new Orca({ characterType: 'raccoon' });
  const octopus = new Orca({ characterType: 'octopus' });
  const orca = new Orca();
  for (const player of [raccoon, octopus, orca]) player.animation.update(.5);
  const raccoonPose = raccoon.animation.getMotionPose('swim');
  const octopusPose = octopus.animation.getMotionPose('swim');
  const orcaPose = orca.animation.getMotionPose('swim');
  assert.ok('legs' in raccoonPose && 'paws' in raccoonPose);
  assert.ok('tentacles' in octopusPose && 'curl' in octopusPose);
  assert.notDeepEqual(raccoonPose, orcaPose);
  assert.notDeepEqual(octopusPose, orcaPose);
  raccoon.customize({characterType:'octopus'});
  assert.equal(raccoon.characterType,'octopus');
  assert.equal(raccoon.animation.characterType,'octopus');
  assert.throws(()=>new Orca({characterType:'dragon'}),/Unknown character type/);
});

test('named runtime actions drive horizontal movement, swimming and shooting', () => {
  const actions = { left:false, right:false, jump:false, down:false, shoot:false,
    isDown(action) { return this[action] === true; } };
  const o = new Orca();
  actions.right = true; step(o, actions, [], 8); assert.ok(o.x > 80, 'right action moves the player');
  actions.right = false; actions.jump = true; step(o, actions, [], 20); assert.ok(o.y < 300, 'jump action swims up');
  actions.jump = false; actions.down = true; const depth = o.y; step(o, actions, [], 20); assert.ok(o.y > depth, 'down action swims down');
  actions.down = false; actions.shoot = true; step(o, actions, [], 1); assert.equal(o.projectiles.items.length, 1, 'shoot action fires');
});


test('raccoon and octopus render with the selected character palette', () => {
  const renderColors = player => {
    const colors = [];
    const gradient = { addColorStop() {} };
    const ctx = new Proxy({}, {
      get: (_target, key) => {
        if (key === 'canvas') return { width: 960, height: 540 };
        if (key === 'createLinearGradient' || key === 'createRadialGradient') return () => gradient;
        return () => {};
      },
      set: (_target, key, value) => {
        if (key === 'fillStyle' || key === 'strokeStyle') colors.push(value);
        return true;
      }
    });
    player.render(ctx, 0);
    return colors;
  };

  for (const characterType of ['raccoon', 'octopus']) {
    const player = new Orca({ characterType, color: 'teal' });
    const colors = renderColors(player);
    assert.ok(colors.includes(PALETTES.teal.body), `${characterType} uses teal body color`);
    assert.ok(colors.includes(PALETTES.teal.fin), `${characterType} uses teal fin color`);
    if (characterType === 'octopus') {
      assert.ok(colors.includes(PALETTES.teal.accent), 'octopus tentacles include the selected palette accent');
    }
    player.customize({ color: 'rose' });
    const roseColors = renderColors(player);
    assert.ok(roseColors.includes(PALETTES.rose.body), `${characterType} updates to rose body color`);
  }
});


test('raccoon animation has distinct buoyant idle, horizontal, swim-up and swim-down poses', () => {
  const raccoon = new Orca({ characterType: 'raccoon' });
  const idle = raccoon.animation.getMotionPose('idle');
  const swim = raccoon.animation.getMotionPose('swim');
  const up = raccoon.animation.getMotionPose('swimUp');
  const down = raccoon.animation.getMotionPose('swimDown');
  assert.notEqual(idle.rotation, up.rotation);
  assert.notEqual(up.rotation, down.rotation);
  assert.ok(up.bubbles && down.bubbles, 'vertical swimming adds a subtle bubble trail');
  assert.notEqual(up.tail, down.tail);
  raccoon.animation.update(.4);
  const later = raccoon.animation.getMotionPose('swim');
  assert.notEqual(swim.tail, later.tail, 'tail animation progresses over time');
  assert.notEqual(swim.stroke, later.stroke, 'paddle animation progresses over time');
});

test('raccoon rendering remains palette-safe and animation pose does not alter hitbox', () => {
  const raccoon = new Orca({ characterType: 'raccoon', color: 'gold' });
  const dimensions = [raccoon.width, raccoon.height];
  const pose = raccoon.animation.getMotionPose('swimDown');
  assert.equal(pose.name, 'swimDown');
  assert.deepEqual([raccoon.width, raccoon.height], dimensions);
  raccoon.customize({ color: 'midnight' });
  assert.equal(raccoon.color, 'midnight');
  assert.deepEqual([raccoon.width, raccoon.height], dimensions);
});

test('Bubble Shell combines with size upgrades without shrinking the Orca', () => {
  const o = new Orca();
  o.applyPowerUp('golden-krill');
  const enlarged = [o.width, o.height];
  o.applyPowerUp('bubble-shell');
  assert.deepEqual([o.width, o.height], enlarged, 'shield pickup preserves enlarged dimensions');
  assert.equal(o.sizeScale, 1.8);
  assert.equal(o.jumpScale, 1.35);
  assert.equal(o.protectionHits, 1);
  assert.equal(o.takeDamage(), false, 'shield absorbs the hit');
  assert.equal(o.protectionHits, 0);
  assert.deepEqual([o.width, o.height], enlarged, 'shield consumption preserves size');
  assert.equal(o.sizeScale, 1.8);
  assert.equal(o.jumpScale, 1.35);
  o.clearPowerUp();
  assert.equal(o.sizeScale, 1);
  assert.equal(o.jumpScale, 1);
});

test('size upgrade collected while shield is active preserves both effects', () => {
  const o = new Orca();
  o.applyPowerUp('bubble-shell');
  o.applyPowerUp('sea-berry');
  assert.equal(o.sizeScale, 1.4);
  assert.equal(o.protectionHits, 1);
  assert.equal(o.takeDamage(), false);
  assert.equal(o.sizeScale, 1.4);
  assert.equal(o.protectionHits, 0);
});


test('current surfing emits one feedback event on entry, not on every swimming frame', () => {
  const events = [];
  const o = new Orca({ onEvent: (name, data) => events.push([name, data]) });
  o.currentFlowX = 100;
  o.currentSurfMultiplier = 1.2;

  step(o, { ArrowRight: true }, [], 3);
  assert.equal(events.filter(([name]) => name === 'player.currentSurfStarted').length, 1);
  const event = events.find(([name]) => name === 'player.currentSurfStarted');
  assert.equal(event[1].flowX, 100);
  assert.equal(event[1].flowY, 0);

  o.currentSurfMultiplier = 1;
  step(o, { ArrowRight: true }, [], 1);
  o.currentSurfMultiplier = 1.2;
  step(o, { ArrowRight: true }, [], 1);
  assert.equal(events.filter(([name]) => name === 'player.currentSurfStarted').length, 2,
    're-entering a surf state emits a fresh cue');
});

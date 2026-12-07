import test from 'node:test';
import assert from 'node:assert/strict';
import { getSonarEdgeIndicator } from '../../src/worlds/LevelRenderer.js';

test('sonar edge indicator points to an off-screen target on the right', () => {
  const marker = getSonarEdgeIndicator({ x: 1200, y: 270 }, 0, 0, 960, 540);
  assert.ok(marker);
  assert.equal(marker.x, 926);
  assert.equal(marker.y, 270);
  assert.equal(marker.angle, 0);
});

test('sonar edge indicator points left and clamps to the safe margin', () => {
  const marker = getSonarEdgeIndicator({ x: -300, y: 270 }, 0, 0, 960, 540);
  assert.ok(marker);
  assert.equal(marker.x, 34);
  assert.equal(marker.y, 270);
});

test('sonar edge indicator intersects the top or bottom edge for vertical targets', () => {
  const top = getSonarEdgeIndicator({ x: 480, y: -500 }, 0, 0, 960, 540);
  const bottom = getSonarEdgeIndicator({ x: 480, y: 900 }, 0, 0, 960, 540);
  assert.equal(top.x, 480);
  assert.equal(top.y, 34);
  assert.equal(bottom.x, 480);
  assert.equal(bottom.y, 506);
});

test('sonar edge indicator remains inside the safe rectangle at diagonal corners', () => {
  const marker = getSonarEdgeIndicator({ x: 1800, y: -800 }, 0, 0, 960, 540);
  assert.ok(marker.x >= 34 && marker.x <= 926);
  assert.ok(marker.y >= 34 && marker.y <= 506);
});

test('sonar edge indicator is omitted for targets already visible in the viewport', () => {
  assert.equal(getSonarEdgeIndicator({ x: 400, y: 200 }, 0, 0, 960, 540), null);
});

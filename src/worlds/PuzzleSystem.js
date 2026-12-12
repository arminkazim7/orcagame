import { createFieldSpec, evaluateFields, FIELD_RESPONSE_TAGS } from './EcosystemFields.js';
import { createSpeciesRegistry, createHuntRelationships, stepPredatorPreyFrame, commitPredatorPreyFrame, stepPreyRecovery, PREY_RECOVERY_DELAY_SECONDS, PREY_RECOVERY_GRACE_SECONDS, planSchoolScatterDestinations, stepSchoolMemberMovement, stepSchoolScatterReform, resolveHuntOutcome, applyHuntOutcomeToRoster } from './PredatorPrey.js';

const distance = (a, b) => Math.hypot((a.x + (a.w ?? 0) / 2) - b.x, (a.y + (a.h ?? 0) / 2) - b.y);
const segmentIntersectsRect = (from, to, rect) => {
  const dx = to.x - from.x, dy = to.y - from.y;
  let t0 = 0, t1 = 1;
  for (const [p, q] of [[-dx, from.x - rect.x], [dx, rect.x + rect.w - from.x], [-dy, from.y - rect.y], [dy, rect.y + rect.h - from.y]]) {
    if (p === 0) { if (q < 0) return false; continue; }
    const t = q / p;
    if (p < 0) t0 = Math.max(t0, t);
    else t1 = Math.min(t1, t);
    if (t0 > t1) return false;
  }
  return true;
};

function segmentPointDistanceSquared(point, from, to) {
  const dx = to.x - from.x, dy = to.y - from.y;
  const lengthSquared = dx * dx + dy * dy;
  const t = lengthSquared > 0
    ? Math.max(0, Math.min(1, ((point.x - from.x) * dx + (point.y - from.y) * dy) / lengthSquared))
    : 0;
  const x = from.x + dx * t, y = from.y + dy * t;
  return (point.x - x) ** 2 + (point.y - y) ** 2;
}

const companionWaypoint = (companion, target) => {
  const obstacles = (companion.obstacles ?? []).map(rect => ({
    x: rect.x - 15, y: rect.y - 15, w: rect.w + 30, h: rect.h + 30
  }));
  const blocked = (from, to) => obstacles.some(rect => segmentIntersectsRect(from, to, rect));
  for (const obstacle of obstacles) {
    if (!segmentIntersectsRect(companion, target, obstacle)) continue;
    const left = obstacle.x - 1, right = obstacle.x + obstacle.w + 1;
    const top = obstacle.y - 1, bottom = obstacle.y + obstacle.h + 1;
    const topLeft = { x: left, y: top }, topRight = { x: right, y: top };
    const bottomLeft = { x: left, y: bottom }, bottomRight = { x: right, y: bottom };
    const routes = [
      [topLeft, topRight], [bottomLeft, bottomRight],
      [topLeft, bottomLeft], [topRight, bottomRight]
    ].filter(route => {
      const points = [companion, ...route, target];
      return points.slice(1).every((point, index) => !blocked(points[index], point));
    });
    if (!routes.length) return companion;
    routes.sort((a, b) => {
      const length = route => {
        const points = [companion, ...route, target];
        return points.slice(1).reduce((sum, point, index) =>
          sum + Math.hypot(point.x - points[index].x, point.y - points[index].y), 0);
      };
      return length(a) - length(b);
    });
    return routes[0].find(point => Math.hypot(point.x - companion.x, point.y - companion.y) > 16) ?? target;
  }
  return target;
};
const BOOLEAN_DEVICE_TYPES = new Set(['toggle', 'activate', 'plate', 'receiver']);
const defaultDeviceState = device => device.initial ?? (BOOLEAN_DEVICE_TYPES.has(device.type) ? false : 0);
const validState = (device, value) => {
  if (BOOLEAN_DEVICE_TYPES.has(device.type)) return typeof value === 'boolean';
  if (device.pushable && value === -1) return true;
  const limit = device.type === 'rotate' ? 4 : device.type === 'polarity' ? 3 : device.positions ?? device.stops?.length ?? 3;
  return Number.isInteger(value) && value >= 0 && value < limit;
};

const ECHO_MATERIAL_PROFILES = Object.freeze({
  stone: Object.freeze({ signature: 'sharp', reflectivity: 0.9, attenuation: 0.08, durationMs: 1050 }),
  hollow: Object.freeze({ signature: 'ring', reflectivity: 1, attenuation: 0.04, durationMs: 1800 }),
  absorbing: Object.freeze({ signature: 'damped', reflectivity: 0.52, attenuation: 0.92, durationMs: 850 }),
  crystal: Object.freeze({ signature: 'faceted', reflectivity: 0.96, attenuation: 0.12, durationMs: 1550 }),
  soft: Object.freeze({ signature: 'muffled', reflectivity: 0.48, attenuation: 0.38, durationMs: 900 })
});

function drawMagneticCoil(ctx, polarity, time) {
  const active = polarity === 1 || polarity === 2;
  const color = polarity === 1 ? '#77dfff' : polarity === 2 ? '#ffb36b' : '#9aafbd';
  const sign = polarity === 1 ? '+' : polarity === 2 ? '−' : '○';
  ctx.save();
  ctx.shadowColor = color;
  ctx.shadowBlur = active ? 18 : 6;
  ctx.strokeStyle = color;
  ctx.fillStyle = 'rgba(24,43,61,.9)';
  ctx.lineWidth = 4;
  ctx.beginPath();
  ctx.arc(0, 0, 21, -Math.PI * 0.78, Math.PI * 0.78);
  ctx.stroke();
  ctx.beginPath();
  ctx.arc(0, 0, 21, Math.PI * 0.22, Math.PI * 0.78);
  ctx.stroke();
  ctx.fillStyle = active ? 'rgba(105,205,245,.2)' : 'rgba(150,175,190,.12)';
  ctx.beginPath();
  ctx.arc(0, 0, 14, 0, Math.PI * 2);
  ctx.fill();
  ctx.fillStyle = color;
  ctx.font = 'bold 17px system-ui, sans-serif';
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.fillText(sign, 0, 1);
  ctx.globalAlpha = active ? 0.85 : 0.35;
  for (let index = 0; index < 3; index += 1) {
    const angle = time / 650 + index * Math.PI * 2 / 3;
    ctx.beginPath();
    ctx.arc(Math.cos(angle) * 29, Math.sin(angle) * 29, 2.4, 0, Math.PI * 2);
    ctx.fill();
  }
  ctx.restore();
}

function drawMagneticRelic(ctx, active, time) {
  const glow = active ? '#9fe5ff' : '#8799a6';
  ctx.save();
  ctx.shadowColor = glow;
  ctx.shadowBlur = active ? 13 : 4;
  ctx.fillStyle = '#526879';
  ctx.strokeStyle = glow;
  ctx.lineWidth = 3;
  ctx.beginPath();
  ctx.rect(-22, -15, 44, 30);
  ctx.fill();
  ctx.stroke();
  ctx.fillStyle = '#d8e6ed';
  ctx.fillRect(-12, -5, 24, 10);
  ctx.fillStyle = '#43586a';
  for (const x of [-15, 15]) {
    ctx.beginPath();
    ctx.arc(x, 0, 2.3, 0, Math.PI * 2);
    ctx.fill();
  }
  if (active) {
    ctx.globalAlpha = 0.8;
    ctx.strokeStyle = '#c9f3ff';
    ctx.lineWidth = 1.5;
    const pulse = 3 + Math.sin(time / 160) * 1.5;
    ctx.beginPath();
    ctx.arc(0, 0, 27 + pulse, 0, Math.PI * 2);
    ctx.stroke();
  }
  ctx.restore();
}

function drawResonantCrystal(ctx, active, time, listensToWhistle = false) {
  const glow = active ? '#d2b7ff' : '#83c8e8';
  ctx.save();
  ctx.shadowColor = glow;
  ctx.shadowBlur = active ? 24 : 10;
  ctx.fillStyle = 'rgba(106,145,194,.55)';
  ctx.strokeStyle = glow;
  ctx.lineWidth = 3;
  ctx.beginPath();
  ctx.moveTo(-20, 13);
  ctx.lineTo(-13, -16);
  ctx.lineTo(-2, -27);
  ctx.lineTo(15, -12);
  ctx.lineTo(21, 14);
  ctx.lineTo(0, 25);
  ctx.closePath();
  ctx.fill();
  ctx.stroke();
  ctx.strokeStyle = '#eff2ff';
  ctx.lineWidth = 2;
  ctx.beginPath();
  ctx.moveTo(-13, -16);
  ctx.lineTo(0, 25);
  ctx.lineTo(15, -12);
  ctx.moveTo(-13, -16);
  ctx.lineTo(15, -12);
  ctx.stroke();
  ctx.globalAlpha = 0.8;
  ctx.fillStyle = '#e9e1ff';
  ctx.beginPath();
  ctx.arc(Math.sin(time / 300) * 3, -2, 3, 0, Math.PI * 2);
  ctx.fill();
  if (listensToWhistle) {
    ctx.globalAlpha = 0.82;
    ctx.strokeStyle = '#e8d8ff';
    ctx.lineWidth = 2;
    ctx.setLineDash([3, 5]);
    ctx.beginPath();
    ctx.arc(0, -2, 36 + Math.sin(time / 240) * 2, 0, Math.PI * 2);
    ctx.stroke();
    ctx.setLineDash([]);
    ctx.fillStyle = '#f1e7ff';
    ctx.font = 'bold 9px system-ui, sans-serif';
    ctx.textAlign = 'center';
    ctx.fillText('WHISTLE', 0, 49);
  }
  ctx.restore();
}

function drawCoralBloom(ctx, item, active, time) {
  const palette = {
    'outer-bud': ['#ffb0ac', '#ffe4ba'],
    'shell-organism': ['#f4c77c', '#fff0bd'],
    'nursery-bud': ['#8ee8c5', '#d8fff0'],
    'reef-anemone': ['#d3a8ff', '#f4e3ff'],
    'gate-bud': ['#ff9b8a', '#ffe0b0'],
    'seedshot-bud': ['#82e8bf', '#e3fff3']
  }[item.id] ?? ['#f3bf83', '#fff0bd'];
  const [main, highlight] = palette;
  const sway = Math.sin(time / 570 + item.x * 0.01) * 2.2;
  const open = active ? 1 : 0.48;

  ctx.save();
  if (item.shootable) {
    const targetPulse = 1 + Math.sin(time / 190) * 0.08;
    ctx.save();
    ctx.globalAlpha = active ? 0.5 : 0.86;
    ctx.strokeStyle = active ? '#d9fff0' : '#9dffd8';
    ctx.lineWidth = 2.5;
    ctx.setLineDash([5, 4]);
    ctx.beginPath();
    ctx.arc(0, -13, 34 * targetPulse, 0, Math.PI * 2);
    ctx.stroke();
    ctx.setLineDash([]);
    ctx.restore();
  }
  ctx.shadowColor = main;
  ctx.shadowBlur = active ? 20 : 8;

  ctx.fillStyle = '#385d67';
  ctx.strokeStyle = '#a8d7ce';
  ctx.lineWidth = 2;
  ctx.beginPath();
  ctx.ellipse(0, 22, 24, 7, 0, 0, Math.PI * 2);
  ctx.fill();
  ctx.stroke();

  ctx.strokeStyle = active ? main : '#b5c6b6';
  ctx.lineWidth = 4;
  ctx.lineCap = 'round';
  ctx.beginPath();
  ctx.moveTo(0, 20);
  ctx.bezierCurveTo(-5 + sway, 9, 4 + sway, -1, 0, -13);
  ctx.moveTo(0, 9);
  ctx.quadraticCurveTo(-17, 1, -20 + sway, -10);
  ctx.moveTo(1, 5);
  ctx.quadraticCurveTo(17, -2, 20 + sway, -13);
  ctx.stroke();

  for (let petal = 0; petal < 5; petal += 1) {
    const angle = petal * Math.PI * 2 / 5 - Math.PI / 2 + sway * 0.012;
    const spread = 8 + open * 13;
    const x = Math.cos(angle) * spread;
    const y = Math.sin(angle) * spread - 13;
    ctx.save();
    ctx.translate(x, y);
    ctx.rotate(angle + Math.PI / 2);
    ctx.fillStyle = main;
    ctx.strokeStyle = highlight;
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.moveTo(0, 10);
    ctx.bezierCurveTo(-11, 1, -8, -12, 0, -15);
    ctx.bezierCurveTo(8, -12, 11, 1, 0, 10);
    ctx.closePath();
    ctx.fill();
    ctx.stroke();
    ctx.restore();
  }

  ctx.fillStyle = highlight;
  ctx.beginPath();
  ctx.arc(0, -13, active ? 7 : 5, 0, Math.PI * 2);
  ctx.fill();
  ctx.fillStyle = '#f3ffff';
  ctx.beginPath();
  ctx.arc(-2, -15, 2.2, 0, Math.PI * 2);
  ctx.fill();

  for (const [x, y] of [[-25, -5], [25, -12], [-14, -29], [16, -32]]) {
    ctx.globalAlpha = active ? 0.92 : 0.58;
    ctx.fillStyle = highlight;
    ctx.beginPath();
    ctx.arc(x, y + Math.sin(time / 380 + x) * 2, 2.6, 0, Math.PI * 2);
    ctx.fill();
  }
  ctx.restore();
}

function drawAnemone(ctx, item, active, time) {
  const palette = {
    'blue-anemone': ['#63d9ff', '#d8f8ff'],
    'crosscurrent-anemone': ['#79e5c4', '#e3fff1'],
    'hollow-anemone': ['#b99aff', '#f0e5ff']
  }[item.id] ?? ['#ffd27d', '#fff4cc'];
  const [main, highlight] = palette;
  const sway = Math.sin(time / 350 + item.x * 0.004) * 0.09;

  ctx.save();
  ctx.shadowColor = main;
  ctx.shadowBlur = active ? 23 : 10;
  ctx.strokeStyle = active ? highlight : 'rgba(177,210,225,.72)';
  ctx.lineWidth = 2;
  ctx.globalAlpha = active ? 0.85 : 0.42;
  ctx.beginPath();
  ctx.arc(0, 0, 29 + Math.sin(time / 260) * 1.6, 0, Math.PI * 2);
  ctx.stroke();
  ctx.globalAlpha = 1;

  for (let arm = 0; arm < 8; arm += 1) {
    const angle = arm * Math.PI / 4 + sway;
    const innerX = Math.cos(angle) * 10;
    const innerY = Math.sin(angle) * 10;
    const outerX = Math.cos(angle) * 30;
    const outerY = Math.sin(angle) * 30;
    const bend = Math.sin(time / 280 + arm * 1.6) * 5;
    ctx.strokeStyle = arm % 2 ? highlight : main;
    ctx.lineWidth = arm % 2 ? 3 : 4;
    ctx.beginPath();
    ctx.moveTo(innerX, innerY);
    ctx.bezierCurveTo(
      innerX + Math.cos(angle + Math.PI / 2) * bend,
      innerY + Math.sin(angle + Math.PI / 2) * bend,
      outerX - Math.cos(angle) * 9 + bend,
      outerY - Math.sin(angle) * 9,
      outerX, outerY
    );
    ctx.stroke();
    ctx.fillStyle = highlight;
    ctx.beginPath();
    ctx.arc(outerX, outerY, active ? 3 : 2, 0, Math.PI * 2);
    ctx.fill();
  }

  ctx.fillStyle = active ? main : '#657f9b';
  ctx.strokeStyle = highlight;
  ctx.lineWidth = 3;
  ctx.beginPath();
  ctx.ellipse(0, 0, 14, 17, 0, 0, Math.PI * 2);
  ctx.fill();
  ctx.stroke();
  ctx.fillStyle = highlight;
  ctx.beginPath();
  ctx.ellipse(-4, -5, 4, 6, -0.3, 0, Math.PI * 2);
  ctx.fill();
  ctx.restore();
}

function drawGardenLantern(ctx, active, time) {
  const glow = active ? '#ffe49a' : '#93a8b7';
  ctx.save();
  ctx.shadowColor = glow;
  ctx.shadowBlur = active ? 26 : 9;
  ctx.strokeStyle = glow;
  ctx.fillStyle = active ? 'rgba(255,215,132,.3)' : 'rgba(146,169,186,.14)';
  ctx.lineWidth = 3;

  ctx.beginPath();
  ctx.moveTo(0, -30);
  ctx.lineTo(0, -23);
  ctx.moveTo(-12, -22);
  ctx.quadraticCurveTo(0, -31, 12, -22);
  ctx.lineTo(17, -14);
  ctx.lineTo(13, 17);
  ctx.quadraticCurveTo(0, 29, -13, 17);
  ctx.lineTo(-17, -14);
  ctx.closePath();
  ctx.fill();
  ctx.stroke();

  ctx.beginPath();
  ctx.moveTo(-11, -9);
  ctx.quadraticCurveTo(0, -18, 11, -9);
  ctx.lineTo(8, 11);
  ctx.quadraticCurveTo(0, 18, -8, 11);
  ctx.closePath();
  ctx.fillStyle = active ? '#fff1b7' : '#8197a8';
  ctx.fill();

  ctx.strokeStyle = glow;
  ctx.lineWidth = 2;
  for (let ray = 0; ray < 8; ray += 1) {
    const angle = ray * Math.PI / 4 + time / 1800;
    const inner = 23, outer = active ? 38 : 30;
    ctx.beginPath();
    ctx.moveTo(Math.cos(angle) * inner, Math.sin(angle) * inner);
    ctx.lineTo(Math.cos(angle) * outer, Math.sin(angle) * outer);
    ctx.stroke();
  }
  ctx.restore();
}

function drawReefHeart(ctx, item, active, time) {
  const palette = {
    'tide-heart': ['#63d9ff', '#d6f8ff'],
    'glow-heart': ['#ff86c5', '#ffe0f0'],
    'root-heart': ['#8de6a8', '#e2ffe8']
  }[item.id] ?? ['#ff8aaf', '#ffe4ee'];
  const [main, highlight] = palette;
  const beat = 1 + Math.sin(time / (active ? 210 : 520)) * (active ? 0.045 : 0.018);

  ctx.save();
  ctx.scale(beat, beat);
  ctx.shadowColor = main;
  ctx.shadowBlur = active ? 27 : 10;
  ctx.strokeStyle = highlight;
  ctx.lineWidth = 2;
  ctx.globalAlpha = active ? 0.62 : 0.3;
  ctx.beginPath();
  ctx.ellipse(0, -5, 36, 38, 0, 0, Math.PI * 2);
  ctx.stroke();
  ctx.globalAlpha = 1;

  ctx.fillStyle = active ? main : '#596d82';
  ctx.strokeStyle = highlight;
  ctx.lineWidth = 3;
  ctx.beginPath();
  ctx.moveTo(0, 24);
  ctx.bezierCurveTo(-9, 16, -29, 1, -27, -13);
  ctx.bezierCurveTo(-25, -30, -5, -34, 0, -17);
  ctx.bezierCurveTo(6, -34, 25, -30, 27, -13);
  ctx.bezierCurveTo(29, 1, 9, 16, 0, 24);
  ctx.closePath();
  ctx.fill();
  ctx.stroke();

  ctx.globalAlpha = active ? 0.9 : 0.5;
  ctx.strokeStyle = highlight;
  ctx.lineWidth = 2;
  ctx.beginPath();
  ctx.moveTo(0, 15);
  ctx.lineTo(0, -12);
  ctx.moveTo(0, -1);
  ctx.lineTo(-13, -12);
  ctx.moveTo(0, 2);
  ctx.lineTo(14, -11);
  ctx.stroke();

  ctx.fillStyle = highlight;
  for (const [x, y, radius] of [[-35, -22, 2.6], [34, -18, 2], [0, -39, 2.5]]) {
    ctx.beginPath();
    ctx.arc(x, y + Math.sin(time / 300 + x) * 2, radius, 0, Math.PI * 2);
    ctx.fill();
  }
  ctx.restore();
}


function drawBubbleGeyser(ctx, active, time) {
  const glow = active ? '#8df4df' : '#9db9c4';
  ctx.save();
  ctx.shadowColor = glow;
  ctx.shadowBlur = active ? 25 : 8;
  ctx.fillStyle = active ? 'rgba(92,231,207,.32)' : 'rgba(110,151,164,.18)';
  ctx.strokeStyle = glow;
  ctx.lineWidth = 3;
  ctx.beginPath();
  ctx.ellipse(0, 17, 29, 10, 0, 0, Math.PI * 2);
  ctx.fill();
  ctx.stroke();
  ctx.beginPath();
  ctx.moveTo(-20, 12);
  ctx.quadraticCurveTo(-15, -3, -9, -10);
  ctx.quadraticCurveTo(0, -19, 9, -10);
  ctx.quadraticCurveTo(15, -3, 20, 12);
  ctx.stroke();
  for (let index = 0; index < 5; index += 1) {
    const x = Math.sin(time / 330 + index * 1.7) * (8 + index * 3);
    const y = 8 - ((time / 8 + index * 23) % 42);
    ctx.globalAlpha = active ? 0.9 : 0.45;
    ctx.fillStyle = index % 2 ? '#d9fff8' : glow;
    ctx.beginPath();
    ctx.arc(x, y, 3 + index % 2, 0, Math.PI * 2);
    ctx.fill();
  }
  ctx.globalAlpha = 1;
  ctx.restore();
}

function drawPearlShell(ctx, active, time) {
  const shell = active ? '#f5c88c' : '#8e9ba8';
  const rim = active ? '#fff0c8' : '#c1d0d7';
  ctx.save();
  ctx.shadowColor = active ? '#ffe4a8' : '#8fc4d2';
  ctx.shadowBlur = active ? 22 : 8;
  ctx.fillStyle = shell;
  ctx.strokeStyle = rim;
  ctx.lineWidth = 3;
  ctx.beginPath();
  ctx.moveTo(-29, 10);
  ctx.quadraticCurveTo(-35, -20, -13, -25);
  ctx.quadraticCurveTo(0, -31, 13, -25);
  ctx.quadraticCurveTo(35, -20, 29, 10);
  ctx.quadraticCurveTo(0, 31, -29, 10);
  ctx.closePath();
  ctx.fill();
  ctx.stroke();
  ctx.lineWidth = 2;
  for (const rib of [-18, -9, 0, 9, 18]) {
    ctx.beginPath();
    ctx.moveTo(rib * 0.45, -21);
    ctx.quadraticCurveTo(rib * 0.8, 1, rib, 17);
    ctx.stroke();
  }
  ctx.fillStyle = active ? '#f9fff3' : '#d2e5e8';
  ctx.beginPath();
  ctx.arc(0, -4 + Math.sin(time / 380) * 1.5, 8, 0, Math.PI * 2);
  ctx.fill();
  ctx.restore();
}

function drawTempleMirror(ctx, state, active, time) {
  const angles = [0, -Math.PI / 4, -Math.PI / 2, Math.PI / 4];
  const angle = angles[((state ?? 0) % 4 + 4) % 4];
  const glow = active ? '#fff0a8' : '#9db7c7';
  ctx.save();
  ctx.shadowColor = glow; ctx.shadowBlur = active ? 20 : 8;
  ctx.fillStyle = '#5c5144'; ctx.strokeStyle = '#d9c69a'; ctx.lineWidth = 3;
  ctx.beginPath(); ctx.ellipse(0, 19, 25, 8, 0, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
  ctx.fillStyle = '#8d7a5a'; ctx.fillRect(-6, 8, 12, 12);
  ctx.save(); ctx.rotate(angle);
  ctx.fillStyle = active ? '#d9fbff' : '#8298a7'; ctx.strokeStyle = glow; ctx.lineWidth = 3;
  ctx.beginPath(); ctx.moveTo(-18, -18); ctx.lineTo(18, -18); ctx.lineTo(18, 18); ctx.lineTo(-18, 18); ctx.closePath();
  ctx.fill(); ctx.stroke();
  ctx.strokeStyle = '#ffffff'; ctx.lineWidth = 2;
  ctx.beginPath(); ctx.moveTo(-11, 12); ctx.lineTo(12, -12); ctx.stroke();
  ctx.restore();
  ctx.strokeStyle = active ? '#fff5c9' : '#9bb1bd'; ctx.lineWidth = 2; ctx.globalAlpha = 0.8;
  ctx.beginPath();
  ctx.arc(0, 0, 31 + Math.sin(time / 300) * 1.5, -Math.PI * 0.8, -Math.PI * 0.2);
  ctx.moveTo(-20, 25); ctx.quadraticCurveTo(0, 32, 20, 25);
  ctx.stroke(); ctx.restore();
}

function drawRuinPrism(ctx, active, time) {
  const glow = active ? '#fff0a5' : '#9db7c7';
  ctx.save(); ctx.shadowColor = glow; ctx.shadowBlur = active ? 23 : 8;
  ctx.fillStyle = active ? 'rgba(255,235,156,.34)' : 'rgba(130,160,180,.2)';
  ctx.strokeStyle = glow; ctx.lineWidth = 3;
  ctx.beginPath(); ctx.moveTo(0, -27); ctx.lineTo(19, -5); ctx.lineTo(12, 24); ctx.lineTo(-12, 24); ctx.lineTo(-19, -5); ctx.closePath();
  ctx.fill(); ctx.stroke();
  ctx.strokeStyle = '#f7ffff'; ctx.lineWidth = 2;
  ctx.beginPath(); ctx.moveTo(0, -23); ctx.lineTo(0, 19); ctx.moveTo(-14, -5); ctx.lineTo(14, -5); ctx.stroke();
  if (active) for (let ray = 0; ray < 4; ray += 1) {
    const angle = ray * Math.PI / 2 + time / 1600;
    ctx.beginPath(); ctx.moveTo(Math.cos(angle) * 25, Math.sin(angle) * 25); ctx.lineTo(Math.cos(angle) * 35, Math.sin(angle) * 35); ctx.stroke();
  }
  ctx.restore();
}

function drawSluiceGate(ctx, active, time) {
  ctx.save(); ctx.shadowColor = active ? '#76e5d6' : '#b4c6cf'; ctx.shadowBlur = active ? 18 : 7;
  ctx.fillStyle = '#566c78'; ctx.strokeStyle = active ? '#8df4df' : '#d1dce0'; ctx.lineWidth = 3;
  ctx.fillRect(-21, -20, 7, 42); ctx.fillRect(14, -20, 7, 42); ctx.strokeRect(-21, -20, 42, 42);
  ctx.fillStyle = active ? '#6acdbb' : '#9caeb8';
  ctx.fillRect(-12, active ? -14 : -4, 24, 24); ctx.strokeRect(-12, active ? -14 : -4, 24, 24);
  ctx.strokeStyle = '#d8fbff'; ctx.lineWidth = 2;
  for (let wave = 0; wave < 3; wave += 1) {
    const y = 17 + wave * 5 + Math.sin(time / 260 + wave) * 1.5;
    ctx.beginPath(); ctx.moveTo(-15, y); ctx.quadraticCurveTo(0, y - 4, 15, y); ctx.stroke();
  }
  ctx.restore();
}

function drawPressureValve(ctx, active, time) {
  ctx.save();
  const glow = active ? '#8ef0d2' : '#c1d0d5';
  ctx.shadowColor = glow; ctx.shadowBlur = active ? 20 : 8;
  ctx.strokeStyle = glow; ctx.fillStyle = active ? 'rgba(84,222,184,.24)' : 'rgba(157,181,194,.18)'; ctx.lineWidth = 4;
  ctx.beginPath(); ctx.arc(0, 0, 20, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
  ctx.lineWidth = 4; ctx.lineCap = 'round';
  for (let spoke = 0; spoke < 4; spoke += 1) {
    const angle = spoke * Math.PI / 2 + (active ? time / 1200 : 0);
    ctx.beginPath(); ctx.moveTo(Math.cos(angle) * 5, Math.sin(angle) * 5); ctx.lineTo(Math.cos(angle) * 17, Math.sin(angle) * 17); ctx.stroke();
  }
  ctx.fillStyle = glow; ctx.beginPath(); ctx.arc(0, 0, 5, 0, Math.PI * 2); ctx.fill();
  ctx.restore();
}

function drawStoneWeight(ctx, active) {
  ctx.save(); ctx.shadowColor = active ? '#ffe4a0' : '#a9bec9'; ctx.shadowBlur = active ? 18 : 7;
  ctx.fillStyle = active ? '#8e9d9a' : '#687985'; ctx.strokeStyle = active ? '#f5e1ab' : '#c3d2d8'; ctx.lineWidth = 3;
  ctx.beginPath();
  ctx.moveTo(-22, -13); ctx.lineTo(-11, -21); ctx.lineTo(13, -19); ctx.lineTo(23, -8);
  ctx.lineTo(20, 15); ctx.lineTo(7, 21); ctx.lineTo(-17, 18); ctx.lineTo(-23, 5); ctx.closePath();
  ctx.fill(); ctx.stroke();
  ctx.strokeStyle = '#dce8e7'; ctx.lineWidth = 2;
  ctx.beginPath(); ctx.moveTo(-7, -13); ctx.lineTo(1, -3); ctx.lineTo(-5, 7); ctx.moveTo(1, -3); ctx.lineTo(12, -9); ctx.stroke();
  ctx.restore();
}

function drawPressureCradle(ctx, active) {
  ctx.save(); ctx.shadowColor = active ? '#8df4c7' : '#a9bfce'; ctx.shadowBlur = active ? 22 : 6;
  ctx.fillStyle = active ? 'rgba(93,232,177,.35)' : 'rgba(139,165,180,.2)';
  ctx.strokeStyle = active ? '#a8ffda' : '#a9bfce'; ctx.lineWidth = 3;
  ctx.beginPath(); ctx.moveTo(-36, -7); ctx.lineTo(-26, 13); ctx.lineTo(26, 13); ctx.lineTo(36, -7); ctx.stroke();
  ctx.beginPath(); ctx.ellipse(0, 1, 21, 8, 0, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
  ctx.restore();
}

/** Runtime for data-authored, world-space environmental puzzles. */
export class PuzzleSystem {
  constructor(events = null) {
    this.events = events;
    this.config = null;
    this.devices = [];
    this.states = new Map();
    this.objectPositions = new Map();
    this.schools = [];
    this.processedHuntEventIds = new Set();
    this.predatorPreyRuntime = null;
    this.ecosystemFields = [];
    this.ecosystemObjectVelocities = new Map();
    this.companions = [];
    this.nearbyCompanion = null;
    this.sequenceProgress = 0;
    this.completed = false;
    this.bossWindowMs = 0;
    this.bossStationCooldownMs = 0;
    this.bossStation = null;
    this.bossStationReady = false;
    this.phaseTimes = new Map();
    this.interactHeld = new Map();
    this.sonarHeld = new Map();
    this.callWhistleHeld = new Map();
    this.callPulseHeld = new Map();
    this.callContactHeld = new Map();
    this.callCooldowns = new Map();
    this.callResponseCooldowns = new Map();
    this.callWaves = [];
    this.harmonyCallHistory = [];
    this.harmonyGates = [];
    this.nearby = null;
    this.shadeDeviceIds = new Set();
    this.elapsedMs = 0;
    this.shootableTimers = new Map();
    this.growths = [];
    this.echoTraces = [];
    this.acousticMemoryConfig = null;
    this.acousticMemoryRecords = [];
    this.acousticMemoryPlayback = null;
    this.acousticMemoryWaves = [];
    this.pressureEmitters = [];
    this.pressureRelays = [];
    this.pressureCooldowns = new Map();
    this.pressurePulseMs = new Map();
    this.pressureWarnings = new Map();
    this.pressureObjectVelocities = new Map();
    this.ecosystemObjectVelocities = new Map();
    this.waterObjectVelocities = new Map();
    this.waterSurfaceLevels = new Map();
    this.waterVolumes = [];
    this.pressureFields = [];
    this.thermalFields = [];
    this.thermalControls = [];
    this.thermalExposure = new Map();
    this.kelpFields = [];
    this.kelpContacts = new Set();
    this.iceFloes = [];
    this.iceFloeById = new Map();
    this.iceFloeMotion = new Map();
    this.kelpAnchorHolds = new Map();
    this.kelpAnchors = [];
  }

  start(config = null) {
    this.config = config;
    this.processedHuntEventIds.clear();
    this.predatorPreyRuntime = null;
    this.elapsedMs = 0;
    this.shootableTimers = new Map();
    this.growths = [];
    this.echoTraces = [];
    this.acousticMemoryConfig = null;
    this.acousticMemoryRecords = [];
    this.acousticMemoryPlayback = null;
    this.acousticMemoryWaves = [];
    this.pressureEmitters = [];
    this.pressureCooldowns = new Map();
    this.pressurePulseMs = new Map();
    this.pressureWarnings = new Map();
    this.pressureObjectVelocities = new Map();
    this.waterObjectVelocities = new Map();
    this.waterSurfaceLevels = new Map();
    this.iceFloeMotion = new Map();
    this.kelpAnchorHolds.clear();
    this.kelpAnchors = config?.anchors ?? [];
    this.thermalExposure = new Map();
    this.kelpContacts = new Set();
    this.callWhistleHeld.clear();
    this.callPulseHeld.clear();
    this.callContactHeld.clear();
    this.callCooldowns.clear();
    this.callResponseCooldowns.clear();
    this.callWaves.length = 0;
    this.harmonyCallHistory.length = 0;
    this.harmonyGates = [];
    this.devices = (config?.devices ?? []).map(item => ({ ...item, revealMs: 0, pulseMs: 0 }));
    this.states = new Map(this.devices.map(item => [item.id, defaultDeviceState(item)]));
    this.deviceById = new Map(this.devices.map(item => [item.id, item]));
    const shadeConfig = config?.shade;
    const shadeDeviceIds = shadeConfig?.deviceIds ?? [];
    if (shadeConfig != null && (!shadeConfig || typeof shadeConfig !== 'object' ||
        !Array.isArray(shadeDeviceIds) || shadeDeviceIds.length > 12 ||
        new Set(shadeDeviceIds).size !== shadeDeviceIds.length ||
        shadeDeviceIds.some(id => typeof id !== 'string' || !this.deviceById.get(id)?.shadeInteractable ||
          !['activate'].includes(this.deviceById.get(id).type)))) {
      throw new TypeError('Invalid Norn shade interaction definition');
    }
    this.shadeDeviceIds = new Set(shadeDeviceIds);
    if (this.devices.some(item => item.shadeInteractable != null && typeof item.shadeInteractable !== 'boolean') ||
        this.devices.some(item => item.shootable === true && (
      item.type !== 'activate' || item.pushable || item.external ||
      !Number.isFinite(item.shootRadius ?? 28) || (item.shootRadius ?? 28) < 12 || (item.shootRadius ?? 28) > 80 ||
      (item.temporaryMs != null && (!Number.isFinite(item.temporaryMs) || item.temporaryMs < 500 || item.temporaryMs > 30000))
    )) || this.devices.some(item => item.shootable !== true && item.temporaryMs != null)) {
      throw new TypeError('Invalid shootable puzzle device definition');
    }
    const callIds = new Set(['pulse', 'whistle', 'contact']);
    const invalidCallListener = this.devices.find(item => {
      const listensTo = item.listensTo;
      const hasListener = listensTo != null;
      return (hasListener && (
        !Array.isArray(listensTo) || listensTo.length === 0 || listensTo.length > 3 ||
        new Set(listensTo).size !== listensTo.length || listensTo.some(call => !callIds.has(call)) ||
        !['activate', 'toggle'].includes(item.type) || item.pushable || item.external ||
        !Number.isFinite(item.callRadius ?? 420) || (item.callRadius ?? 420) < 80 || (item.callRadius ?? 420) > 1200 ||
        !Number.isFinite(item.cooldownMs ?? 900) || (item.cooldownMs ?? 900) < 150 || (item.cooldownMs ?? 900) > 10000
      )) || (!hasListener && (item.callRadius != null || item.cooldownMs != null));
    });
    if (invalidCallListener) throw new TypeError(`Invalid call listener definition: ${invalidCallListener.id}`);
    const invalidFieldTarget = this.devices.find(item =>
      item.fieldResponseTags != null && (
        !item.pushable || !Array.isArray(item.fieldResponseTags) || !item.fieldResponseTags.length ||
        item.fieldResponseTags.length > FIELD_RESPONSE_TAGS.length ||
        new Set(item.fieldResponseTags).size !== item.fieldResponseTags.length ||
        item.fieldResponseTags.some(tag => !FIELD_RESPONSE_TAGS.includes(tag)) ||
        (item.fieldResponseTags.includes('field_immune') && item.fieldResponseTags.length > 1)
      )
    );
    if (invalidFieldTarget) throw new TypeError(`Invalid ecosystem field response tags: ${invalidFieldTarget.id}`);
    const invalidLightBlocker = this.devices.find(item =>
      item.blocksLight != null && (typeof item.blocksLight !== 'boolean' || (item.blocksLight && !item.pushable))
    );
    if (invalidLightBlocker) throw new TypeError(`Invalid light-blocking device: ${invalidLightBlocker.id}`);
    this.objectPositions = new Map(this.devices.filter(item => item.pushable).map(item => [item.id, { x: item.x, y: item.y }]));
    const schoolDefinitions = config?.schools ?? [];
    const schoolIds = new Set();
    if (!Array.isArray(schoolDefinitions) || schoolDefinitions.length > 4 || schoolDefinitions.some(school => {
      const invalid = !school || typeof school !== 'object' || typeof school.id !== 'string' || !school.id ||
        schoolIds.has(school.id) || !Number.isFinite(school.x) || !Number.isFinite(school.y) ||
        !Number.isFinite(school.speed) || school.speed <= 0 || school.speed > 260 ||
        (school.responseTags != null && (!Array.isArray(school.responseTags) || school.responseTags.length > FIELD_RESPONSE_TAGS.length ||
          school.responseTags.some(tag => !FIELD_RESPONSE_TAGS.includes(tag)) ||
          new Set(school.responseTags).size !== school.responseTags.length ||
          (school.responseTags.includes('field_immune') && school.responseTags.length > 1))) ||
        (school.route != null && (!Array.isArray(school.route) || school.route.length > 16 ||
          school.route.some(point => !point || !Number.isFinite(point.x) || !Number.isFinite(point.y)))) ||
        (school.routeDevices != null && (!Array.isArray(school.routeDevices) ||
          school.routeDevices.length > (school.route?.length ?? 0) ||
          school.routeDevices.some(id => !this.deviceById.has(id)))) ||
        (school.followPlayerAfterDevice != null && !this.deviceById.has(school.followPlayerAfterDevice)) ||
        (school.holdForDeviceId != null && (!this.deviceById.has(school.holdForDeviceId) ||
          this.deviceById.get(school.holdForDeviceId).type !== 'plate' ||
          this.deviceById.get(school.holdForDeviceId).acceptCreatures !== true)) ||
        (school.lureDeviceId != null && (!this.deviceById.has(school.lureDeviceId) ||
          !['activate', 'toggle'].includes(this.deviceById.get(school.lureDeviceId).type))) ||
        (school.listensTo != null && (!Array.isArray(school.listensTo) || school.listensTo.length !== 1 ||
          school.listensTo[0] !== 'whistle' || !school.route?.length)) ||
        ((school.callRadius != null || school.callDurationMs != null) && !school.listensTo?.includes('whistle')) ||
        !Number.isFinite(school.callRadius ?? 900) || (school.callRadius ?? 900) < 100 || (school.callRadius ?? 900) > 1800 ||
        !Number.isFinite(school.callDurationMs ?? 3200) || (school.callDurationMs ?? 3200) < 500 || (school.callDurationMs ?? 3200) > 8000 ||
        !Number.isFinite(school.lureRadius ?? 900) || (school.lureRadius ?? 900) < 100 || (school.lureRadius ?? 900) > 1800 ||
        !Number.isFinite(school.lureArrivalRadius ?? 36) || (school.lureArrivalRadius ?? 36) < 12 || (school.lureArrivalRadius ?? 36) > 100 ||
        !Number.isFinite(school.currentInfluence ?? 0) || (school.currentInfluence ?? 0) < 0 || (school.currentInfluence ?? 0) > 0.75 ||
        ((school.lureDeviceId != null || (school.currentInfluence ?? 0) > 0) && !school.bounds) ||
        (school.obstacles != null && (!Array.isArray(school.obstacles) || school.obstacles.length > 16 ||
          school.obstacles.some(rect => !rect || !Number.isFinite(rect.x) || !Number.isFinite(rect.y) ||
            !Number.isFinite(rect.w) || rect.w <= 0 || !Number.isFinite(rect.h) || rect.h <= 0))) ||
        (school.bounds != null && (!['minX','maxX','minY','maxY'].every(key => Number.isFinite(school.bounds[key])) ||
          school.bounds.minX > school.bounds.maxX || school.bounds.minY > school.bounds.maxY ||
          school.x < school.bounds.minX || school.x > school.bounds.maxX ||
          school.y < school.bounds.minY || school.y > school.bounds.maxY)) ||
        (school.recovery != null && (!Number.isFinite(school.recovery.x) || !Number.isFinite(school.recovery.y) ||
          (school.bounds && (school.recovery.x < school.bounds.minX || school.recovery.x > school.bounds.maxX ||
            school.recovery.y < school.bounds.minY || school.recovery.y > school.bounds.maxY))));
      const invalidMembers = (school.members != null && (!school.bounds ||
        !Array.isArray(school.members) || school.members.length < 1 || school.members.length > 32 ||
        school.members.some(member => !member || typeof member.id !== 'string' ||
          !/^[a-z0-9][a-z0-9._:-]{0,63}$/.test(member.id) ||
          !Number.isFinite(member.x) || !Number.isFinite(member.y) ||
          member.x < school.bounds.minX || member.x > school.bounds.maxX ||
          member.y < school.bounds.minY || member.y > school.bounds.maxY) ||
        new Set(school.members.map(member => member.id)).size !== school.members.length ||
        !Array.isArray(school.scatterSafePoints) ||
        school.scatterSafePoints.length < school.members.length || school.scatterSafePoints.length > 64 ||
        school.scatterSafePoints.some(point => !point || typeof point.id !== 'string' ||
          !/^[a-z0-9][a-z0-9._:-]{0,63}$/.test(point.id) ||
          !Number.isFinite(point.x) || !Number.isFinite(point.y) ||
          point.x < school.bounds.minX || point.x > school.bounds.maxX ||
          point.y < school.bounds.minY || point.y > school.bounds.maxY) ||
        new Set(school.scatterSafePoints.map(point => point.id)).size !== school.scatterSafePoints.length)) ||
        (school.members == null && school.scatterSafePoints != null) ||
        !Number.isFinite(school.scatterSeconds ?? 1.5) || (school.scatterSeconds ?? 1.5) < 0.1 ||
        (school.scatterSeconds ?? 1.5) > 10 ||
        !Number.isFinite(school.reformSeconds ?? 1) || (school.reformSeconds ?? 1) < 0.1 ||
        (school.reformSeconds ?? 1) > 10 ||
        !Number.isFinite(school.memberSpeed ?? 90) || (school.memberSpeed ?? 90) < 1 ||
        (school.memberSpeed ?? 90) > 260;
      if (!invalid && !invalidMembers) schoolIds.add(school.id);
      return invalid || invalidMembers;
    })) throw new TypeError('Invalid glowfish school definition');
    this.schools = schoolDefinitions.map(school => ({
      ...school, lureSatisfied: false, callFollowMs: 0, callOwnerIndex: null, followingCall: false,
      recovery: { x: school.recovery?.x ?? school.x, y: school.recovery?.y ?? school.y },
      members: school.members?.map(member => ({ ...member })) ?? null,
      homeMembers: school.members?.map(member => ({ ...member })) ?? null,
      scatterState: 'schooling', scatterRemaining: 0, reformRemaining: 0,
      scatterDestinations: new Map()
    }));
    const predatorPrey = config?.predatorPrey ?? null;
    if (predatorPrey != null) {
      if (!predatorPrey || typeof predatorPrey !== 'object' || Array.isArray(predatorPrey) ||
          !Array.isArray(predatorPrey.species) || !Array.isArray(predatorPrey.relationships) ||
          !Array.isArray(predatorPrey.roster) || predatorPrey.roster.length > 256 ||
          !Array.isArray(predatorPrey.bounds) || predatorPrey.bounds.length !== 4 ||
          !predatorPrey.bounds.every(Number.isFinite) ||
          predatorPrey.bounds[2] < predatorPrey.bounds[0] || predatorPrey.bounds[3] < predatorPrey.bounds[1] ||
          (predatorPrey.refuges != null && (!Array.isArray(predatorPrey.refuges) ||
            predatorPrey.refuges.some(rect => !Array.isArray(rect) || rect.length !== 4 ||
              !rect.every(Number.isFinite) || rect[2] < 0 || rect[3] < 0))) ||
          (predatorPrey.occluders != null && (!Array.isArray(predatorPrey.occluders) ||
            predatorPrey.occluders.some(rect => !Array.isArray(rect) || rect.length !== 4 ||
              !rect.every(Number.isFinite) || rect[2] < 0 || rect[3] < 0))) ||
          (predatorPrey.puzzleTags != null && (!Array.isArray(predatorPrey.puzzleTags) ||
            predatorPrey.puzzleTags.some(id => typeof id !== 'string' || !this.deviceById.has(id))))) {
        throw new TypeError('Invalid predator-prey runtime definition');
      }
      const speciesRegistry = createSpeciesRegistry(predatorPrey.species);
      const relationships = createHuntRelationships(predatorPrey.relationships, speciesRegistry);
      const roster = predatorPrey.roster.map(actor =>
        actor && typeof actor === 'object' && !Array.isArray(actor) ? { ...actor } : actor);
      if (roster.some(actor => !actor || typeof actor.id !== 'string' || !actor.id ||
          typeof actor.species_id !== 'string' || !speciesRegistry.has(actor.species_id) ||
          typeof actor.active !== 'boolean' || (actor.huntable != null && typeof actor.huntable !== 'boolean') || !Number.isFinite(actor.x) || !Number.isFinite(actor.y) ||
          actor.x < predatorPrey.bounds[0] || actor.x > predatorPrey.bounds[2] ||
          actor.y < predatorPrey.bounds[1] || actor.y > predatorPrey.bounds[3] ||
          (actor.lifecycleState != null && (!['active', 'fleeing', 'in-refuge', 'consumed',
            'scattered', 'displaced', 'recovering', 'returned'].includes(actor.lifecycleState) ||
            ((actor.lifecycleState === 'consumed' && actor.active !== false) ||
             (actor.lifecycleState !== 'consumed' && actor.lifecycleState !== 'recovering' && actor.active !== true)))) ||
          (actor.recoveryPolicy != null && !['respawn_at_origin', 'return_to_school', 'remain_absent'].includes(actor.recoveryPolicy)) ||
          (actor.origin_x != null && (!Number.isFinite(actor.origin_x) ||
            actor.origin_x < predatorPrey.bounds[0] || actor.origin_x > predatorPrey.bounds[2])) ||
          (actor.origin_y != null && (!Number.isFinite(actor.origin_y) ||
            actor.origin_y < predatorPrey.bounds[1] || actor.origin_y > predatorPrey.bounds[3])) ||
          ((actor.home_x == null) !== (actor.home_y == null)) ||
          (actor.home_x != null && (!Number.isFinite(actor.home_x) || !Number.isFinite(actor.home_y) ||
            actor.home_x < predatorPrey.bounds[0] || actor.home_x > predatorPrey.bounds[2] ||
            actor.home_y < predatorPrey.bounds[1] || actor.home_y > predatorPrey.bounds[3])) ||
          (actor.recoveryRemaining != null && (!Number.isFinite(actor.recoveryRemaining) ||
            actor.recoveryRemaining < 0 || actor.recoveryRemaining > PREY_RECOVERY_DELAY_SECONDS))) ||
          new Set(roster.map(actor => actor.id)).size !== roster.length) {
        throw new TypeError('Invalid predator-prey actor roster');
      }
      if (roster.some(actor => {
        const isPrey = speciesRegistry.get(actor.species_id).ecosystem_role === 'prey';
        return ((actor.origin_x == null) !== (actor.origin_y == null)) ||
          (!isPrey && (actor.recoveryPolicy != null || actor.recoveryRemaining != null)) ||
          (actor.protected === true && actor.recoveryPolicy != null) ||
          (actor.lifecycleState === 'recovering' &&
            (!actor.recoveryPolicy || actor.recoveryPolicy === 'remain_absent' || !Number.isFinite(actor.recoveryRemaining) || actor.recoveryRemaining <= 0)) ||
          (actor.lifecycleState === 'returned' && actor.huntable === false &&
            (!actor.recoveryPolicy || actor.recoveryPolicy === 'remain_absent' ||
             !Number.isFinite(actor.recoveryRemaining) || actor.recoveryRemaining <= 0 ||
             actor.recoveryRemaining > PREY_RECOVERY_GRACE_SECONDS)) ||
          (['consumed', 'scattered', 'displaced'].includes(actor.lifecycleState) &&
            actor.recoveryPolicy != null && actor.recoveryPolicy !== 'remain_absent' &&
            (!Number.isFinite(actor.recoveryRemaining) || actor.recoveryRemaining <= 0));
      })) throw new TypeError('Invalid predator-prey recovery state');
      for (const actor of roster) {
        if (speciesRegistry.get(actor.species_id).ecosystem_role === 'prey') {
          actor.origin_x ??= actor.x;
          actor.origin_y ??= actor.y;
        }
      }
      this.predatorPreyRuntime = {
        speciesRegistry, relationships, roster, bounds: [...predatorPrey.bounds],
        refuges: (predatorPrey.refuges ?? []).map(rect => [...rect]),
        occluders: (predatorPrey.occluders ?? []).map(rect => [...rect]),
        puzzleTags: [...(predatorPrey.puzzleTags ?? [])],
        assignments: [], huntStates: {}, tickId: 0, eventPrefix: config.id
      };
    }
    const fieldDefinitions = config?.ecosystemFields ?? [];
    if (!Array.isArray(fieldDefinitions) || fieldDefinitions.length > 16) {
      throw new TypeError('Invalid ecosystem field definitions');
    }
    this.ecosystemFields = fieldDefinitions.map(createFieldSpec);
    if (new Set(this.ecosystemFields.map(field => field.id)).size !== this.ecosystemFields.length) {
      throw new TypeError('Ecosystem field IDs must be unique');
    }
    const companionIds = new Set();
    const companionDefinitions = config?.companions ?? [];
    if (!Array.isArray(companionDefinitions) || companionDefinitions.length > 4 || companionDefinitions.some(companion => {
      const invalid = !companion || typeof companion !== 'object' || !companion.id || companionIds.has(companion.id) ||
        !Number.isFinite(companion.x) || !Number.isFinite(companion.y) ||
        !Number.isFinite(companion.speed) || companion.speed <= 0 || companion.speed > 260 ||
        !Number.isFinite(companion.followDistance ?? 92) || (companion.followDistance ?? 92) < 20 || (companion.followDistance ?? 92) > 220 ||
        !Number.isFinite(companion.commandRadius ?? 100) || (companion.commandRadius ?? 100) < 40 || (companion.commandRadius ?? 100) > 180 ||
        !Number.isFinite(companion.recoverDistance ?? 1200) || (companion.recoverDistance ?? 1200) < 300 || (companion.recoverDistance ?? 1200) > 3000 ||
        !companion.bounds || !['minX','maxX','minY','maxY'].every(key => Number.isFinite(companion.bounds[key])) ||
        (companion.obstacles != null && (!Array.isArray(companion.obstacles) || companion.obstacles.length > 16 || companion.obstacles.some(rect =>
          !rect || !Number.isFinite(rect.x) || !Number.isFinite(rect.y) || !Number.isFinite(rect.w) || rect.w <= 0 ||
          !Number.isFinite(rect.h) || rect.h <= 0
        ))) ||
        companion.bounds.minX > companion.bounds.maxX || companion.bounds.minY > companion.bounds.maxY ||
        companion.bounds.minX > companion.x || companion.bounds.maxX < companion.x || companion.bounds.minY > companion.y || companion.bounds.maxY < companion.y ||
        !Array.isArray(companion.tasks) || companion.tasks.length > 8 || companion.tasks.some(task => {
          const target = task && this.deviceById.get(task.deviceId);
          return !target || target.type !== 'activate' || target.external || !task.deviceId ||
            (config?.sequence ?? []).includes(task.deviceId) ||
            (task.range != null && (!Number.isFinite(task.range) || task.range < 20 || task.range > 120));
        }) ||
        (companion.recovery != null && (!Number.isFinite(companion.recovery.x) || !Number.isFinite(companion.recovery.y) ||
          companion.recovery.x < companion.bounds.minX || companion.recovery.x > companion.bounds.maxX ||
          companion.recovery.y < companion.bounds.minY || companion.recovery.y > companion.bounds.maxY));
      if (!invalid) companionIds.add(companion.id);
      return invalid;
    })) throw new TypeError('Invalid companion definition');
    this.companions = companionDefinitions.map(companion => ({ ...companion, mode: 'follow', taskIndex: 0, x: companion.x, y: companion.y, recovery: { x: companion.recovery?.x ?? companion.x, y: companion.recovery?.y ?? companion.y } }));
    const entityGroups = config?.entityGroups ?? [];
    const entityGroupIds = new Set();
    if (!Array.isArray(entityGroups) || entityGroups.length > 8 || entityGroups.some(group => {
      const invalid = !group || typeof group !== 'object' || typeof group.id !== 'string' || !group.id ||
        entityGroupIds.has(group.id) || !Array.isArray(group.members) || !group.members.length || group.members.length > 16 ||
        new Set(group.members.map(member => `${member?.type}:${member?.id}`)).size !== group.members.length ||
        group.members.some(member => {
          if (!member || !['school', 'companion', 'object'].includes(member.type) || typeof member.id !== 'string' ||
              !Number.isFinite(member.mass ?? 1) || (member.mass ?? 1) < 0.25 || (member.mass ?? 1) > 4 ||
              !Number.isFinite(member.drag ?? 0) || (member.drag ?? 0) < 0 || (member.drag ?? 0) > 3) return true;
          const entity = member.type === 'school' ? this.schools.find(item => item.id === member.id)
            : member.type === 'companion' ? this.companions.find(item => item.id === member.id)
              : this.deviceById.get(member.id);
          if (!entity || (member.type === 'object' && (!entity.pushable || !entity.bounds))) return true;
          const bounds = entity.bounds;
          if (!bounds || !['minX', 'maxX', 'minY', 'maxY'].every(key => Number.isFinite(bounds[key])) ||
              bounds.minX > bounds.maxX || bounds.minY > bounds.maxY) return true;
          return member.recovery != null && (!Number.isFinite(member.recovery.x) || !Number.isFinite(member.recovery.y) ||
            member.recovery.x < bounds.minX || member.recovery.x > bounds.maxX ||
            member.recovery.y < bounds.minY || member.recovery.y > bounds.maxY);
        });
      if (!invalid) entityGroupIds.add(group.id);
      return invalid;
    })) throw new TypeError('Invalid current entity group definition');
    this.entityGroups = entityGroups;
    this.entityGroupById = new Map(entityGroups.map(group => [group.id, group]));
    this.nearbyCompanion = null;
    this.sequenceProgress = 0;
    this.completed = !config;
    this.bossWindowMs = 0;
    this.bossStationCooldownMs = 0;
    const bossStation = config?.bossStation;
    if (bossStation != null && (!bossStation || typeof bossStation !== 'object' ||
        !Number.isFinite(bossStation.x) || !Number.isFinite(bossStation.y) ||
        !Number.isFinite(bossStation.radius ?? 112) || (bossStation.radius ?? 112) < 48 || (bossStation.radius ?? 112) > 220 ||
        !Number.isFinite(bossStation.windowMs ?? config?.bossWeakness?.windowMs ?? 1800) ||
        (bossStation.windowMs ?? config?.bossWeakness?.windowMs ?? 1800) < 500 || (bossStation.windowMs ?? config?.bossWeakness?.windowMs ?? 1800) > 5000 ||
        !Number.isFinite(bossStation.cooldownMs ?? 2600) || (bossStation.cooldownMs ?? 2600) < 1000 || (bossStation.cooldownMs ?? 2600) > 12000 ||
        typeof (bossStation.label ?? 'Guardian station') !== 'string' ||
        (bossStation.bossId != null && (typeof bossStation.bossId !== 'string' || !bossStation.bossId)) ||
        (bossStation.safeStates != null && (!Array.isArray(bossStation.safeStates) || !bossStation.safeStates.length || bossStation.safeStates.some(value => !['recovery'].includes(value)))) ||
        !Number.isFinite(bossStation.minSafeMs ?? 500) || (bossStation.minSafeMs ?? 500) < 250 || (bossStation.minSafeMs ?? 500) > 1500)) {
      throw new TypeError('Invalid boss station definition');
    }
    this.bossStation = bossStation ?? null;
    this.bossStationReady = false;
    const phases = config?.phases ?? [];
    if (new Set(phases.map(phase => phase.id)).size !== phases.length || phases.some(phase => !phase.id || !Number.isFinite(phase.periodMs) || phase.periodMs <= 0 || !Number.isFinite(phase.activeMs) || phase.activeMs < 0 || phase.activeMs > phase.periodMs || (phase.offsetMs != null && !Number.isFinite(phase.offsetMs)))) {
      throw new TypeError('Invalid puzzle phase definition');
    }
    const currents = config?.currents ?? [];
    if (!Array.isArray(currents) || currents.some(current =>
      !current || ![current.x, current.y, current.w, current.h, current.vx ?? 0, current.vy ?? 0].every(Number.isFinite) ||
      current.w <= 0 || current.h <= 0 || Math.hypot(current.vx ?? 0, current.vy ?? 0) > 320 ||
      (current.surfMultiplier != null &&
        (!Number.isFinite(current.surfMultiplier) || current.surfMultiplier < 1 ||
          current.surfMultiplier > 1.4 || Math.hypot(current.vx ?? 0, current.vy ?? 0) <= 0)) ||
      (current.entityGroupIds != null && (!Array.isArray(current.entityGroupIds) ||
        new Set(current.entityGroupIds).size !== current.entityGroupIds.length ||
        current.entityGroupIds.some(id => !this.entityGroupById.has(id)))) ||
      (current.exclusionZones != null && (!Array.isArray(current.exclusionZones) || current.exclusionZones.length > 16 ||
        current.exclusionZones.some(rect => !rect || ![rect.x, rect.y, rect.w, rect.h].every(Number.isFinite) || rect.w <= 0 || rect.h <= 0))) ||
      (current.entityMaxSpeed != null && (!Number.isFinite(current.entityMaxSpeed) || current.entityMaxSpeed < 10 || current.entityMaxSpeed > 260))
    )) {
      throw new TypeError('Invalid current field definition');
    }
    const anchors = config?.anchors ?? [];
    const anchorIds = new Set();
    if (!Array.isArray(anchors) || anchors.length > 12 || anchors.some(anchor => {
      const invalid = !anchor || typeof anchor !== 'object' || typeof anchor.id !== 'string' || !anchor.id ||
        anchorIds.has(anchor.id) || ![anchor.x, anchor.y].every(Number.isFinite) ||
        !Number.isFinite(anchor.radius ?? 64) || (anchor.radius ?? 64) < 28 || (anchor.radius ?? 64) > 110 ||
        !Number.isFinite(anchor.launchSpeed ?? 230) || (anchor.launchSpeed ?? 230) < 80 || (anchor.launchSpeed ?? 230) > 320 ||
        (anchor.direction != null && (!Number.isFinite(anchor.direction.x) || !Number.isFinite(anchor.direction.y) ||
          Math.hypot(anchor.direction.x, anchor.direction.y) < 0.1 || Math.hypot(anchor.direction.x, anchor.direction.y) > 1.01));
      if (!invalid) anchorIds.add(anchor.id);
      return invalid;
    })) throw new TypeError('Invalid kelp anchor definition');
    const deviceById = this.deviceById;
    const growths = config?.growths ?? [];
    const growthIds = new Set();
    if (!Array.isArray(growths) || growths.length > 12 || growths.some(growth => {
      const controller = growth && deviceById.get(growth.when?.deviceId);
      const invalid = !growth || typeof growth !== 'object' || typeof growth.id !== 'string' || !growth.id || growthIds.has(growth.id) ||
        ![growth.x, growth.y, growth.w, growth.h].every(Number.isFinite) || growth.w <= 0 || growth.w > 700 || growth.h < 8 || growth.h > 80 ||
        !controller?.shootable || growth.when?.value !== true ||
        (growth.oneWay != null && typeof growth.oneWay !== 'boolean');
      if (!invalid) growthIds.add(growth.id);
      return invalid;
    })) throw new TypeError('Invalid coral growth platform definition');
    this.growths = growths.map(growth => ({ ...growth }));
    const waterVolumes = config?.waterVolumes ?? [];
    const waterIds = new Set();
    if (!Array.isArray(waterVolumes) || waterVolumes.length > 8 || waterVolumes.some(volume => {
      const invalid = !volume || typeof volume !== 'object' || !volume.id || waterIds.has(volume.id) ||
        ![volume.x, volume.y, volume.w, volume.h, volume.surfaceY].every(Number.isFinite) ||
        volume.w <= 0 || volume.h <= 0 ||
        volume.surfaceY < volume.y || volume.surfaceY > volume.y + volume.h ||
        (volume.activeSurfaceY != null && (!Number.isFinite(volume.activeSurfaceY) || volume.activeSurfaceY < volume.y || volume.activeSurfaceY > volume.y + volume.h)) ||
        (volume.transitionSpeed != null && (!Number.isFinite(volume.transitionSpeed) || volume.transitionSpeed <= 0 || volume.transitionSpeed > 500)) ||
        (volume.buoyancy != null && (!Number.isFinite(volume.buoyancy) || volume.buoyancy < 0 || volume.buoyancy > 600)) ||
        (volume.drag != null && (!Number.isFinite(volume.drag) || volume.drag < 0 || volume.drag > 5)) ||
        (volume.objectIds != null && (!Array.isArray(volume.objectIds) || new Set(volume.objectIds).size !== volume.objectIds.length || volume.objectIds.some(id => !deviceById.get(id)?.pushable))) ||
        (volume.when?.deviceId && !deviceById.has(volume.when.deviceId)) ||
        (volume.when?.phaseId && !(config?.phases ?? []).some(phase => phase.id === volume.when.phaseId));
      if (!invalid) waterIds.add(volume.id);
      return invalid;
    })) throw new TypeError('Invalid water volume definition');
    this.waterVolumes = waterVolumes;
    this.waterSurfaceLevels = new Map(waterVolumes.map(volume => [volume.id, volume.surfaceY]));

    const iceFloeDefinitions = config?.iceFloes ?? [];
    const iceFloeIds = new Set();
    if (!Array.isArray(iceFloeDefinitions) || iceFloeDefinitions.length > 8 || iceFloeDefinitions.some(floe => {
      const device = floe && this.deviceById.get(floe.id);
      const invalid = !floe || typeof floe !== 'object' || typeof floe.id !== 'string' || !floe.id ||
        iceFloeIds.has(floe.id) || !device || device.type !== 'move' || !device.pushable ||
        !device.bounds || !Number.isFinite(floe.mass ?? 1) || (floe.mass ?? 1) < 0.5 || (floe.mass ?? 1) > 5 ||
        !Number.isFinite(floe.gravity ?? 90) || (floe.gravity ?? 90) < 0 || (floe.gravity ?? 90) > 300 ||
        !Number.isFinite(floe.buoyancy ?? 145) || (floe.buoyancy ?? 145) < 0 || (floe.buoyancy ?? 145) > 400 ||
        !Number.isFinite(floe.drag ?? 1.8) || (floe.drag ?? 1.8) < 0 || (floe.drag ?? 1.8) > 6 ||
        !Number.isFinite(floe.angularDrag ?? 2.4) || (floe.angularDrag ?? 2.4) < 0 || (floe.angularDrag ?? 2.4) > 8 ||
        !Number.isFinite(floe.pushForce ?? 1.15) || (floe.pushForce ?? 1.15) < 0 || (floe.pushForce ?? 1.15) > 4 ||
        !Number.isFinite(floe.currentResponse ?? 0.55) || (floe.currentResponse ?? 0.55) < 0 || (floe.currentResponse ?? 0.55) > 2 ||
        !Number.isFinite(floe.maxSpeed ?? 150) || (floe.maxSpeed ?? 150) < 10 || (floe.maxSpeed ?? 150) > 260 ||
        !Number.isFinite(floe.maxAngularSpeed ?? 1.8) || (floe.maxAngularSpeed ?? 1.8) < 0.1 || (floe.maxAngularSpeed ?? 1.8) > 4 ||
        (floe.recovery != null && (!Number.isFinite(floe.recovery.x) || !Number.isFinite(floe.recovery.y) ||
          floe.recovery.x < device.bounds.minX || floe.recovery.x > device.bounds.maxX ||
          floe.recovery.y < device.bounds.minY || floe.recovery.y > device.bounds.maxY));
      if (!invalid) iceFloeIds.add(floe.id);
      return invalid;
    })) throw new TypeError('Invalid ice floe definition');
    this.iceFloes = iceFloeDefinitions.map(floe => ({ ...floe }));
    this.iceFloeById = new Map(this.iceFloes.map(floe => [floe.id, floe]));
    this.iceFloeMotion = new Map(this.iceFloes.map(floe => [floe.id, {
      vx: 0, vy: 0, angularVelocity: 0, angle: 0
    }]));

    const kelpFields = config?.kelpFields ?? [];
    const kelpIds = new Set();
    if (!Array.isArray(kelpFields) || kelpFields.length > 8 || kelpFields.some(field => {
      const gate = field?.gate;
      const invalid = !field || typeof field !== 'object' || typeof field.id !== 'string' || !field.id || kelpIds.has(field.id) ||
        ![field.x, field.y, field.w, field.h].every(Number.isFinite) || field.w <= 0 || field.h <= 0 ||
        !Number.isFinite(field.growthRate ?? 0.7) || (field.growthRate ?? 0.7) < 0.05 || (field.growthRate ?? 0.7) > 2 ||
        !Number.isFinite(field.initialGrowth ?? 0) || (field.initialGrowth ?? 0) < 0 || (field.initialGrowth ?? 0) > 1 ||
        !Number.isFinite(field.entangleStrength ?? 0.55) || (field.entangleStrength ?? 0.55) < 0 || (field.entangleStrength ?? 0.55) > 1.5 ||
        !Number.isFinite(field.flowResponse ?? 0.65) || (field.flowResponse ?? 0.65) < 0 || (field.flowResponse ?? 0.65) > 1 ||
        (field.when?.deviceId && !deviceById.has(field.when.deviceId)) ||
        (field.when?.phaseId && !(config?.phases ?? []).some(phase => phase.id === field.when.phaseId)) ||
        (field.gate != null && (!gate || ![gate.x, gate.y, gate.w, gate.h].every(Number.isFinite) || gate.w <= 0 || gate.h <= 0 ||
          !Number.isFinite(field.gateThreshold ?? 0.92) || (field.gateThreshold ?? 0.92) < 0.5 || (field.gateThreshold ?? 0.92) > 1));
      if (!invalid) kelpIds.add(field.id);
      return invalid;
    })) throw new TypeError('Invalid kelp field definition');
    this.kelpFields = kelpFields.map(field => ({
      ...field, growth: field.initialGrowth ?? 0, flowX: 0, flowY: 0
    }));

    const pressureFields = config?.pressureFields ?? [];
    const pressureFieldIds = new Set();
    if (!Array.isArray(pressureFields) || pressureFields.length > 8 || pressureFields.some(field => {
      const invalid = !field || typeof field !== 'object' || !field.id || pressureFieldIds.has(field.id) ||
        ![field.x, field.y, field.w, field.h, field.vx, field.vy].every(Number.isFinite) ||
        field.w <= 0 || field.h <= 0 || Math.hypot(field.vx, field.vy) > 320 ||
        (field.strength != null && (!Number.isFinite(field.strength) || field.strength < 0 || field.strength > 2)) ||
        (field.affectsPlayers != null && typeof field.affectsPlayers !== 'boolean') ||
        (field.objectIds != null && (!Array.isArray(field.objectIds) || new Set(field.objectIds).size !== field.objectIds.length || field.objectIds.some(id => {
          const object = deviceById.get(id);
          return !object?.pushable || object.pressureReactive !== true;
        }))) ||
        (field.when?.deviceId && !deviceById.has(field.when.deviceId)) ||
        (field.when?.phaseId && !(config?.phases ?? []).some(phase => phase.id === field.when.phaseId));
      if (!invalid) pressureFieldIds.add(field.id);
      return invalid;
    })) throw new TypeError('Invalid pressure field definition');
    this.pressureFields = pressureFields;
    const thermalFields = config?.thermalFields ?? [];
    const thermalIds = new Set();
    if (!Array.isArray(thermalFields) || thermalFields.length > 8 || thermalFields.some(field => {
      const invalid = !field || typeof field !== 'object' || typeof field.id !== 'string' || !field.id ||
        thermalIds.has(field.id) || ![field.x, field.y, field.w, field.h, field.temperature].every(Number.isFinite) ||
        field.w <= 0 || field.h <= 0 || field.temperature < -100 || field.temperature > 100 ||
        (field.maxExposureMs != null && (!Number.isFinite(field.maxExposureMs) || field.maxExposureMs < 3000 || field.maxExposureMs > 30000)) ||
        (field.recoveryMs != null && (!Number.isFinite(field.recoveryMs) || field.recoveryMs < 500 || field.recoveryMs > 15000)) ||
        (field.label != null && (typeof field.label !== 'string' || field.label.length > 48)) ||
        (field.when?.deviceId && !deviceById.has(field.when.deviceId)) ||
        (field.when?.phaseId && !(config?.phases ?? []).some(phase => phase.id === field.when.phaseId));
      if (!invalid) thermalIds.add(field.id);
      return invalid;
    })) throw new TypeError('Invalid thermal field definition');
    this.thermalFields = thermalFields;
    const thermalControls = config?.thermalControls ?? [];
    const thermalControlIds = new Set();
    if (!Array.isArray(thermalControls) || thermalControls.length > 16 || thermalControls.some(control => {
      const device = control && deviceById.get(control.deviceId);
      const invalid = !control || typeof control !== 'object' || !device || !device.external ||
        !['activate', 'toggle'].includes(device.type) || thermalControlIds.has(control.deviceId) ||
        !['heat', 'cold'].includes(control.mode) ||
        !Number.isFinite(control.activateAt) || !Number.isFinite(control.releaseAt) ||
        (control.mode === 'heat' ? control.releaseAt > control.activateAt : control.releaseAt < control.activateAt) ||
        Math.abs(control.activateAt) > 100 || Math.abs(control.releaseAt) > 100;
      if (!invalid) thermalControlIds.add(control.deviceId);
      return invalid;
    })) throw new TypeError('Invalid thermal control definition');
    this.thermalControls = thermalControls;

    this.phaseTimes = new Map(phases.map(phase => [phase.id, ((phase.offsetMs ?? 0) % phase.periodMs + phase.periodMs) % phase.periodMs]));
    this.plateOccupancy = new Map();
    this.platePlayerOccupancy = new Map();
    this.plateHoldTimes = new Map(this.devices.filter(item => item.type === 'plate').map(item => [item.id, 0]));
    for (const plate of this.devices.filter(item => item.type === 'plate')) {
      const linkedIds = plate.linkedObjects ?? (plate.linkedObject ? [plate.linkedObject] : []);
      if ((plate.linkedObject && plate.linkedObjects) ||
          (plate.linkedObjects != null && !Array.isArray(plate.linkedObjects)) ||
          new Set(linkedIds).size !== linkedIds.length ||
          linkedIds.some(id => !deviceById.get(id)?.pushable) ||
          (plate.requiredCount != null && (!Number.isInteger(plate.requiredCount) || plate.requiredCount < 1 || plate.requiredCount > 8)) ||
          (plate.releaseCount != null && (!Number.isInteger(plate.releaseCount) || plate.releaseCount < 1 ||
            plate.releaseCount > (plate.requiredCount ?? 1))) ||
          (plate.acceptPlayer != null && typeof plate.acceptPlayer !== 'boolean') ||
          (plate.acceptPushable != null && typeof plate.acceptPushable !== 'boolean') ||
          (plate.acceptEnemies != null && typeof plate.acceptEnemies !== 'boolean') ||
          (plate.acceptCreatures != null && typeof plate.acceptCreatures !== 'boolean') ||
          (plate.acceptShade != null && typeof plate.acceptShade !== 'boolean') ||
          (plate.acceptedTags != null && (!Array.isArray(plate.acceptedTags) || plate.acceptedTags.some(tag => typeof tag !== 'string' || !tag))) ||
          (plate.holdMs != null && (!Number.isFinite(plate.holdMs) || plate.holdMs < 0 || plate.holdMs > 10000)) ||
          (plate.latch != null && typeof plate.latch !== 'boolean')) {
        throw new TypeError(`Invalid pressure plate definition: ${plate.id}`);
      }
    }

    const cooperativeGroups = config?.cooperativeGroups ?? [];
    const cooperativeGroupIds = new Set();
    const cooperativeOutputIds = new Set();
    if (!Array.isArray(cooperativeGroups) || cooperativeGroups.length > 8 || cooperativeGroups.some(group => {
      const roles = group?.roles;
      const rolePlateIds = Array.isArray(roles) ? roles.map(role => role?.plateId) : [];
      const roleSlots = Array.isArray(roles) ? roles.map(role => role?.playerIndex) : [];
      const output = group && deviceById.get(group.outputDeviceId);
      const fallback = group?.soloFallbackDeviceId ? deviceById.get(group.soloFallbackDeviceId) : null;
      const invalid = !group || typeof group !== 'object' ||
        !group.id || cooperativeGroupIds.has(group.id) ||
        !Array.isArray(roles) || roles.length !== 2 ||
        new Set(rolePlateIds).size !== roles.length || new Set(roleSlots).size !== roles.length ||
        roles.some(role => !role || !Number.isInteger(role.playerIndex) || role.playerIndex < 0 || role.playerIndex > 1 ||
          !deviceById.get(role.plateId) || deviceById.get(role.plateId).type !== 'plate' ||
          deviceById.get(role.plateId).acceptPlayer === false) ||
        !output || output.type !== 'activate' || output.external !== true ||
        cooperativeOutputIds.has(group.outputDeviceId) ||
        (group.soloFallbackDeviceId != null && (!fallback || !['activate', 'toggle'].includes(fallback.type) || fallback.external === true)) ||
        group.outputDeviceId === group.soloFallbackDeviceId;
      if (!invalid) {
        cooperativeGroupIds.add(group.id);
        cooperativeOutputIds.add(group.outputDeviceId);
      }
      return invalid;
    })) throw new TypeError('Invalid cooperative puzzle role group');
    this.cooperativeGroups = cooperativeGroups.map(group => ({ ...group, roles: group.roles.map(role => ({ ...role })) }));

    const harmonyGates = config?.harmonyGates ?? [];
    const harmonyGateIds = new Set();
    const harmonyOutputIds = new Set();
    if (!Array.isArray(harmonyGates) || harmonyGates.length > 8 || harmonyGates.some(gate => {
      const output = gate && deviceById.get(gate.outputDeviceId);
      const fallback = gate?.soloFallbackDeviceId ? deviceById.get(gate.soloFallbackDeviceId) : null;
      const calls = gate?.calls;
      const invalid = !gate || typeof gate !== 'object' ||
        typeof gate.id !== 'string' || !gate.id || harmonyGateIds.has(gate.id) ||
        !Array.isArray(calls) || calls.length !== 2 || new Set(calls).size !== 2 ||
        calls.some(call => !['whistle', 'pulse', 'contact'].includes(call)) ||
        !Number.isFinite(gate.windowMs) || gate.windowMs < 200 || gate.windowMs > 2000 ||
        !output || output.type !== 'activate' || output.external !== true ||
        harmonyOutputIds.has(gate.outputDeviceId) ||
        (gate.soloFallbackDeviceId != null && (!fallback || !['activate', 'toggle'].includes(fallback.type) || fallback.external === true)) ||
        gate.outputDeviceId === gate.soloFallbackDeviceId;
      if (!invalid) { harmonyGateIds.add(gate.id); harmonyOutputIds.add(gate.outputDeviceId); }
      return invalid;
    })) throw new TypeError('Invalid Orca Voice harmony gate definition');
    this.harmonyGates = harmonyGates.map(gate => ({ ...gate, calls: [...gate.calls] }));

    const magneticFields = config?.magneticFields ?? [];
    const fieldIds = new Set();
    if (!Array.isArray(magneticFields) || magneticFields.some(field => {
      const controller = field && deviceById.get(field.controllerDeviceId);
      const objectIds = field?.objectIds;
      const invalid = !field || typeof field !== 'object' ||
        !field.id || fieldIds.has(field.id) ||
        !controller || controller.type !== 'polarity' ||
        !Number.isFinite(field.x) || !Number.isFinite(field.y) ||
        !Number.isFinite(field.radius) || field.radius <= 0 || field.radius > 2000 ||
        !Number.isFinite(field.strength) || field.strength <= 0 || field.strength > 500 ||
        !Array.isArray(objectIds) || (!objectIds.length && field.affectsPlayers !== true) ||
        (field.affectsPlayers != null && typeof field.affectsPlayers !== 'boolean') ||
        new Set(objectIds).size !== objectIds.length ||
        objectIds.some(id => {
          const object = deviceById.get(id);
          return !object?.pushable || object.magnetic !== true;
        }) ||
        (field.when?.deviceId && !deviceById.has(field.when.deviceId)) ||
        (field.when?.phaseId && !(config?.phases ?? []).some(phase => phase.id === field.when.phaseId));
      if (!invalid) fieldIds.add(field.id);
      return invalid;
    })) {
      throw new TypeError('Invalid magnetic field definition');
    }
    if (this.devices.some(item =>
      item.type === 'polarity' &&
      (!Number.isInteger(this.states.get(item.id)) || this.states.get(item.id) < 0 || this.states.get(item.id) > 2)
    )) {
      throw new TypeError('Invalid magnetic polarity state');
    }
    if (magneticFields.some(field =>
      field.stopRadius != null &&
      (!Number.isFinite(field.stopRadius) || field.stopRadius < 0 || field.stopRadius >= field.radius)
    )) {
      throw new TypeError('Invalid magnetic field stop radius');
    }
    this.magneticFields = magneticFields;

    const pressureEmitters = config?.pressureEmitters ?? [];
    const pressureEmitterIds = new Set();
    if (!Array.isArray(pressureEmitters) || pressureEmitters.length > 12 || pressureEmitters.some(emitter => {
      const controller = emitter && deviceById.get(emitter.deviceId);
      const direction = emitter?.direction;
      const magnitude = direction ? Math.hypot(direction.x, direction.y) : 0;
      const invalid = !emitter || typeof emitter !== 'object' || !emitter.id || pressureEmitterIds.has(emitter.id) ||
        !controller || !['toggle', 'activate'].includes(controller.type) ||
        !Number.isFinite(emitter.x) || !Number.isFinite(emitter.y) ||
        !direction || !Number.isFinite(direction.x) || !Number.isFinite(direction.y) || magnitude < 0.001 ||
        !Number.isFinite(emitter.range) || emitter.range < 80 || emitter.range > 1400 ||
        !Number.isFinite(emitter.strength) || emitter.strength < 40 || emitter.strength > 360 ||
        !Number.isFinite(emitter.halfAngle ?? 0.55) || (emitter.halfAngle ?? 0.55) < 0.1 || (emitter.halfAngle ?? 0.55) > 1.5 ||
        !Number.isFinite(emitter.cooldownMs ?? 900) || (emitter.cooldownMs ?? 900) < 250 || (emitter.cooldownMs ?? 900) > 8000 ||
        !Number.isFinite(emitter.warningMs ?? 350) || (emitter.warningMs ?? 350) < 100 || (emitter.warningMs ?? 350) > 1200 ||
        (emitter.interruptStrength != null && (!Number.isFinite(emitter.interruptStrength) || emitter.interruptStrength < 0 || emitter.interruptStrength > 1)) ||
        (emitter.objectIds != null && (!Array.isArray(emitter.objectIds) || new Set(emitter.objectIds).size !== emitter.objectIds.length || emitter.objectIds.some(id => {
          const object = deviceById.get(id);
          return !object?.pushable || object.pressureReactive !== true;
        }))) ||
        (emitter.affectsPlayers != null && typeof emitter.affectsPlayers !== 'boolean') ||
        (emitter.when?.deviceId && !deviceById.has(emitter.when.deviceId)) ||
        (emitter.when?.phaseId && !(config?.phases ?? []).some(phase => phase.id === emitter.when.phaseId));
      if (!invalid) pressureEmitterIds.add(emitter.id);
      return invalid;
    })) throw new TypeError('Invalid pressure emitter definition');
    this.pressureEmitters = pressureEmitters.map(emitter => ({ ...emitter, direction: { x: emitter.direction.x / Math.hypot(emitter.direction.x, emitter.direction.y), y: emitter.direction.y / Math.hypot(emitter.direction.x, emitter.direction.y) } }));

    const pressureRelays = config?.pressureRelays ?? [];
    const pressureRelayIds = new Set();
    if (!Array.isArray(pressureRelays) || pressureRelays.length > 16 || pressureRelays.some(relay => {
      const emitter = relay && pressureEmitterIds.has(relay.emitterId);
      const direction = relay?.direction;
      const magnitude = direction ? Math.hypot(direction.x, direction.y) : 0;
      const invalid = !relay || typeof relay !== 'object' || !relay.id || pressureRelayIds.has(relay.id) ||
        !emitter || !Number.isFinite(relay.x) || !Number.isFinite(relay.y) ||
        !direction || !Number.isFinite(direction.x) || !Number.isFinite(direction.y) || magnitude < 0.001 ||
        !Number.isFinite(relay.range) || relay.range < 80 || relay.range > 1000 ||
        !Number.isFinite(relay.strengthMultiplier ?? 0.8) || (relay.strengthMultiplier ?? 0.8) < 0.1 || (relay.strengthMultiplier ?? 0.8) > 1.5 ||
        !Number.isFinite(relay.halfAngle ?? 0.5) || (relay.halfAngle ?? 0.5) < 0.1 || (relay.halfAngle ?? 0.5) > 1.5 ||
        (relay.objectIds != null && (!Array.isArray(relay.objectIds) || new Set(relay.objectIds).size !== relay.objectIds.length || relay.objectIds.some(id => {
          const object = deviceById.get(id);
          return !object?.pushable || object.pressureReactive !== true;
        })));
      if (!invalid) pressureRelayIds.add(relay.id);
      return invalid;
    })) throw new TypeError('Invalid pressure relay definition');
    this.pressureRelays = pressureRelays.map(relay => ({
      ...relay,
      direction: { x: relay.direction.x / Math.hypot(relay.direction.x, relay.direction.y), y: relay.direction.y / Math.hypot(relay.direction.x, relay.direction.y) }
    }));

    const acousticSurfaces = config?.echoSurfaces ?? [];
    const surfaceIds = new Set();
    if (!Array.isArray(acousticSurfaces) || acousticSurfaces.length > 64 || acousticSurfaces.some(surface => {
      const invalid = !surface || typeof surface !== 'object' ||
        !surface.id || surfaceIds.has(surface.id) ||
        !Object.hasOwn(ECHO_MATERIAL_PROFILES, surface.material) ||
        !Number.isFinite(surface.x) || !Number.isFinite(surface.y) ||
        !Number.isFinite(surface.w) || surface.w <= 0 ||
        !Number.isFinite(surface.h) || surface.h <= 0 ||
        (surface.reflectivity != null && (!Number.isFinite(surface.reflectivity) || surface.reflectivity < 0.1 || surface.reflectivity > 1)) ||
        (surface.attenuation != null && (!Number.isFinite(surface.attenuation) || surface.attenuation < 0 || surface.attenuation > 0.95)) ||
        (surface.echoDurationMs != null && (!Number.isFinite(surface.echoDurationMs) || surface.echoDurationMs < 250 || surface.echoDurationMs > 4000)) ||
        (surface.blocksEcho != null && typeof surface.blocksEcho !== 'boolean');
      if (!invalid) surfaceIds.add(surface.id);
      return invalid;
    })) throw new TypeError('Invalid acoustic surface definition');

    const echoRelays = config?.echoRelays ?? [];
    const relayIds = new Set();
    if (!Array.isArray(echoRelays) || echoRelays.length > 16 || echoRelays.some(relay => {
      const target = relay && deviceById.get(relay.deviceId);
      const invalid = !relay || typeof relay !== 'object' ||
        !relay.id || relayIds.has(relay.id) ||
        !target?.pushable || target.resonant !== true ||
        !Array.isArray(relay.receiverIds) || relay.receiverIds.length === 0 || relay.receiverIds.length > 8 ||
        new Set(relay.receiverIds).size !== relay.receiverIds.length ||
        relay.receiverIds.some(id => !deviceById.has(id)) ||
        (relay.range != null && (!Number.isFinite(relay.range) || relay.range <= 0 || relay.range > 1200));
      if (!invalid) relayIds.add(relay.id);
      return invalid;
    })) throw new TypeError('Invalid echo relay definition');
    this.echoSurfaces = acousticSurfaces.map(surface => ({ ...surface }));
    this.echoRelays = echoRelays;

    const acousticMemory = config?.acousticMemory ?? null;
    if (acousticMemory != null) {
      const bounds = acousticMemory.bounds;
      const console = acousticMemory.console;
      const solution = acousticMemory.solution;
      const revealDevice = solution && deviceById.get(solution.revealDeviceId);
      const requiredSurfaceIds = solution?.requiredSurfaceIds;
      const memorySurfaceIds = new Set(this.echoSurfaces.map(surface => surface.id));
      const insideBounds = point => point && point.x >= bounds.x && point.x <= bounds.x + bounds.w &&
        point.y >= bounds.y && point.y <= bounds.y + bounds.h;
      const minPulses = solution?.minPulses ?? 2;
      const minDistinctOrigins = solution?.minDistinctOrigins ?? 2;
      const invalid = typeof acousticMemory.id !== 'string' || !acousticMemory.id ||
        !bounds || ![bounds.x, bounds.y, bounds.w, bounds.h].every(Number.isFinite) ||
        bounds.w < 160 || bounds.w > 1400 || bounds.h < 120 || bounds.h > 700 ||
        !console || ![console.x, console.y].every(Number.isFinite) ||
        !Number.isFinite(console.radius ?? 112) || (console.radius ?? 112) < 64 || (console.radius ?? 112) > 180 ||
        !insideBounds(console) ||
        !Number.isInteger(acousticMemory.maxPulses ?? 4) || (acousticMemory.maxPulses ?? 4) < 2 || (acousticMemory.maxPulses ?? 4) > 5 ||
        !Number.isFinite(acousticMemory.replayIntervalMs ?? 650) || (acousticMemory.replayIntervalMs ?? 650) < 250 || (acousticMemory.replayIntervalMs ?? 650) > 2000 ||
        !Number.isInteger(acousticMemory.maxEchoesPerPulse ?? 24) || (acousticMemory.maxEchoesPerPulse ?? 24) < 1 || (acousticMemory.maxEchoesPerPulse ?? 24) > 32 ||
        !solution || !revealDevice || revealDevice.type !== 'activate' || revealDevice.hidden !== true || revealDevice.memoryLocked !== true || revealDevice.external === true ||
        !Array.isArray(requiredSurfaceIds) || requiredSurfaceIds.length < 1 || requiredSurfaceIds.length > 8 ||
        new Set(requiredSurfaceIds).size !== requiredSurfaceIds.length ||
        requiredSurfaceIds.some(id => !memorySurfaceIds.has(id)) ||
        requiredSurfaceIds.some(id => {
          const surface = this.echoSurfaces.find(item => item.id === id);
          return !surface || !insideBounds({ x: surface.x + surface.w / 2, y: surface.y + surface.h / 2 });
        }) ||
        !Number.isInteger(minPulses) || minPulses < 2 || minPulses > (acousticMemory.maxPulses ?? 4) ||
        !Number.isInteger(minDistinctOrigins) || minDistinctOrigins < 2 || minDistinctOrigins > minPulses ||
        !Number.isFinite(solution.minOriginSeparation ?? 220) || (solution.minOriginSeparation ?? 220) < 80 || (solution.minOriginSeparation ?? 220) > 800 ||
        !Number.isFinite(solution.revealMs ?? 9000) || (solution.revealMs ?? 9000) < 1000 || (solution.revealMs ?? 9000) > 15000;
      if (invalid) throw new TypeError(`Invalid acoustic memory chamber definition: ${acousticMemory.id || 'unknown'}`);
    }
    this.acousticMemoryConfig = acousticMemory ? structuredClone(acousticMemory) : null;

    this.interactHeld.clear();
    this.sonarHeld.clear();
    this.callWhistleHeld.clear();
    this.callPulseHeld.clear();
    this.callCooldowns.clear();
    this.callResponseCooldowns.clear();
    this.callWaves.length = 0;
    this.nearby = null;
    this.#refreshCompletion(false);
  }

  isComplete() { return !this.config || this.completed; }

  /** Update a non-interactable device whose state is supplied by another world simulation. */
  setExternalState(deviceId, value) {
    const device = this.devices.find(item => item.id === deviceId && item.external);
    if (!device || typeof value !== 'boolean') return false;
    if (this.states.get(deviceId) === value) return true;
    this.states.set(deviceId, value);
    this.#refreshCompletion(true);
    return true;
  }

  isBossVulnerable() { return !this.config?.bossWeakness || this.bossWindowMs > 0; }

  getProgress() {
    if (!this.config) return { solved: 0, total: 0 };
    const required = this.config.required ?? [];
    return { solved: required.filter(item => this.states.get(item.deviceId) === item.value).length, total: required.length };
  }

  /** World-space rectangles for pushable devices explicitly authored to cast light shadows. */
  getLightOccluders() {
    return this.devices.filter(item => item.pushable && item.blocksLight === true).flatMap(item => {
      const position = this.objectPositions.get(item.id);
      if (!position) return [];
      const w = item.w ?? 48, h = item.h ?? 38;
      return [{ id: item.id, x: position.x - w / 2, y: position.y - h / 2, w, h, blocksLight: true }];
    });
  }

  update(dt, actors = [], bossState = null, sensorEnemies = [], collisionRects = []) {
    if (!this.config) return;
    this.bossWindowMs = Math.max(0, this.bossWindowMs - dt * 1000);
    this.bossStationCooldownMs = Math.max(0, this.bossStationCooldownMs - dt * 1000);
    const stationSafeStates = this.bossStation?.safeStates ?? ['recovery'];
    const minSafeMs = this.bossStation?.minSafeMs ?? 500;
    this.bossStationReady = Boolean(this.completed && this.bossStation && bossState &&
      stationSafeStates.includes(bossState.state) && bossState.remainingMs >= minSafeMs);
    if (this.bossWindowMs > 0 && this.bossStation &&
        (!bossState || !stationSafeStates.includes(bossState.state))) {
      this.bossWindowMs = 0;
      this.events?.emit?.('boss.weakpointClosed', { puzzleId: this.config.id, reason: 'combat-state-changed' });
    }
    for (const phase of this.config.phases ?? []) {
      const elapsed = this.phaseTimes.get(phase.id) ?? 0;
      this.phaseTimes.set(phase.id, (elapsed + dt * 1000) % phase.periodMs);
    }
    this.elapsedMs += dt * 1000;
    this.#updateCallFeedback(dt);
    this.#updateThermal(dt, actors);
    this.#updateKelpFields(dt, actors);
    this.echoTraces = this.echoTraces.map(trace => ({ ...trace, remainingMs: trace.remainingMs - dt * 1000 })).filter(trace => trace.remainingMs > 0);
    this.#updateAcousticMemory(dt);
    for (const item of this.devices) {
      item.revealMs = Math.max(0, item.revealMs - dt * 1000);
      item.pulseMs = Math.max(0, (item.pulseMs ?? 0) - dt * 1000);
    }
    this.#updateShootableTimers(dt);
    this.#hitShootableDevices(actors);
    this.nearby = null;
    this.nearbyCompanion = null;
    for (const actor of actors) {
      const player = actor.player, input = actor.input, index = actor.index ?? 0;
      if (!player || !input) continue;
      const stationCandidate = this.completed && this.bossStation ? this.#bossStationCandidate(player) : null;
      const companion = stationCandidate ? null : this.#nearestCompanion(player);
      if (companion) this.nearbyCompanion = companion;
      const deviceCandidate = stationCandidate ?? (companion ? null : this.#nearest(player));
      const memoryCandidate = !stationCandidate && !companion ? this.#acousticMemoryConsoleCandidate(player) : null;
      const candidate = memoryCandidate && (!deviceCandidate ||
        distance({ x: player.x, y: player.y, w: player.width, h: player.height }, memoryCandidate) <
        distance({ x: player.x, y: player.y, w: player.width, h: player.height }, this.#position(deviceCandidate)))
        ? memoryCandidate : deviceCandidate;
      if (candidate) {
        const d = distance({ x: player.x, y: player.y, w: player.width, h: player.height }, this.#position(candidate));
        const currentD = this.nearby ? distance({ x: player.x, y: player.y, w: player.width, h: player.height }, this.#position(this.nearby)) : Infinity;
        if (d < currentD) this.nearby = candidate;
      }
      const held = Boolean(input.isDown?.('interact') ?? input.interact);
      const anchorClaimed = this.#updateKelpAnchor(actor, held);
      const wasHeld = this.interactHeld.get(index) ?? false;
      if (held && !wasHeld && !anchorClaimed) {
        if (stationCandidate) this.#activateBossStation(player, index, bossState);
        else if (companion) this.#commandCompanion(companion, index);
        else if (candidate?.acousticMemoryConsole) this.#toggleAcousticMemoryPlayback(index);
        else if (!this.completed || (candidate?.memoryLocked && candidate.revealMs > 0)) this.#interact(player, actors);
      }
      this.interactHeld.set(index, held);
      const sonar = Boolean(input.isDown?.('sonar') ?? input.sonar);
      const sonarWasHeld = this.sonarHeld.get(index) ?? false;
      if (sonar && !sonarWasHeld) this.#pulseSonar(player, index);
      this.sonarHeld.set(index, sonar);
      const whistle = Boolean(input.isDown?.('callWhistle') ?? input.callWhistle);
      const whistleWasHeld = this.callWhistleHeld.get(index) ?? false;
      if (whistle && !whistleWasHeld) this.#emitPlayerCall(player, 'whistle', index, actors);
      this.callWhistleHeld.set(index, whistle);
      const pulse = Boolean(input.isDown?.('callPulse') ?? input.callPulse);
      const pulseWasHeld = this.callPulseHeld.get(index) ?? false;
      if (pulse && !pulseWasHeld) this.#emitPlayerCall(player, 'pulse', index, actors);
      this.callPulseHeld.set(index, pulse);
      const contact = Boolean(input.isDown?.('callContact') ?? input.callContact);
      const contactWasHeld = this.callContactHeld.get(index) ?? false;
      if (contact && !contactWasHeld) this.#emitPlayerCall(player, 'contact', index, actors);
      this.callContactHeld.set(index, contact);
    }
    for (const [id, remaining] of this.pressureWarnings) {
      const next = remaining - dt * 1000;
      if (next <= 0) {
        this.pressureWarnings.delete(id);
        const emitter = this.pressureEmitters.find(item => item.id === id);
        if (emitter) this.#firePressureEmitter(emitter, actors);
      } else this.pressureWarnings.set(id, next);
    }
    for (const [id, remaining] of this.pressurePulseMs) {
      const next = Math.max(0, remaining - dt * 1000);
      if (next === 0) this.pressurePulseMs.delete(id); else this.pressurePulseMs.set(id, next);
    }
    this.#updateHarmonyGates(actors);
    this.#updatePredatorPrey(dt, collisionRects);
    this.#updateSchools(dt, actors, collisionRects);
    this.#updateCompanions(dt, actors);
    this.#moveObjects(dt, actors);
    this.#applyCurrents(dt, actors);
    this.#applyWaterVolumes(dt, actors);
    this.#applyPressureFields(dt, actors);
    this.#applyMagneticFields(dt, actors, collisionRects);
    this.#applyEcosystemObjectFields(dt, collisionRects);
    this.#applyPressureObjectForces(dt);
    this.#applyWaterObjectForces(dt);
    this.#updateIceFloes(dt, actors, collisionRects);
    this.#updatePressurePlates(actors, dt, sensorEnemies);
    this.#updateCooperativeGroups(actors);
    this.#refreshCompletion(true);
  }

  #updateCallFeedback(dt) {
    const elapsedMs = Math.max(0, dt) * 1000;
    for (const [index, remainingMs] of this.callCooldowns) {
      const next = remainingMs - elapsedMs;
      if (next <= 0) this.callCooldowns.delete(index);
      else this.callCooldowns.set(index, next);
    }
    for (const [id, remainingMs] of this.callResponseCooldowns) {
      const next = remainingMs - elapsedMs;
      if (next <= 0) this.callResponseCooldowns.delete(id);
      else this.callResponseCooldowns.set(id, next);
    }
    for (let index = this.callWaves.length - 1; index >= 0; index -= 1) {
      const wave = this.callWaves[index];
      wave.remainingMs -= elapsedMs;
      if (wave.remainingMs <= 0) this.callWaves.splice(index, 1);
    }
  }

  #emitPlayerCall(player, call, actorIndex, actors = []) {
    if (this.callCooldowns.has(actorIndex)) return false;
    this.callCooldowns.set(actorIndex, 560);
    const origin = {
      x: player.x + player.width / 2,
      y: player.y + player.height / 2
    };
    if (this.callWaves.length >= 16) this.callWaves.shift();
    this.callWaves.push({
      x: origin.x, y: origin.y, call, playerIndex: actorIndex,
      remainingMs: 720, durationMs: 720
    });
    this.events?.emit?.('player.call', {
      playerIndex: actorIndex, call, x: origin.x, y: origin.y
    });
    this.harmonyCallHistory.push({ playerIndex: actorIndex, call, atMs: this.elapsedMs });
    const longestWindow = this.harmonyGates.reduce((max, gate) => Math.max(max, gate.windowMs), 0);
    this.harmonyCallHistory = this.harmonyCallHistory.filter(item => this.elapsedMs - item.atMs <= longestWindow);

    if (call === 'contact') {
      const rallyRadius = 900;
      let rallied = 0;
      for (const companion of this.companions) {
        if (Math.hypot(companion.x - origin.x, companion.y - origin.y) > rallyRadius) continue;
        companion.mode = 'follow';
        companion.ownerIndex = actorIndex;
        companion.taskIndex = 0;
        rallied += 1;
        this.events?.emit?.('puzzle.companionCommand', {
          puzzleId: this.config.id, companionId: companion.id, mode: 'follow', actorIndex, source: 'contact'
        });
      }
      const partner = actors.find(actor => actor?.player && actor.index !== actorIndex);
      if (partner) {
        const partnerX = partner.player.x + partner.player.width / 2;
        const partnerY = partner.player.y + partner.player.height / 2;
        const distanceToPartner = Math.hypot(partnerX - origin.x, partnerY - origin.y);
        if (distanceToPartner <= rallyRadius) {
          if (this.callWaves.length >= 16) this.callWaves.shift();
          this.callWaves.push({ x: partnerX, y: partnerY, call: 'contact-response', playerIndex: partner.index, remainingMs: 620, durationMs: 620 });
          this.events?.emit?.('player.callHeard', {
            puzzleId: this.config.id, fromPlayerIndex: actorIndex, playerIndex: partner.index,
            x: partnerX, y: partnerY, distance: distanceToPartner
          });
        }
      }
      this.events?.emit?.('player.contactRally', { puzzleId: this.config.id, playerIndex: actorIndex, x: origin.x, y: origin.y, companions: rallied });
      return true;
    }

    if (call === 'whistle') {
      let schoolTarget = null;
      let schoolDistance = Infinity;
      for (const school of this.schools) {
        if (!school.listensTo?.includes('whistle')) continue;
        const schoolDistanceFromCall = Math.hypot(school.x - origin.x, school.y - origin.y);
        if (schoolDistanceFromCall > (school.callRadius ?? 900) || schoolDistanceFromCall >= schoolDistance) continue;
        schoolTarget = school;
        schoolDistance = schoolDistanceFromCall;
      }
      if (schoolTarget) {
        schoolTarget.callOwnerIndex = actorIndex;
        schoolTarget.callFollowMs = schoolTarget.callDurationMs ?? 3200;
        schoolTarget.followingCall = true;
        if (this.callWaves.length >= 16) this.callWaves.shift();
        this.callWaves.push({
          x: schoolTarget.x, y: schoolTarget.y, call: 'whistle-response', playerIndex: actorIndex,
          remainingMs: 620, durationMs: 620
        });
        this.events?.emit?.('puzzle.schoolCalled', {
          puzzleId: this.config.id, schoolId: schoolTarget.id, playerIndex: actorIndex,
          durationMs: schoolTarget.callFollowMs, distance: schoolDistance
        });
        this.events?.emit?.('puzzle.callResponse', {
          puzzleId: this.config.id, schoolId: schoolTarget.id, call, actorIndex, source: 'school'
        });
      }
    }

    let target = null;
    let targetDistance = Infinity;
    for (const item of this.devices) {
      if (!item.listensTo?.includes(call) || !this.#visible(item) ||
          this.callResponseCooldowns.has(item.id)) continue;
      const position = this.#position(item);
      const distanceToDevice = Math.hypot(position.x - origin.x, position.y - origin.y);
      if (distanceToDevice > (item.callRadius ?? 420) || distanceToDevice >= targetDistance) continue;
      target = item;
      targetDistance = distanceToDevice;
    }
    if (!target) return true;
    const unmetRequirement = this.#unmetRequirement(target);
    if (unmetRequirement) {
      this.events?.emit?.('puzzle.hint', {
        puzzleId: this.config.id, deviceId: target.id,
        requiredDeviceId: unmetRequirement.deviceId,
        message: target.blockedHint ?? 'Restore the connected mechanism first.'
      });
      return true;
    }
    const previousState = this.states.get(target.id);
    if (target.type === 'activate' && previousState === true) return true;
    const nextState = target.type === 'toggle' ? !previousState : true;
    this.states.set(target.id, nextState);
    target.pulseMs = 1250;
    this.callResponseCooldowns.set(target.id, target.cooldownMs ?? 900);
    this.events?.emit?.('puzzle.deviceChanged', {
      puzzleId: this.config.id, deviceId: target.id, state: nextState,
      source: 'call', call, actorIndex
    });
    this.events?.emit?.('puzzle.callResponse', {
      puzzleId: this.config.id, deviceId: target.id, call, actorIndex,
      x: target.x, y: target.y
    });
    this.#refreshCompletion(true);
    return true;
  }

  #updateShootableTimers(dt) {
    const elapsedMs = Math.max(0, dt) * 1000;
    for (const [id, remainingMs] of this.shootableTimers) {
      const next = remainingMs - elapsedMs;
      if (next > 0) {
        this.shootableTimers.set(id, next);
        continue;
      }
      this.shootableTimers.delete(id);
      const device = this.deviceById.get(id);
      if (!device || this.states.get(id) !== true) continue;
      this.states.set(id, false);
      device.pulseMs = 900;
      this.events?.emit?.('puzzle.deviceChanged', {
        puzzleId: this.config.id, deviceId: id, state: false, source: 'seedshot-expired'
      });
      this.events?.emit?.('puzzle.seedshotExpired', { puzzleId: this.config.id, deviceId: id });
      this.#refreshCompletion(true);
    }
  }

  #hitShootableDevices(actors) {
    if (this.completed) return;
    for (const actor of actors) {
      const projectiles = actor.player?.projectiles?.items ?? [];
      for (const projectile of projectiles) {
        if (!projectile || projectile.alive === false || projectile.consumed ||
            !Number.isFinite(projectile.x) || !Number.isFinite(projectile.y)) continue;
        const from = {
          x: Number.isFinite(projectile.prevX) ? projectile.prevX : projectile.x,
          y: Number.isFinite(projectile.prevY) ? projectile.prevY : projectile.y
        };
        const to = { x: projectile.x, y: projectile.y };
        let target = null;
        let nearestDistance = Infinity;
        for (const item of this.devices) {
          if (item.shootable !== true || this.states.get(item.id) === true || !this.#visible(item)) continue;
          const position = this.#position(item);
          const radius = (item.shootRadius ?? 28) + (projectile.radius ?? 0);
          const distanceSquared = segmentPointDistanceSquared(position, from, to);
          if (distanceSquared <= radius * radius && distanceSquared < nearestDistance) {
            target = item;
            nearestDistance = distanceSquared;
          }
        }
        if (!target) continue;
        projectile.consumed = true;
        projectile.alive = false;
        const unmetRequirement = this.#unmetRequirement(target);
        if (unmetRequirement) {
          this.events?.emit?.('puzzle.hint', {
            puzzleId: this.config.id,
            deviceId: target.id,
            requiredDeviceId: unmetRequirement.deviceId,
            message: target.blockedHint ?? 'Restore the connected mechanism first.'
          });
          continue;
        }
        this.states.set(target.id, true);
        target.pulseMs = 1250;
        if (target.temporaryMs != null) this.shootableTimers.set(target.id, target.temporaryMs);
        this.events?.emit?.('puzzle.deviceChanged', {
          puzzleId: this.config.id, deviceId: target.id, state: true,
          source: 'seedshot', actorIndex: actor.index ?? 0
        });
        this.events?.emit?.('puzzle.seedshotHit', {
          puzzleId: this.config.id, deviceId: target.id, actorIndex: actor.index ?? 0,
          x: target.x, y: target.y, temporaryMs: target.temporaryMs ?? null
        });
        this.#triggerPressureEmitters(target.id, actors);
        this.#refreshCompletion(true);
      }
    }
  }

  #position(item) { return this.objectPositions.get(item.id) ?? item.stops?.[this.states.get(item.id)] ?? { x: item.x, y: item.y }; }
  #visible(item) { return !item.hidden || item.revealMs > 0 || this.states.get(item.id) === true; }

  #acousticMemoryConsoleCandidate(player) {
    const memory = this.acousticMemoryConfig;
    if (!memory) return null;
    const console = memory.console;
    const candidate = {
      id: `${memory.id}-console`,
      x: console.x, y: console.y,
      radius: console.radius ?? 112,
      type: 'memory-console',
      acousticMemoryConsole: true
    };
    return distance({ x: player.x, y: player.y, w: player.width, h: player.height }, candidate) <= candidate.radius
      ? candidate : null;
  }

  #toggleAcousticMemoryPlayback(actorIndex = 0) {
    if (this.acousticMemoryPlayback) {
      const memoryId = this.acousticMemoryConfig?.id;
      this.acousticMemoryPlayback = null;
      this.acousticMemoryWaves.length = 0;
      this.echoTraces = this.echoTraces.filter(trace => trace.memoryReplay !== true);
      this.events?.emit?.('puzzle.acousticMemoryPlaybackCancelled', {
        puzzleId: this.config.id, memoryId, actorIndex
      });
      return true;
    }
    return this.#startAcousticMemoryPlayback(actorIndex);
  }

  #startAcousticMemoryPlayback(actorIndex = 0) {
    if (!this.acousticMemoryConfig || this.acousticMemoryPlayback) return false;
    const minPulses = this.acousticMemoryConfig.solution.minPulses ?? 2;
    if (this.acousticMemoryRecords.length < minPulses) {
      this.events?.emit?.('puzzle.hint', {
        puzzleId: this.config.id, memoryId: this.acousticMemoryConfig.id,
        message: `Record at least ${minPulses} sonar pulses from different positions before replaying the chamber memory.`
      });
      return false;
    }
    const pulses = this.acousticMemoryRecords.map(record => ({
      ...record, echoes: record.echoes.map(echo => ({ ...echo }))
    }));
    this.acousticMemoryPlayback = {
      actorIndex, pulses, elapsedMs: 0, nextIndex: 0,
      nextPulseAtMs: 0, lastPulseAtMs: null
    };
    this.acousticMemoryWaves.length = 0;
    this.events?.emit?.('puzzle.acousticMemoryPlaybackStarted', {
      puzzleId: this.config.id, memoryId: this.acousticMemoryConfig.id,
      actorIndex, pulseCount: pulses.length
    });
    return true;
  }

  #updateAcousticMemory(dt) {
    const memory = this.acousticMemoryConfig;
    const playback = this.acousticMemoryPlayback;
    if (!memory || !playback) {
      this.acousticMemoryWaves = this.acousticMemoryWaves
        .map(wave => ({ ...wave, remainingMs: wave.remainingMs - dt * 1000 }))
        .filter(wave => wave.remainingMs > 0);
      return;
    }
    playback.elapsedMs += dt * 1000;
    this.acousticMemoryWaves = this.acousticMemoryWaves
      .map(wave => ({ ...wave, remainingMs: wave.remainingMs - dt * 1000 }))
      .filter(wave => wave.remainingMs > 0);
    const interval = memory.replayIntervalMs ?? 650;
    if (playback.nextIndex < playback.pulses.length && playback.elapsedMs >= playback.nextPulseAtMs) {
      const pulseIndex = playback.nextIndex;
      const pulse = playback.pulses[pulseIndex];
      this.acousticMemoryWaves.push({
        x: pulse.x, y: pulse.y, range: pulse.range,
        playerIndex: pulse.playerIndex, remainingMs: 1250
      });
      for (const echo of pulse.echoes) {
        this.echoTraces.push({
          x1: echo.x1, y1: echo.y1, x2: echo.x2, y2: echo.y2,
          signature: echo.signature, intensity: echo.intensity,
          remainingMs: 1800, memoryReplay: true
        });
      }
      if (this.echoTraces.length > 256) this.echoTraces.splice(0, this.echoTraces.length - 256);
      this.events?.emit?.('puzzle.acousticMemoryPulseReplayed', {
        puzzleId: this.config.id, memoryId: memory.id, pulseIndex,
        playerIndex: pulse.playerIndex, originX: pulse.x, originY: pulse.y,
        range: pulse.range, echoCount: pulse.echoes.length
      });
      playback.lastPulseAtMs = playback.elapsedMs;
      playback.nextPulseAtMs = playback.elapsedMs + interval;
      playback.nextIndex += 1;
    }
    if (playback.nextIndex >= playback.pulses.length &&
        Number.isFinite(playback.lastPulseAtMs) &&
        playback.elapsedMs >= playback.lastPulseAtMs + 1250) {
      const solved = this.#evaluateAcousticMemory(playback.pulses);
      this.events?.emit?.('puzzle.acousticMemoryPlaybackCompleted', {
        puzzleId: this.config.id, memoryId: memory.id, solved,
        pulseCount: playback.pulses.length
      });
      this.acousticMemoryPlayback = null;
    }
  }

  #evaluateAcousticMemory(pulses) {
    const memory = this.acousticMemoryConfig;
    const solution = memory?.solution;
    if (!solution) return false;
    const echoes = new Set(pulses.flatMap(pulse => pulse.echoes.map(echo => echo.surfaceId)));
    if (!solution.requiredSurfaceIds.every(id => echoes.has(id)) ||
        pulses.length < (solution.minPulses ?? 2)) return false;
    const minSeparation = solution.minOriginSeparation ?? 220;
    const distinctOrigins = [];
    for (const pulse of pulses) {
      if (!distinctOrigins.some(origin => Math.hypot(origin.x - pulse.x, origin.y - pulse.y) < minSeparation)) {
        distinctOrigins.push(pulse);
      }
    }
    if (distinctOrigins.length < (solution.minDistinctOrigins ?? 2)) return false;
    const device = this.deviceById.get(solution.revealDeviceId);
    if (!device) return false;
    const position = this.#position(device);
    device.revealMs = Math.max(device.revealMs ?? 0, solution.revealMs ?? 9000);
    this.events?.emit?.('puzzle.sonarTarget', {
      puzzleId: this.config.id, x: position.x, y: position.y,
      originX: memory.console.x, originY: memory.console.y,
      range: memory.bounds.w, intensity: 1, source: 'memory'
    });
    this.events?.emit?.('puzzle.acousticMemorySolved', {
      puzzleId: this.config.id, memoryId: memory.id, deviceId: device.id,
      pulseCount: pulses.length, distinctOrigins: distinctOrigins.length
    });
    return true;
  }

  #phaseActive(id) {
    const phase = this.config?.phases?.find(item => item.id === id);
    return Boolean(phase && (this.phaseTimes.get(id) ?? 0) < phase.activeMs);
  }

  #conditionMet(condition) {
    if (!condition) return true;
    if (condition.phaseId) return this.#phaseActive(condition.phaseId) === (condition.active ?? true);
    return this.states.get(condition.deviceId) === condition.value;
  }

  #nearest(player) {
    let best = null, bestDistance = Infinity;
    for (const item of this.devices) {
      if (item.type === 'plate' || item.external || item.shootable === true ||
          item.listensTo?.length || !this.#visible(item)) continue;
      const d = distance({ x: player.x, y: player.y, w: player.width, h: player.height }, this.#position(item));
      if (d <= (this.config.interactionRadius ?? 112) && d < bestDistance) { best = item; bestDistance = d; }
    }
    return best;
  }

  #bossStationCandidate(player) {
    const station = this.bossStation;
    if (!station) return null;
    const candidate = { id: 'boss-station', x: station.x, y: station.y, label: station.label ?? 'Guardian station' };
    return distance({ x: player.x, y: player.y, w: player.width, h: player.height }, candidate) <= (station.radius ?? 112) ? candidate : null;
  }

  #activateBossStation(player, actorIndex, bossState) {
    const candidate = this.#bossStationCandidate(player);
    if (!candidate) return false;
    const station = this.bossStation;
    const safeStates = station.safeStates ?? ['recovery'];
    const minSafeMs = station.minSafeMs ?? 500;
    if (!bossState || (station.bossId && bossState.bossId !== station.bossId) ||
        !safeStates.includes(bossState.state) || bossState.remainingMs < minSafeMs) {
      this.events?.emit?.('puzzle.hint', {
        puzzleId: this.config.id, deviceId: candidate.id,
        message: 'Wait for the guardian to finish its attack and recover.'
      });
      return false;
    }
    if (this.bossStationCooldownMs > 0) {
      this.events?.emit?.('puzzle.hint', {
        puzzleId: this.config.id, deviceId: candidate.id,
        message: 'The guardian station is recharging.'
      });
      return false;
    }
    this.bossWindowMs = Math.min(
      station.windowMs ?? this.config.bossWeakness?.windowMs ?? 1800,
      bossState.remainingMs
    );
    this.bossStationCooldownMs = station.cooldownMs ?? Math.max(2600, this.bossWindowMs);
    const payload = {
      puzzleId: this.config.id, stationId: station.id ?? 'guardian-station',
      actorIndex, windowMs: this.bossWindowMs,
      label: this.config.bossWeakness?.label ?? station.label ?? 'Guardian core exposed'
    };
    this.events?.emit?.('boss.stationActivated', payload);
    this.events?.emit?.('boss.weakpointExposed', payload);
    return true;
  }

  #nearestCompanion(player) {
    let best = null, bestDistance = Infinity;
    for (const companion of this.companions) {
      const d = Math.hypot(player.x + player.width / 2 - companion.x, player.y + player.height / 2 - companion.y);
      if (d <= (companion.commandRadius ?? 100) && d < bestDistance) { best = companion; bestDistance = d; }
    }
    return best;
  }

  #commandCompanion(companion, actorIndex) {
    const modes = ['follow', 'wait', 'assist'];
    companion.mode = modes[(modes.indexOf(companion.mode) + 1) % modes.length];
    companion.ownerIndex = actorIndex;
    if (companion.mode === 'wait') { companion.waitX = companion.x; companion.waitY = companion.y; }
    this.events?.emit?.('puzzle.companionCommand', { puzzleId: this.config.id, companionId: companion.id, mode: companion.mode, actorIndex });
  }

  #updateCompanions(dt, actors) {
    for (const companion of this.companions) {
      const owner = actors.find(actor => actor.index === companion.ownerIndex && actor.player) ?? actors.find(actor => actor.player);
      const player = owner?.player;
      if (!player) continue;
      const separation = Math.hypot(player.x + player.width / 2 - companion.x, player.y + player.height / 2 - companion.y);
      if (separation > (companion.recoverDistance ?? 1200)) {
        companion.x = companion.recovery.x; companion.y = companion.recovery.y;
        companion.mode = 'follow'; companion.taskIndex = 0;
        this.events?.emit?.('puzzle.companionRecovered', { puzzleId: this.config.id, companionId: companion.id });
      }
      let target = null;
      if (companion.mode === 'follow') {
        const facing = player.facing ?? (player.vx < 0 ? -1 : 1);
        target = { x: player.x + player.width / 2 - facing * (companion.followDistance ?? 92), y: player.y + player.height / 2 + (companion.followHeight ?? -18) };
      } else if (companion.mode === 'wait') target = { x: companion.waitX ?? companion.x, y: companion.waitY ?? companion.y };
      else if (companion.mode === 'assist') {
        while (companion.taskIndex < companion.tasks.length && this.states.get(companion.tasks[companion.taskIndex].deviceId) === true) companion.taskIndex += 1;
        const task = companion.tasks[companion.taskIndex];
        if (!task) { companion.mode = 'follow'; continue; }
        const device = this.deviceById.get(task.deviceId), position = this.#position(device);
        target = { x: position.x, y: position.y };
        if (Math.hypot(target.x - companion.x, target.y - companion.y) <= (task.range ?? 44) && !this.#unmetRequirement(device) && (!device.requiresSequence || this.sequenceProgress >= (this.config.sequence?.length ?? 0))) {
          this.states.set(device.id, true); device.pulseMs = 1250;
          this.events?.emit?.('puzzle.deviceChanged', { puzzleId: this.config.id, deviceId: device.id, state: true, source: 'companion' });
          this.#refreshCompletion(true); companion.taskIndex += 1;
          if (companion.taskIndex >= companion.tasks.length) companion.mode = 'follow';
        }
      }
      if (!target) continue;
      target.x = Math.max(companion.bounds.minX, Math.min(companion.bounds.maxX, target.x));
      target.y = Math.max(companion.bounds.minY, Math.min(companion.bounds.maxY, target.y));
      target = companionWaypoint(companion, target);
      const dx = target.x - companion.x, dy = target.y - companion.y, length = Math.hypot(dx, dy);
      const step = companion.speed * Math.max(0, Math.min(dt, 0.1));
      if (length <= step || length < 1) { companion.x = target.x; companion.y = target.y; }
      else { companion.x += dx / length * step; companion.y += dy / length * step; }
    }
  }

  #unmetRequirement(item) {
    return (item.requiresDevices ?? []).find(requirement =>
      this.states.get(requirement.deviceId) !== requirement.value
    );
  }

  #interact(player, actors = [{ player }]) {
    const item = this.#nearest(player);
    this.nearby = item;
    if (!item || (this.completed && !(item.memoryLocked && item.revealMs > 0))) return;
    const unmetRequirement = this.#unmetRequirement(item);
    if (unmetRequirement) {
      this.events?.emit?.('puzzle.hint', {
        puzzleId: this.config.id,
        deviceId: item.id,
        requiredDeviceId: unmetRequirement.deviceId,
        message: item.blockedHint ?? 'Restore the connected mechanism first.'
      });
      return;
    }
    if (item.pushable) {
      this.events?.emit?.('puzzle.hint', { puzzleId: this.config.id, deviceId: item.id, message: this.iceFloeById.has(item.id) ? 'Swim into the ice floe to push it.' : 'Swim into the stone to push it.' });
      return;
    }
    if (item.requiresSequence && this.sequenceProgress < (this.config.sequence?.length ?? 0)) {
      this.events?.emit?.('puzzle.hint', { puzzleId: this.config.id, message: 'Follow the garden sequence first.' });
      return;
    }
    const previousState = this.states.get(item.id);
    const order = this.config.sequence ?? [];
    if (order.includes(item.id) && item.id !== order[this.sequenceProgress]) {
      this.sequenceProgress = 0;
      for (const id of order) this.states.set(id, false);
      this.events?.emit?.('puzzle.sequenceReset', { puzzleId: this.config.id, deviceId: item.id });
      return;
    }
    const actorIndex = actors.find(actor => actor?.player === player)?.index ?? 0;
    this.events?.emit?.('puzzle.deviceInteracted', {
      puzzleId: this.config.id, deviceId: item.id, playerIndex: actorIndex
    });
    if (order.includes(item.id)) {
      this.sequenceProgress += 1;
      this.states.set(item.id, true);
    } else if (item.type === 'toggle') this.states.set(item.id, !this.states.get(item.id));
    else if (item.type === 'activate') this.states.set(item.id, true);
    else if (item.type === 'polarity') this.states.set(item.id, (this.states.get(item.id) + 1) % 3);
    else if (item.type === 'rotate') this.states.set(item.id, (this.states.get(item.id) + 1) % 4);
    else if (item.type === 'move') this.states.set(item.id, (this.states.get(item.id) + 1) % (item.positions ?? item.stops?.length ?? 3));
    item.pulseMs = 1250;
    this.events?.emit?.('puzzle.deviceChanged', { puzzleId: this.config.id, deviceId: item.id, state: this.states.get(item.id) });
    if (this.states.get(item.id) === true && previousState !== true) this.#triggerPressureEmitters(item.id, actors);
    this.#refreshCompletion(true);
  }

  /** Apply only an authored, allowlisted activation recorded by a shade. */
  interactFromShade(deviceId, actor, ownerIndex = 0) {
    if (!this.config || this.completed || !this.shadeDeviceIds.has(deviceId) ||
        !actor || ![actor.x, actor.y, actor.width, actor.height].every(Number.isFinite)) return false;
    const item = this.deviceById.get(deviceId);
    if (!item || item.shadeInteractable !== true || item.type !== 'activate' ||
        item.pushable || item.external ||
        this.#unmetRequirement(item) || (item.requiresSequence && this.sequenceProgress < (this.config.sequence?.length ?? 0))) {
      return false;
    }
    const order = this.config.sequence ?? [];
    const wasActive = this.states.get(deviceId) === true;
    if (!wasActive && order.includes(deviceId) && order[this.sequenceProgress] !== deviceId) return false;
    const position = this.#position(item);
    const radius = this.config.interactionRadius ?? 112;
    const actorX = actor.x + actor.width / 2, actorY = actor.y + actor.height / 2;
    if (Math.hypot(position.x - actorX, position.y - actorY) > radius) return false;
    if (!wasActive) {
      if (order.includes(deviceId)) this.sequenceProgress += 1;
      this.states.set(deviceId, true);
      this.events?.emit?.('puzzle.deviceChanged', {
        puzzleId: this.config.id, deviceId, state: true, source: 'norns-shade', playerIndex: ownerIndex
      });
    }
    item.pulseMs = 1250;
    this.events?.emit?.('puzzle.shadeInteracted', {
      puzzleId: this.config.id, deviceId, playerIndex: ownerIndex
    });
    this.#refreshCompletion(true);
    return true;
  }

  #insidePressureCone(emitter, target) {
    const dx = target.x - emitter.x, dy = target.y - emitter.y;
    const distanceToTarget = Math.hypot(dx, dy);
    if (distanceToTarget > emitter.range) return false;
    if (distanceToTarget < 1) return true;
    const dot = (dx * emitter.direction.x + dy * emitter.direction.y) / distanceToTarget;
    return dot >= Math.cos(emitter.halfAngle ?? 0.55);
  }

  #triggerPressureEmitters(deviceId, actors) {
    for (const emitter of this.pressureEmitters) {
      if (emitter.deviceId !== deviceId || !this.#conditionMet(emitter.when)) continue;
      const last = this.pressureCooldowns.get(emitter.id) ?? -Infinity;
      if (this.elapsedMs - last < (emitter.cooldownMs ?? 900)) continue;
      this.pressureCooldowns.set(emitter.id, this.elapsedMs);
      const warningMs = emitter.warningMs ?? 350;
      this.pressureWarnings.set(emitter.id, warningMs);
      this.events?.emit?.('puzzle.pressureWarning', {
        puzzleId: this.config.id, emitterId: emitter.id, deviceId,
        x: emitter.x, y: emitter.y, range: emitter.range,
        direction: { ...emitter.direction }, warningMs
      });
    }
  }

  #firePressureEmitter(emitter, actors) {
    if (this.states.get(emitter.deviceId) !== true || !this.#conditionMet(emitter.when)) return;
    this.pressurePulseMs.set(emitter.id, 260);
    this.#applyPressurePulse(emitter, actors, emitter.id, emitter.strength);
    for (const relay of this.pressureRelays.filter(item => item.emitterId === emitter.id)) {
      if (!this.#insidePressureCone(emitter, { x: relay.x, y: relay.y })) continue;
      const strength = emitter.strength * (relay.strengthMultiplier ?? 0.8);
      this.pressurePulseMs.set(relay.id, 260);
      this.#applyPressurePulse({ ...relay, interruptStrength: emitter.interruptStrength }, actors, emitter.id, strength, relay.id);
    }
  }

  #applyPressurePulse(source, actors, emitterId, strength, relayId = null) {
    let affectedPlayers = 0, affectedObjects = 0;
    if (source.affectsPlayers !== false) {
      for (const actor of actors) {
        const player = actor.player;
        if (!player) continue;
        const target = { x: player.x + player.width / 2, y: player.y + player.height / 2 };
        if (!this.#insidePressureCone(source, target)) continue;
        player.vx = Math.max(-360, Math.min(360, player.vx + source.direction.x * strength));
        player.vy = Math.max(-300, Math.min(300, player.vy + source.direction.y * strength));
        affectedPlayers += 1;
      }
    }
    for (const id of source.objectIds ?? []) {
      const item = this.deviceById.get(id), position = this.objectPositions.get(id);
      if (!item || !position || this.#unmetRequirement(item) || !this.#insidePressureCone(source, position)) continue;
      const floeMotion = this.iceFloeMotion.get(id);
      if (floeMotion) {
        floeMotion.vx = Math.max(-260, Math.min(260, floeMotion.vx + source.direction.x * strength));
        floeMotion.vy = Math.max(-220, Math.min(220, floeMotion.vy + source.direction.y * strength));
        affectedObjects += 1;
        continue;
      }
      const velocity = this.pressureObjectVelocities.get(id) ?? { x: 0, y: 0 };
      velocity.x = Math.max(-360, Math.min(360, velocity.x + source.direction.x * strength));
      velocity.y = Math.max(-300, Math.min(300, velocity.y + source.direction.y * strength));
      this.pressureObjectVelocities.set(id, velocity);
      affectedObjects += 1;
    }
    this.events?.emit?.('puzzle.pressureBurst', {
      puzzleId: this.config.id, emitterId, relayId, deviceId: source.deviceId,
      x: source.x, y: source.y, range: source.range, halfAngle: source.halfAngle ?? 0.55,
      affectedPlayers, affectedObjects, direction: { ...source.direction }, strength,
      interruptStrength: source.interruptStrength ?? 1
    });
  }

  #applyPressureObjectForces(dt) {
    for (const [id, velocity] of this.pressureObjectVelocities) {
      const item = this.deviceById.get(id), position = this.objectPositions.get(id);
      if (!item || !position) { this.pressureObjectVelocities.delete(id); continue; }
      const bounds = item.bounds ?? { minX: item.x - 280, maxX: item.x + 420, minY: item.y - 100, maxY: item.y + 100 };
      const step = Math.max(0, Math.min(dt, 0.05));
      const nextX = position.x + velocity.x * step, nextY = position.y + velocity.y * step;
      position.x = Math.max(bounds.minX, Math.min(bounds.maxX, nextX));
      position.y = Math.max(bounds.minY, Math.min(bounds.maxY, nextY));
      const damping = Math.exp(-0.9 * step);
      velocity.x *= damping; velocity.y *= damping;
      if (Math.hypot(velocity.x, velocity.y) < 8 || position.x !== nextX || position.y !== nextY) this.pressureObjectVelocities.delete(id);
      else this.pressureObjectVelocities.set(id, velocity);
      this.#syncObjectState(item);
    }
  }

  #pulseSonar(player, playerIndex = 0) {
    const range = this.config.sonarRange ?? 680;
    let revealed = 0;
    let bossWindowOpened = false;
    if (this.completed && this.config.bossWeakness && !this.bossStation) {
      this.bossWindowMs = this.config.bossWeakness.windowMs ?? 1800;
      bossWindowOpened = true;
      this.events?.emit?.('boss.weakpointExposed', { puzzleId: this.config.id, windowMs: this.bossWindowMs, label: this.config.bossWeakness.label ?? 'Weak point exposed' });
    }
    const origin = { x: player.x + player.width / 2, y: player.y + player.height / 2 };
    const memory = this.acousticMemoryConfig;
    const memoryBounds = memory?.bounds;
    const memoryRecord = memory && !this.acousticMemoryPlayback && memoryBounds && origin.x >= memoryBounds.x && origin.x <= memoryBounds.x + memoryBounds.w &&
      origin.y >= memoryBounds.y && origin.y <= memoryBounds.y + memoryBounds.h
      ? { playerIndex, x: origin.x, y: origin.y, range, recordedAtMs: this.elapsedMs, echoes: [] }
      : null;
    this.events?.emit?.('player.sonarPulse', { puzzleId: this.config.id, playerIndex, originX: origin.x, originY: origin.y, range });
    for (const item of this.devices) {
      const target = this.#position(item);
      if (!item.hidden || (item.memoryLocked && (item.revealMs ?? 0) <= 0) ||
          distance({ x: player.x, y: player.y, w: player.width, h: player.height }, target) > range ||
          this.#echoBlocked(origin, target, null)) continue;
      const transmission = this.#echoAttenuation(origin, target, null);
      if (transmission < 0.16) continue;
      item.revealMs = Math.max(item.revealMs ?? 0, 4200 * transmission);
      revealed += 1;
      this.events?.emit?.('puzzle.sonarTarget', {
        puzzleId: this.config.id, x: target.x, y: target.y,
        originX: origin.x, originY: origin.y, range, intensity: transmission, source: 'device'
      });
    }
    let echoes = 0, relayed = 0;
    const surfaces = [...(this.echoSurfaces ?? [])].sort((a, b) =>
      Math.hypot(a.x + a.w / 2 - origin.x, a.y + a.h / 2 - origin.y) -
      Math.hypot(b.x + b.w / 2 - origin.x, b.y + b.h / 2 - origin.y));
    for (const surface of surfaces) {
      const target = { x: surface.x + surface.w / 2, y: surface.y + surface.h / 2 };
      if (Math.hypot(target.x - origin.x, target.y - origin.y) > range ||
          this.#echoBlocked(origin, target, surface.id)) continue;
      const profile = ECHO_MATERIAL_PROFILES[surface.material];
      const intensity = (surface.reflectivity ?? profile.reflectivity) * this.#echoAttenuation(origin, target, surface.id);
      if (intensity < 0.08) continue;
      const duration = (surface.echoDurationMs ?? profile.durationMs) * Math.max(0.35, intensity);
      this.echoTraces.push({
        x1: origin.x, y1: origin.y, x2: target.x, y2: target.y,
        signature: profile.signature, intensity, remainingMs: duration
      });
      if (memoryRecord && target.x >= memoryBounds.x && target.x <= memoryBounds.x + memoryBounds.w &&
          target.y >= memoryBounds.y && target.y <= memoryBounds.y + memoryBounds.h &&
          memoryRecord.echoes.length < (memory.maxEchoesPerPulse ?? 24)) {
        memoryRecord.echoes.push({
          surfaceId: surface.id, x1: origin.x, y1: origin.y, x2: target.x, y2: target.y,
          signature: profile.signature, intensity
        });
      }
      echoes += 1;
    }
    for (const relay of this.echoRelays ?? []) {
      const relayDevice = this.deviceById.get(relay.deviceId);
      const relayPosition = this.#position(relayDevice);
      if (Math.hypot(relayPosition.x - origin.x, relayPosition.y - origin.y) > (relay.range ?? range) ||
          this.#echoBlocked(origin, relayPosition, null)) continue;
      const outbound = this.#echoAttenuation(origin, relayPosition, null);
      for (const receiverId of relay.receiverIds) {
        const receiver = this.deviceById.get(receiverId);
        const target = this.#position(receiver);
        if (Math.hypot(target.x - relayPosition.x, target.y - relayPosition.y) > (relay.range ?? range) ||
            this.#echoBlocked(relayPosition, target, null)) continue;
        const intensity = outbound * this.#echoAttenuation(relayPosition, target, null);
        if (intensity < 0.16) continue;
        receiver.revealMs = Math.max(receiver.revealMs ?? 0, 4200 * intensity);
        this.events?.emit?.('puzzle.sonarTarget', {
          puzzleId: this.config.id, x: target.x, y: target.y,
          originX: origin.x, originY: origin.y, range, intensity, source: 'relay'
        });
        this.echoTraces.push({
          x1: relayPosition.x, y1: relayPosition.y, x2: target.x, y2: target.y,
          signature: 'relay', intensity, remainingMs: 2200 * intensity
        });
        relayed += 1;
      }
    }
    if (this.echoTraces.length > 256) this.echoTraces.splice(0, this.echoTraces.length - 256);
    if (memoryRecord) {
      this.acousticMemoryRecords.push(memoryRecord);
      const maxPulses = memory.maxPulses ?? 4;
      if (this.acousticMemoryRecords.length > maxPulses) this.acousticMemoryRecords.splice(0, this.acousticMemoryRecords.length - maxPulses);
      this.events?.emit?.('puzzle.acousticMemoryRecorded', {
        puzzleId: this.config.id, memoryId: memory.id,
        playerIndex, pulseCount: this.acousticMemoryRecords.length,
        echoCount: memoryRecord.echoes.length
      });
    }
    this.events?.emit?.('puzzle.sonar', { puzzleId: this.config.id, x: origin.x, y: origin.y, revealed, echoes, relayed, bossWindowOpened });
  }

  #echoBlocked(from, to, targetId = null) {
    return (this.echoSurfaces ?? []).some(surface => {
      if (surface.id === targetId) return false;
      const blocksEcho = surface.blocksEcho ?? surface.material === 'absorbing';
      return blocksEcho && segmentIntersectsRect(from, to, surface);
    });
  }

  #echoAttenuation(from, to, targetId = null) {
    let transmission = 1;
    for (const surface of this.echoSurfaces ?? []) {
      if (surface.id === targetId || !segmentIntersectsRect(from, to, surface)) continue;
      const profile = ECHO_MATERIAL_PROFILES[surface.material];
      const attenuation = surface.attenuation ?? profile.attenuation;
      transmission *= 1 - attenuation;
      if (transmission < 0.05) return 0;
    }
    return Math.max(0, Math.min(1, transmission));
  }


  /**
   * Bridge an already-authorized capture outcome into its authored school runtime.
   * Only explicit scatter relationships targeting this exact school can trigger it.
   * The caller remains responsible for applying/persisting the returned lifecycle event.
   */
  applyHuntOutcomeToSchool({ schoolId, eventId, relationship, predator, prey, ownership,
    huntState, processedEventIds = [], predatorCooldownSeconds = 0, creatureRoster = null }) {
    const school = this.schools.find(item => item.id === schoolId);
    if (!school?.members || !school.scatterSafePoints ||
        relationship?.outcome !== 'scatter' || prey?.group_id !== schoolId ||
        prey?.protected === true) return null;
    if (!Array.isArray(processedEventIds) || processedEventIds.some(id => typeof id !== 'string' || !id)) {
      throw new TypeError('Invalid caller hunt event ledger');
    }
    const ledger = new Set([...this.processedHuntEventIds, ...processedEventIds]);
    const outcome = resolveHuntOutcome({
      eventId, relationship, predator, prey, ownership, huntState,
      processedEventIds: [...ledger], predatorCooldownSeconds
    });
    if (!outcome.applied) return outcome;
    if (ledger.size >= 512) throw new RangeError('Hunt event ledger capacity reached');
    const rosterTransition = creatureRoster == null ? null : applyHuntOutcomeToRoster({
      roster: creatureRoster, outcome, processedEventIds: [...ledger]
    });
    if (rosterTransition && !rosterTransition.applied) return rosterTransition;
    if (!this.scatterSchool(schoolId, { x: predator.x, y: predator.y })) return null;
    this.processedHuntEventIds.add(eventId);
    this.events?.emit?.('puzzle.schoolHuntOutcomeApplied', {
      puzzleId: this.config.id, schoolId, eventId, predatorId: predator.id, preyId: prey.id
    });
    return Object.freeze({ ...outcome, ...(rosterTransition ? { rosterTransition } : {}),
      processedEventIds: Object.freeze([...this.processedHuntEventIds]) });
  }

  /** Begin or renew an authored school scatter in response to an eligible threat. */
  scatterSchool(schoolId, threat) {
    const school = this.schools.find(item => item.id === schoolId);
    if (!school?.members || !school.scatterSafePoints) return false;
    const destinations = planSchoolScatterDestinations({
      members: school.members, safePoints: school.scatterSafePoints, threat
    });
    const transition = stepSchoolScatterReform({
      state: school.scatterState, dt: 0.01, threatPresent: true,
      scatterRemaining: school.scatterRemaining, reformRemaining: school.reformRemaining,
      scatterSeconds: school.scatterSeconds ?? 1.5, reformSeconds: school.reformSeconds ?? 1
    });
    school.scatterDestinations = new Map(destinations.map(item => [item.memberId, item]));
    school.scatterState = transition.state;
    school.scatterRemaining = transition.scatterRemaining;
    school.reformRemaining = transition.reformRemaining;
    this.events?.emit?.('puzzle.schoolScattered', {
      puzzleId: this.config.id, schoolId, memberIds: destinations.map(item => item.memberId)
    });
    return true;
  }

  #updatePredatorPrey(dt, collisionRects = []) {
    const runtime = this.predatorPreyRuntime;
    if (!runtime || dt <= 0) return;
    const stepTime = Math.min(0.25, dt);
    const workingRoster = runtime.roster.map(actor => {
      const role = runtime.speciesRegistry.get(actor.species_id)?.ecosystem_role;
      if (role === 'predator') {
        const rawRemaining = Math.max(0, (actor.cooldownRemaining ?? 0) - stepTime);
        return { ...actor, cooldownRemaining: rawRemaining <= 1e-9 ? 0 : rawRemaining };
      }
      if (role !== 'prey') return { ...actor };
      const school = actor.group_id ? this.schools.find(item => item.id === actor.group_id) : null;
      const schoolHome = school ? (school.recovery ?? { x: school.x, y: school.y }) : null;
      const authoredHome = Number.isFinite(actor.home_x) && Number.isFinite(actor.home_y)
        ? { x: actor.home_x, y: actor.home_y } : schoolHome;
      const home = authoredHome &&
        authoredHome.x >= runtime.bounds[0] && authoredHome.x <= runtime.bounds[2] &&
        authoredHome.y >= runtime.bounds[1] && authoredHome.y <= runtime.bounds[3]
        ? authoredHome : null;
      return stepPreyRecovery({
        prey: actor, dt: stepTime,
        origin: { x: actor.origin_x ?? actor.x, y: actor.origin_y ?? actor.y },
        home,
      });
    });
    const huntStates = { ...runtime.huntStates };
    for (const predator of workingRoster.filter(actor =>
      runtime.speciesRegistry.get(actor.species_id)?.ecosystem_role === 'predator')) {
      const current = huntStates[predator.id];
      if (current?.state === 'cooldown') {
        const rawRemaining = Math.max(0, current.cooldownRemaining != null ? current.cooldownRemaining - stepTime : (predator.cooldownRemaining ?? 0));
        const remaining = rawRemaining <= 1e-9 ? 0 : rawRemaining;
        if (remaining > 0) huntStates[predator.id] = { state: 'cooldown', cooldownRemaining: remaining };
        else delete huntStates[predator.id];
      }
    }
    const predators = workingRoster.filter(actor =>
      actor.active && runtime.speciesRegistry.get(actor.species_id)?.ecosystem_role === 'predator');
    if (!predators.length) {
      runtime.roster = workingRoster;
      runtime.huntStates = huntStates;
      runtime.tickId += 1;
      return;
    }
    const creatures = workingRoster.filter(actor =>
      runtime.speciesRegistry.get(actor.species_id)?.ecosystem_role === 'prey');
    const activePuzzleTags = runtime.puzzleTags.filter(id => this.states.get(id) === true);
    const occluders = [
      ...runtime.occluders,
      ...(collisionRects ?? []).filter(rect => rect &&
        [rect.x, rect.y, rect.w, rect.h].every(Number.isFinite) && rect.w > 0 && rect.h > 0)
        .map(rect => [rect.x, rect.y, rect.w, rect.h])
    ];
    const frame = stepPredatorPreyFrame({
      predators, creatures, speciesRegistry: runtime.speciesRegistry,
      relationships: runtime.relationships, bounds: runtime.bounds, dt: stepTime,
      existingAssignments: runtime.assignments, huntStates,
      occluders, refuges: runtime.refuges, activePuzzleTags
    });
    const committed = commitPredatorPreyFrame({
      frame, roster: workingRoster, relationships: runtime.relationships,
      speciesRegistry: runtime.speciesRegistry, huntStates,
      processedEventIds: [...this.processedHuntEventIds],
      eventPrefix: runtime.eventPrefix, tickId: runtime.tickId
    });
    const beforeById = new Map(workingRoster.map(actor => [actor.id, actor]));
    const committedRoster = committed.roster.map(actor => {
      const outcome = committed.outcomes.find(item => item.preyTransition.id === actor.id);
      return outcome && outcome.preyTransition.recoveryPolicy !== 'remain_absent'
        ? { ...actor, recoveryRemaining: PREY_RECOVERY_DELAY_SECONDS }
        : { ...actor };
    });
    const afterById = new Map(committedRoster.map(actor => [actor.id, actor]));
    for (const outcome of committed.outcomes) {
      const preyId = outcome.preyTransition.id;
      const encounter = frame.encounters.find(item => item.ownership.targetId === preyId);
      const prey = beforeById.get(preyId);
      const predator = encounter && afterById.get(encounter.ownership.predatorId);
      const relationship = encounter && runtime.relationships.find(item =>
        item.id === encounter.ownership.relationshipId);
      if (relationship?.outcome === 'scatter' && prey?.group_id && predator) {
        this.scatterSchool(prey.group_id, { x: predator.x, y: predator.y });
      }
      this.events?.emit?.('puzzle.predatorPreyOutcome', {
        puzzleId: this.config.id, eventId: outcome.eventId, outcome: outcome.outcome,
        predatorId: predator?.id, preyId
      });
    }
    runtime.roster = committedRoster;
    runtime.assignments = committed.assignments.map(item => ({ ...item }));
    runtime.huntStates = { ...committed.huntStates };
    runtime.tickId += 1;
    this.processedHuntEventIds = new Set(committed.processedEventIds);
  }

  #updateSchoolMembers(school, dt, solids) {
    if (!school.members?.length) return;
    const stepTime = Math.max(0, Math.min(dt, 0.1));
    if (stepTime <= 0) return;
    const wasReforming = school.scatterState === 'reforming';
    const transition = stepSchoolScatterReform({
      state: school.scatterState, dt: stepTime,
      threatPresent: false, scatterRemaining: school.scatterRemaining,
      reformRemaining: school.reformRemaining,
      scatterSeconds: school.scatterSeconds ?? 1.5, reformSeconds: school.reformSeconds ?? 1
    });
    school.scatterState = transition.state;
    school.scatterRemaining = transition.scatterRemaining;
    school.reformRemaining = transition.reformRemaining;
    const count = school.members.length;
    school.members.forEach((member, index) => {
      let target;
      if (school.scatterState === 'scattered') {
        target = school.scatterDestinations.get(member.id) ?? member;
      } else {
        const angle = index * Math.PI * 2 / count;
        const radius = 12 + Math.ceil(count / 8) * 5;
        target = { x: school.x + Math.cos(angle) * radius, y: school.y + Math.sin(angle) * radius };
      }
      const result = stepSchoolMemberMovement({
        member, target,
        bounds: [school.bounds.minX, school.bounds.minY, school.bounds.maxX, school.bounds.maxY],
        dt: Math.max(0.001, stepTime || 0.001), speed: school.memberSpeed ?? 90,
        obstacles: [...(school.obstacles ?? []), ...solids].map(rect => [rect.x, rect.y, rect.w, rect.h])
      });
      member.x = result.x; member.y = result.y;
    });
    if (wasReforming && school.scatterState === 'schooling') {
      school.scatterState = 'schooling';
      school.reformRemaining = 0;
      school.scatterDestinations.clear();
      this.events?.emit?.('puzzle.schoolReformed', { puzzleId: this.config.id, schoolId: school.id });
    }
  }

  #updateSchools(dt, actors = [], collisionRects = []) {
    const stepTime = Math.max(0, Math.min(dt, 0.1));
    const solids = (collisionRects ?? []).filter(rect =>
      rect && [rect.x, rect.y, rect.w, rect.h].every(Number.isFinite) && rect.w > 0 && rect.h > 0
    );
    const fieldTargets = this.schools.map(school => {
      const lure = school.lureDeviceId ? this.deviceById.get(school.lureDeviceId) : null;
      const lurePosition = lure ? this.#position(lure) : null;
      const lureDistance = lurePosition ? Math.hypot(lurePosition.x - school.x, lurePosition.y - school.y) : Infinity;
      const lureActive = Boolean(lure && !school.lureSatisfied &&
        this.states.get(lure.id) === true &&
        lureDistance <= (school.lureRadius ?? 900) &&
        lureDistance > (school.lureArrivalRadius ?? 36));
      return {
        id: school.id, x: school.x, y: school.y,
        tags: school.responseTags ?? [], lure_active: lureActive
      };
    });
    const fieldAccelerations = this.ecosystemFields.length
      ? evaluateFields(this.ecosystemFields, fieldTargets, {
          sourceStates: Object.fromEntries(this.ecosystemFields
            .filter(field => field.source_id !== null)
            .map(field => [field.source_id, this.states.get(field.source_id) === true])),
          occluders: solids.map(rect => [rect.x, rect.y, rect.w, rect.h])
        })
      : new Map();
    for (const school of this.schools) {
      this.#updateSchoolMembers(school, stepTime, solids);
      if (school.bounds && (school.x < school.bounds.minX || school.x > school.bounds.maxX ||
          school.y < school.bounds.minY || school.y > school.bounds.maxY)) {
        school.x = school.recovery.x; school.y = school.recovery.y;
        school.lureSatisfied = false;
        this.events?.emit?.('puzzle.schoolRecovered', { puzzleId: this.config.id, schoolId: school.id });
      }
      school.callFollowMs = Math.max(0, (school.callFollowMs ?? 0) - stepTime * 1000);
      const callActor = school.callFollowMs > 0
        ? actors.find(actor => actor.index === school.callOwnerIndex && actor.player)
        : null;
      if (school.callFollowMs > 0 && !callActor) school.callFollowMs = 0;
      if (school.callFollowMs <= 0) school.callOwnerIndex = null;
      const callFollowing = Boolean(callActor && school.callFollowMs > 0);
      const followPlayer = !callFollowing && school.followPlayerAfterDevice &&
        this.states.get(school.followPlayerAfterDevice) === true;
      let target = null;
      if (callFollowing || followPlayer) {
        const player = (callFollowing ? callActor : actors.find(actor => actor.player))?.player;
        if (!player) continue;
        const facing = player.facing ?? (player.vx < 0 ? -1 : 1);
        target = {
          x: player.x + player.width / 2 - facing * (school.followDistance ?? 105),
          y: player.y + player.height / 2 + (school.followHeight ?? -12)
        };
        school.following = true;
        school.followingCall = callFollowing;
      } else if (school.route?.length) {
        school.followingCall = false;
        let routeIndex = this.sequenceProgress;
        if (school.routeDevices?.length) {
          const nextDeviceIndex = school.routeDevices.findIndex(deviceId => {
            const device = this.deviceById.get(deviceId);
            const expected = device && (device.type === 'rotate' || device.type === 'move')
              ? (device.target ?? 1)
              : true;
            return this.states.get(deviceId) !== expected;
          });
          routeIndex = nextDeviceIndex < 0 ? school.route.length - 1 : nextDeviceIndex;
        }
        target = school.route[Math.min(routeIndex, school.route.length - 1)];
        if (school.holdForDeviceId && this.states.get(school.holdForDeviceId) !== true) {
          const holdDevice = this.deviceById.get(school.holdForDeviceId);
          if (holdDevice) target = this.#position(holdDevice);
        }
        school.following = false;
      } else {
        school.following = false;
        school.followingCall = false;
        continue;
      }

      let followingLure = false;
      if (school.lureDeviceId && !school.lureSatisfied && this.states.get(school.lureDeviceId) === true) {
        const lure = this.deviceById.get(school.lureDeviceId);
        const lureTarget = this.#position(lure);
        if (Math.hypot(lureTarget.x - school.x, lureTarget.y - school.y) <= (school.lureRadius ?? 900)) {
          if (Math.hypot(lureTarget.x - school.x, lureTarget.y - school.y) <= (school.lureArrivalRadius ?? 36)) {
            school.lureSatisfied = true;
            this.events?.emit?.('puzzle.schoolLured', { puzzleId: this.config.id, schoolId: school.id, deviceId: lure.id });
          } else {
            target = lureTarget;
            followingLure = true;
          }
        }
      }

      if (school.bounds) {
        target = {
          x: Math.max(school.bounds.minX, Math.min(school.bounds.maxX, target.x)),
          y: Math.max(school.bounds.minY, Math.min(school.bounds.maxY, target.y))
        };
      }
      target = companionWaypoint(school, target);
      const dx = target.x - school.x, dy = target.y - school.y, length = Math.hypot(dx, dy);
      if (length < 1) continue;
      const speed = (callFollowing || followPlayer) ? (school.followSpeed ?? school.speed ?? 210) : (school.speed ?? 115);
      let vx = dx / length * speed, vy = dy / length * speed;
      if (!followingLure && (school.currentInfluence ?? 0) > 0) {
        let currentX = 0, currentY = 0;
        for (const current of this.config.currents ?? []) {
          if (!this.#conditionMet(current.when) || school.x < current.x || school.x > current.x + current.w ||
              school.y < current.y || school.y > current.y + current.h) continue;
          currentX += current.vx * school.currentInfluence;
          currentY += current.vy * school.currentInfluence;
        }
        const proposed = { x: school.x + (vx + currentX) * stepTime, y: school.y + (vy + currentY) * stepTime };
        const paddedObstacles = (school.obstacles ?? []).map(rect => ({ x: rect.x - 15, y: rect.y - 15, w: rect.w + 30, h: rect.h + 30 }));
        const blocked = paddedObstacles.some(rect => segmentIntersectsRect(school, proposed, rect));
        if (!blocked) { vx += currentX; vy += currentY; }
      }
      const fieldAcceleration = fieldAccelerations.get(school.id) ?? [0, 0];
      if (fieldAcceleration[0] !== 0 || fieldAcceleration[1] !== 0) {
        const proposed = {
          x: school.x + (vx + fieldAcceleration[0] * stepTime) * stepTime,
          y: school.y + (vy + fieldAcceleration[1] * stepTime) * stepTime
        };
        const padded = rect => ({ x: rect.x - 15, y: rect.y - 15, w: rect.w + 30, h: rect.h + 30 });
        const blockedBySchool = (school.obstacles ?? []).some(rect => segmentIntersectsRect(school, proposed, padded(rect)));
        const blockedByWorld = solids.some(rect => segmentIntersectsRect(school, proposed, padded(rect)));
        if (!blockedBySchool && !blockedByWorld) {
          vx += fieldAcceleration[0] * stepTime;
          vy += fieldAcceleration[1] * stepTime;
        }
      }
      const maxSpeed = speed * 1.35;
      const velocityLength = Math.hypot(vx, vy);
      if (velocityLength > maxSpeed) { vx = vx / velocityLength * maxSpeed; vy = vy / velocityLength * maxSpeed; }
      const nextX = school.x + vx * stepTime, nextY = school.y + vy * stepTime;
      school.x = school.bounds ? Math.max(school.bounds.minX, Math.min(school.bounds.maxX, nextX)) : nextX;
      school.y = school.bounds ? Math.max(school.bounds.minY, Math.min(school.bounds.maxY, nextY)) : nextY;
    }
  }

  #moveObjects(dt, actors) {
    for (const item of this.devices.filter(device => device.pushable)) {
      if (this.iceFloeById.has(item.id)) continue;
      const position = this.objectPositions.get(item.id);
      const width = item.w ?? 48, height = item.h ?? 38;
      for (const actor of actors) {
        const player = actor.player;
        if (!player || Math.abs(player.vx) < 1 && Math.abs(player.vy) < 1) continue;
        const touching = player.x < position.x + width / 2 && player.x + player.width > position.x - width / 2 &&
          player.y < position.y + height / 2 && player.y + player.height > position.y - height / 2;
        if (!touching || this.#unmetRequirement(item)) continue;
        const bounds = item.bounds ?? { minX: item.x - 280, maxX: item.x + 420, minY: item.y - 100, maxY: item.y + 100 };
        position.x = Math.max(bounds.minX, Math.min(bounds.maxX, position.x + Math.max(-180, Math.min(180, player.vx * 0.55)) * dt));
        position.y = Math.max(bounds.minY, Math.min(bounds.maxY, position.y + Math.max(-150, Math.min(150, player.vy * 0.45)) * dt));
        this.#syncObjectState(item);
      }
    }
  }

  #syncObjectState(item) {
    if (!item.stops?.length) return;
    const position = this.objectPositions.get(item.id);
    let nearest = -1, best = item.snapRadius ?? 34;
    item.stops.forEach((stop, index) => {
      const d = Math.hypot(position.x - stop.x, position.y - stop.y);
      if (d <= best) { best = d; nearest = index; }
    });
    if (nearest >= 0) this.states.set(item.id, nearest);
    else if (this.iceFloeById.has(item.id)) this.states.set(item.id, 0);
    else this.states.set(item.id, nearest);
  }

  #updateKelpAnchor(actor, held) {
    const player = actor.player, index = actor.index ?? 0;
    if (!player) return false;
    const existing = this.kelpAnchorHolds.get(index);
    if (player.alive === false) {
      this.kelpAnchorHolds.delete(index);
      player.kelpAnchorId = null;
      return false;
    }
    if (existing && player.kelpAnchorId !== existing.id) {
      this.kelpAnchorHolds.delete(index);
      return false;
    }
    if (existing) {
      if (held) {
        player.x = existing.x - player.width / 2;
        player.y = existing.y - player.height / 2;
        player.vx = 0; player.vy = 0;
        return true;
      }
      const flow = { x: 0, y: 0 };
      for (const current of this.config.currents ?? []) {
        if (!this.#conditionMet(current.when) || existing.x < current.x || existing.x > current.x + current.w ||
            existing.y < current.y || existing.y > current.y + current.h) continue;
        flow.x += current.vx ?? 0;
        flow.y += current.vy ?? 0;
      }
      if (Math.hypot(flow.x, flow.y) < 1) {
        flow.x = existing.direction?.x ?? player.facing ?? 1;
        flow.y = existing.direction?.y ?? 0;
      }
      const magnitude = Math.hypot(flow.x, flow.y) || 1;
      const speed = existing.launchSpeed ?? 230;
      player.vx = Math.max(-320, Math.min(320, flow.x / magnitude * speed));
      player.vy = Math.max(-320, Math.min(320, flow.y / magnitude * speed));
      player.kelpAnchorId = null;
      player.kelpAnchorLaunchImpulse = true;
      this.kelpAnchorHolds.delete(index);
      this.events?.emit?.('player.kelpAnchorReleased', {
        puzzleId: this.config.id, anchorId: existing.id, playerIndex: index,
        vx: player.vx, vy: player.vy
      });
      return true;
    }
    if (!held) return false;
    const centre = { x: player.x + player.width / 2, y: player.y + player.height / 2 };
    const anchor = this.kelpAnchors
      .filter(item => Math.hypot(centre.x - item.x, centre.y - item.y) <= (item.radius ?? 64))
      .sort((a, b) => Math.hypot(centre.x - a.x, centre.y - a.y) - Math.hypot(centre.x - b.x, centre.y - b.y))[0];
    if (!anchor) return false;
    this.kelpAnchorHolds.set(index, anchor);
    player.kelpAnchorId = anchor.id;
    player.x = anchor.x - player.width / 2;
    player.y = anchor.y - player.height / 2;
    player.vx = 0; player.vy = 0;
    this.events?.emit?.('player.kelpAnchorGrabbed', {
      puzzleId: this.config.id, anchorId: anchor.id, playerIndex: index
    });
    return true;
  }

  #applyCurrents(dt, actors) {
    // Flow is derived every frame, so leaving a zone or changing a valve cannot
    // leave a stale surfing bonus on a player.
    for (const actor of actors) {
      const player = actor.player;
      if (!player) continue;
      player.currentFlowX = 0;
      player.currentFlowY = 0;
      player.currentSurfMultiplier = 1;
      if (player.kelpAnchorId) continue;
    }

    for (const current of this.config.currents ?? []) {
      if (!this.#conditionMet(current.when)) continue;
      for (const actor of actors) {
        const player = actor.player;
        if (!player || player.kelpAnchorId || player.kelpAnchorLaunchImpulse) continue;
        const overlaps = player.x < current.x + current.w && player.x + player.width > current.x &&
          player.y < current.y + current.h && player.y + player.height > current.y;
        if (!overlaps) continue;
        player.vx = Math.max(-300, Math.min(300, player.vx + (current.vx ?? 0) * dt));
        player.vy = Math.max(-260, Math.min(260, player.vy + (current.vy ?? 0) * dt));
        if (current.surfMultiplier > 1) {
          player.currentFlowX += current.vx ?? 0;
          player.currentFlowY += current.vy ?? 0;
          player.currentSurfMultiplier = Math.max(player.currentSurfMultiplier, current.surfMultiplier);
        }
      }
      const groupedMembers = current.entityGroupIds?.length
        ? current.entityGroupIds.flatMap(id => this.entityGroupById.get(id)?.members ?? [])
        : [];
      for (const item of this.devices.filter(device => device.pushable)) {
        if (this.#unmetRequirement(item) || current.entityGroupIds?.length) continue;
        const position = this.objectPositions.get(item.id), width = item.w ?? 48, height = item.h ?? 38;
        const overlaps = position.x + width / 2 > current.x && position.x - width / 2 < current.x + current.w &&
          position.y + height / 2 > current.y && position.y - height / 2 < current.y + current.h;
        if (!overlaps) continue;
        const floeMotion = this.iceFloeMotion.get(item.id);
        if (floeMotion) {
          const floe = this.iceFloeById.get(item.id);
          floeMotion.vx += (current.vx ?? 0) * (floe.currentResponse ?? 0.55) * Math.max(0, Math.min(dt, 0.05));
          floeMotion.vy += (current.vy ?? 0) * (floe.currentResponse ?? 0.55) * Math.max(0, Math.min(dt, 0.05));
          continue;
        }
        const bounds = item.bounds ?? { minX: item.x - 280, maxX: item.x + 420, minY: item.y - 100, maxY: item.y + 100 };
        position.x = Math.max(bounds.minX, Math.min(bounds.maxX, position.x + (current.vx ?? 0) * dt));
        position.y = Math.max(bounds.minY, Math.min(bounds.maxY, position.y + (current.vy ?? 0) * dt));
        this.#syncObjectState(item);
      }
      for (const member of groupedMembers) {
        const entity = member.type === 'school' ? this.schools.find(item => item.id === member.id)
          : member.type === 'companion' ? this.companions.find(item => item.id === member.id)
            : this.deviceById.get(member.id);
        if (!entity) continue;
        const position = member.type === 'object' ? this.objectPositions.get(member.id) : entity;
        if (!position) continue;
        const width = member.type === 'object' ? (entity.w ?? 48) : 0;
        const height = member.type === 'object' ? (entity.h ?? 38) : 0;
        const overlaps = position.x + width / 2 > current.x && position.x - width / 2 < current.x + current.w &&
          position.y + height / 2 > current.y && position.y - height / 2 < current.y + current.h;
        if (!overlaps) continue;
        const excluded = (current.exclusionZones ?? []).some(rect =>
          position.x >= rect.x && position.x <= rect.x + rect.w &&
          position.y >= rect.y && position.y <= rect.y + rect.h);
        if (excluded) continue;
        const bounds = entity.bounds;
        const recovery = member.recovery ?? entity.recovery ?? { x: entity.x, y: entity.y };
        if (position.x < bounds.minX || position.x > bounds.maxX || position.y < bounds.minY || position.y > bounds.maxY) {
          position.x = recovery.x; position.y = recovery.y;
          if (member.type === 'object') this.#syncObjectState(entity);
          continue;
        }
        const mass = member.mass ?? 1, drag = member.drag ?? 0;
        const damping = 1 / (mass * (1 + drag));
        const vx = (current.vx ?? 0) * damping, vy = (current.vy ?? 0) * damping;
        const speed = Math.hypot(vx, vy), maxSpeed = current.entityMaxSpeed ?? 180;
        const scale = speed > maxSpeed ? maxSpeed / speed : 1;
        const proposed = { x: position.x + vx * scale * dt, y: position.y + vy * scale * dt };
        const blocked = (entity.obstacles ?? []).some(rect => segmentIntersectsRect(position, proposed, {
          x: rect.x - 15, y: rect.y - 15, w: rect.w + 30, h: rect.h + 30
        }));
        if (blocked) continue;
        position.x = Math.max(bounds.minX, Math.min(bounds.maxX, proposed.x));
        position.y = Math.max(bounds.minY, Math.min(bounds.maxY, proposed.y));
        if (member.type === 'object') this.#syncObjectState(entity);
      }
    }
    for (const actor of actors) if (actor.player) actor.player.kelpAnchorLaunchImpulse = false;
  }

  #updateKelpFields(dt, actors = []) {
    const step = Math.max(0, Math.min(dt, 0.1));
    const activeContacts = new Set();
    for (const field of this.kelpFields) {
      const centreX = field.x + field.w / 2, centreY = field.y + field.h / 2;
      let flowX = 0, flowY = 0;
      for (const current of this.config.currents ?? []) {
        if (!this.#conditionMet(current.when) || centreX < current.x || centreX > current.x + current.w ||
            centreY < current.y || centreY > current.y + current.h) continue;
        flowX += current.vx ?? 0; flowY += current.vy ?? 0;
      }
      for (const pressure of this.pressureFields ?? []) {
        if (!this.#conditionMet(pressure.when) || centreX < pressure.x || centreX > pressure.x + pressure.w ||
            centreY < pressure.y || centreY > pressure.y + pressure.h) continue;
        flowX += pressure.vx ?? 0; flowY += pressure.vy ?? 0;
      }
      const flowMagnitude = Math.hypot(flowX, flowY);
      if (flowMagnitude > 320) { flowX *= 320 / flowMagnitude; flowY *= 320 / flowMagnitude; }
      field.flowX = flowX * (field.flowResponse ?? 0.65);
      field.flowY = flowY * (field.flowResponse ?? 0.65);
      const target = this.#conditionMet(field.when) ? 1 : 0;
      const flowBoost = Math.min(0.35, flowMagnitude / 320 * 0.35 * (field.flowResponse ?? 0.65));
      const rate = (field.growthRate ?? 0.7) * (1 + flowBoost);
      field.growth = target > field.growth
        ? Math.min(target, field.growth + rate * step)
        : Math.max(target, field.growth - rate * step);

      if (field.growth <= 0.05 || (field.entangleStrength ?? 0) <= 0) continue;
      const grownHeight = field.h * (0.28 + field.growth * 0.72);
      const grownTop = field.y + field.h - grownHeight;
      for (const actor of actors) {
        const player = actor.player;
        if (!player || player.x >= field.x + field.w || player.x + player.width <= field.x ||
            player.y >= field.y + field.h || player.y + player.height <= grownTop) continue;
        const key = `${field.id}:${actor.index ?? 0}`;
        activeContacts.add(key);
        const damping = Math.exp(-(field.entangleStrength ?? 0.55) * field.growth * step);
        player.vx *= damping;
        player.vy *= damping;
        if (!this.kelpContacts.has(key)) this.events?.emit?.('puzzle.kelpEntangled', {
          puzzleId: this.config.id, fieldId: field.id, playerIndex: actor.index ?? 0, growth: field.growth
        });
      }
    }
    for (const key of this.kelpContacts) {
      if (activeContacts.has(key)) continue;
      const separator = key.lastIndexOf(':');
      this.events?.emit?.('puzzle.kelpFreed', {
        puzzleId: this.config.id, fieldId: key.slice(0, separator), playerIndex: Number(key.slice(separator + 1))
      });
    }
    this.kelpContacts = activeContacts;
  }

  #temperatureAt(x, y) {
    let temperature = 0;
    for (const field of this.thermalFields) {
      if (!this.#conditionMet(field.when) || x < field.x || x > field.x + field.w ||
          y < field.y || y > field.y + field.h) continue;
      temperature += field.temperature;
    }
    return Math.max(-100, Math.min(100, temperature));
  }

  #updateThermal(dt, actors = []) {
    for (const control of this.thermalControls) {
      const device = this.deviceById.get(control.deviceId);
      const position = this.#position(device);
      const temperature = this.#temperatureAt(position.x, position.y);
      const wasActive = this.states.get(device.id) === true;
      const active = control.mode === 'heat'
        ? (wasActive ? temperature >= control.releaseAt : temperature >= control.activateAt)
        : (wasActive ? temperature <= control.releaseAt : temperature <= control.activateAt);
      if (active !== wasActive) {
        this.states.set(device.id, active);
        this.events?.emit?.('puzzle.thermalThreshold', {
          puzzleId: this.config.id, deviceId: device.id, active, temperature, mode: control.mode
        });
        this.#refreshCompletion(true);
      }
    }

    for (const field of this.thermalFields) {
      if (!this.#conditionMet(field.when)) {
        for (const key of this.thermalExposure.keys()) if (key.startsWith(`${field.id}:`)) this.thermalExposure.delete(key);
        continue;
      }
      if (field.maxExposureMs == null) continue;
      for (const actor of actors) {
        const player = actor.player;
        if (!player) continue;
        const overlaps = player.x < field.x + field.w && player.x + player.width > field.x &&
          player.y < field.y + field.h && player.y + player.height > field.y;
        const key = `${field.id}:${actor.index ?? 0}`;
        const prior = this.thermalExposure.get(key) ?? { elapsedMs: 0, warned: false };
        if (overlaps) {
          prior.elapsedMs = Math.min(field.maxExposureMs, prior.elapsedMs + dt * 1000);
          if (!prior.warned && prior.elapsedMs >= field.maxExposureMs) {
            prior.warned = true;
            const warning = {
              puzzleId: this.config.id, fieldId: field.id, actorIndex: actor.index ?? 0,
              temperature: field.temperature, message: 'Thermal exposure limit reached — leave the field to recover.'
            };
            this.events?.emit?.('puzzle.thermalExposure', warning);
            this.events?.emit?.('puzzle.hint', warning);
          }
          this.thermalExposure.set(key, prior);
        } else if (prior.elapsedMs > 0) {
          const recoveryRate = (field.maxExposureMs / (field.recoveryMs ?? 4000)) * dt * 1000;
          prior.elapsedMs = Math.max(0, prior.elapsedMs - recoveryRate);
          if (prior.elapsedMs === 0) {
            if (prior.warned) {
              const recovery = { puzzleId: this.config.id, fieldId: field.id, actorIndex: actor.index ?? 0,
                message: 'Thermal exposure recovered.' };
              this.events?.emit?.('puzzle.thermalRecovered', recovery);
              this.events?.emit?.('puzzle.hint', recovery);
            }
            this.thermalExposure.delete(key);
          } else this.thermalExposure.set(key, prior);
        }
      }
    }
  }

  #applyWaterVolumes(dt, actors = []) {
    const step = Math.max(0, Math.min(dt, 0.05));
    for (const volume of this.waterVolumes ?? []) {
      const target = this.#conditionMet(volume.when) && volume.activeSurfaceY != null
        ? volume.activeSurfaceY : volume.surfaceY;
      const current = this.waterSurfaceLevels.get(volume.id) ?? volume.surfaceY;
      const next = current + Math.sign(target - current) * Math.min(Math.abs(target - current), (volume.transitionSpeed ?? 120) * step);
      this.waterSurfaceLevels.set(volume.id, next);
      const buoyancy = volume.buoyancy ?? 150;
      const drag = volume.drag ?? 1.4;
      for (const actor of actors) {
        const player = actor.player;
        if (!player || player.x + player.width <= volume.x || player.x >= volume.x + volume.w ||
            player.y + player.height <= next || player.y >= volume.y + volume.h) continue;
        const submerged = Math.max(0, Math.min(1, (player.y + player.height - Math.max(player.y, next)) / player.height));
        if (submerged <= 0) continue;
        player.vy = Math.max(-260, Math.min(260, player.vy - buoyancy * submerged * step));
        const damping = Math.exp(-drag * submerged * step);
        player.vx *= damping;
        player.vy *= damping;
      }
      for (const id of volume.objectIds ?? []) {
        const item = this.deviceById.get(id), position = this.objectPositions.get(id);
        if (!item || !position) continue;
        const width = item.w ?? 48, height = item.h ?? 38;
        if (position.x + width / 2 <= volume.x || position.x - width / 2 >= volume.x + volume.w ||
            position.y + height / 2 <= next || position.y - height / 2 >= volume.y + volume.h) continue;
        const submerged = Math.max(0, Math.min(1, (position.y + height / 2 - Math.max(position.y - height / 2, next)) / height));
        if (submerged <= 0) continue;
        const floeMotion = this.iceFloeMotion.get(id);
        if (floeMotion) {
          const floe = this.iceFloeById.get(id);
          floeMotion.vy -= (volume.buoyancy ?? floe.buoyancy ?? 145) * submerged * step;
          const damping = Math.exp(-(volume.drag ?? floe.drag ?? 1.8) * submerged * step);
          floeMotion.vx *= damping;
          floeMotion.vy *= damping;
          continue;
        }
        const velocity = this.waterObjectVelocities.get(id) ?? { x: 0, y: 0 };
        velocity.y = Math.max(-180, Math.min(180, velocity.y - buoyancy * submerged * step));
        const damping = Math.exp(-drag * submerged * step);
        velocity.x *= damping; velocity.y *= damping;
        this.waterObjectVelocities.set(id, velocity);
      }
    }
  }

  #applyWaterObjectForces(dt) {
    const step = Math.max(0, Math.min(dt, 0.05));
    for (const [id, velocity] of this.waterObjectVelocities) {
      const item = this.deviceById.get(id), position = this.objectPositions.get(id);
      if (this.iceFloeById.has(id)) { this.waterObjectVelocities.delete(id); continue; }
      if (!item || !position) { this.waterObjectVelocities.delete(id); continue; }
      const bounds = item.bounds ?? { minX: item.x - 280, maxX: item.x + 420, minY: item.y - 100, maxY: item.y + 100 };
      const nextX = position.x + velocity.x * step, nextY = position.y + velocity.y * step;
      position.x = Math.max(bounds.minX, Math.min(bounds.maxX, nextX));
      position.y = Math.max(bounds.minY, Math.min(bounds.maxY, nextY));
      velocity.x *= Math.exp(-1.1 * step);
      velocity.y *= Math.exp(-1.1 * step);
      if (Math.hypot(velocity.x, velocity.y) < 6 || position.x !== nextX || position.y !== nextY) this.waterObjectVelocities.delete(id);
      else this.waterObjectVelocities.set(id, velocity);
      this.#syncObjectState(item);
    }
  }

  #updateIceFloes(dt, actors = [], collisionRects = []) {
    const step = Math.max(0, Math.min(dt, 0.05));
    if (step <= 0) return;
    const solids = (collisionRects ?? []).filter(rect =>
      rect && [rect.x, rect.y, rect.w, rect.h].every(Number.isFinite) && rect.w > 0 && rect.h > 0
    );
    for (const floe of this.iceFloes) {
      const item = this.deviceById.get(floe.id), position = this.objectPositions.get(floe.id);
      const motion = this.iceFloeMotion.get(floe.id);
      if (!item || !position || !motion) continue;
      const width = item.w ?? 58, height = item.h ?? 48, bounds = item.bounds;
      if (position.x < bounds.minX - width || position.x > bounds.maxX + width ||
          position.y < bounds.minY - height || position.y > bounds.maxY + height) {
        const recovery = floe.recovery ?? { x: item.x, y: item.y };
        position.x = recovery.x; position.y = recovery.y;
        motion.vx = 0; motion.vy = 0; motion.angularVelocity = 0;
      }
      for (const actor of actors) {
        const player = actor.player;
        if (!player || this.#unmetRequirement(item)) continue;
        const overlaps = player.x < position.x + width / 2 && player.x + player.width > position.x - width / 2 &&
          player.y < position.y + height / 2 && player.y + player.height > position.y - height / 2;
        if (!overlaps) continue;
        const mass = floe.mass ?? 1, push = floe.pushForce ?? 1.15;
        motion.vx += Math.max(-240, Math.min(240, player.vx * push / mass)) * step;
        motion.vy += Math.max(-180, Math.min(180, player.vy * push / mass)) * step;
        const contactOffset = (player.x + player.width / 2 - position.x) / Math.max(1, width / 2);
        motion.angularVelocity += Math.max(-1.5, Math.min(1.5, contactOffset * player.vx * push / (mass * 150))) * step;
      }
      motion.vy += (floe.gravity ?? 90) * step;
      const speed = Math.hypot(motion.vx, motion.vy), maxSpeed = floe.maxSpeed ?? 150;
      if (speed > maxSpeed) { motion.vx *= maxSpeed / speed; motion.vy *= maxSpeed / speed; }
      motion.angularVelocity = Math.max(-(floe.maxAngularSpeed ?? 1.8), Math.min(floe.maxAngularSpeed ?? 1.8, motion.angularVelocity));
      motion.vx *= Math.exp(-(floe.drag ?? 1.8) * step);
      motion.vy *= Math.exp(-(floe.drag ?? 1.8) * step);
      motion.angularVelocity *= Math.exp(-(floe.angularDrag ?? 2.4) * step);

      const previousX = position.x, previousY = position.y;
      const nextX = Math.max(bounds.minX, Math.min(bounds.maxX, previousX + motion.vx * step));
      const nextY = Math.max(bounds.minY, Math.min(bounds.maxY, previousY + motion.vy * step));
      let resolvedX = nextX;
      for (const rect of solids) {
        if (rect.oneWay) continue;
        const overlap = resolvedX + width / 2 > rect.x && resolvedX - width / 2 < rect.x + rect.w &&
          previousY + height / 2 > rect.y && previousY - height / 2 < rect.y + rect.h;
        if (overlap) { resolvedX = previousX; motion.vx *= -0.12; break; }
      }
      let resolvedY = nextY;
      for (const rect of solids) {
        if (resolvedX + width / 2 <= rect.x || resolvedX - width / 2 >= rect.x + rect.w) continue;
        const oldBottom = previousY + height / 2, nextBottom = resolvedY + height / 2;
        const oldTop = previousY - height / 2;
        if (rect.oneWay) {
          if (motion.vy > 0 && oldBottom <= rect.y && nextBottom >= rect.y) { resolvedY = rect.y - height / 2; motion.vy = 0; }
          continue;
        }
        if (resolvedY + height / 2 > rect.y && resolvedY - height / 2 < rect.y + rect.h) {
          if (motion.vy >= 0 && oldBottom <= rect.y + 8) resolvedY = rect.y - height / 2;
          else if (motion.vy < 0 && oldTop >= rect.y + rect.h - 8) resolvedY = rect.y + rect.h + height / 2;
          else resolvedY = previousY;
          motion.vy = 0;
        }
      }
      position.x = resolvedX; position.y = resolvedY;
      motion.angle = ((motion.angle + motion.angularVelocity * step) % (Math.PI * 2) + Math.PI * 2) % (Math.PI * 2);
      if (position.x !== nextX) motion.vx = 0;
      if (position.y !== nextY) motion.vy = 0;
      this.#syncObjectState(item);
    }
    for (let i = 0; i < this.iceFloes.length; i += 1) {
      const a = this.iceFloes[i], itemA = this.deviceById.get(a.id), posA = this.objectPositions.get(a.id);
      for (let j = i + 1; j < this.iceFloes.length; j += 1) {
        const b = this.iceFloes[j], itemB = this.deviceById.get(b.id), posB = this.objectPositions.get(b.id);
        if (!itemA || !itemB || !posA || !posB) continue;
        const overlapX = (itemA.w ?? 58) / 2 + (itemB.w ?? 58) / 2 - Math.abs(posB.x - posA.x);
        const overlapY = (itemA.h ?? 48) / 2 + (itemB.h ?? 48) / 2 - Math.abs(posB.y - posA.y);
        if (overlapX <= 0 || overlapY <= 0) continue;
        const ma = this.iceFloeMotion.get(a.id), mb = this.iceFloeMotion.get(b.id);
        if (overlapX < overlapY) {
          const sign = posB.x >= posA.x ? 1 : -1, correction = overlapX / 2;
          posA.x -= sign * correction; posB.x += sign * correction;
          if (ma) ma.vx = 0; if (mb) mb.vx = 0;
        } else {
          const sign = posB.y >= posA.y ? 1 : -1, correction = overlapY / 2;
          posA.y -= sign * correction; posB.y += sign * correction;
          if (ma) ma.vy = 0; if (mb) mb.vy = 0;
        }
        this.#syncObjectState(itemA); this.#syncObjectState(itemB);
      }
    }
  }

  #applyPressureFields(dt, actors = []) {
    const step = Math.max(0, Math.min(dt, 0.05));
    for (const field of this.pressureFields ?? []) {
      if (!this.#conditionMet(field.when)) continue;
      const strength = field.strength ?? 1;
      if (field.affectsPlayers !== false) {
        for (const actor of actors) {
          const player = actor.player;
          if (!player || player.x + player.width <= field.x || player.x >= field.x + field.w ||
              player.y + player.height <= field.y || player.y >= field.y + field.h) continue;
          player.vx = Math.max(-300, Math.min(300, player.vx + field.vx * strength * step));
          player.vy = Math.max(-260, Math.min(260, player.vy + field.vy * strength * step));
        }
      }
      for (const id of field.objectIds ?? []) {
        const item = this.deviceById.get(id), position = this.objectPositions.get(id);
        if (!item || !position || position.x + (item.w ?? 48) / 2 <= field.x ||
            position.x - (item.w ?? 48) / 2 >= field.x + field.w ||
            position.y + (item.h ?? 38) / 2 <= field.y ||
            position.y - (item.h ?? 38) / 2 >= field.y + field.h) continue;
        const velocity = this.pressureObjectVelocities.get(id) ?? { x: 0, y: 0 };
        velocity.x = Math.max(-220, Math.min(220, velocity.x + field.vx * strength * step));
        velocity.y = Math.max(-220, Math.min(220, velocity.y + field.vy * strength * step));
        this.pressureObjectVelocities.set(id, velocity);
      }
    }
  }

  #applyEcosystemObjectFields(dt, collisionRects = []) {
    const step = Math.max(0, Math.min(dt, 0.05));
    if (step <= 0 || !this.ecosystemFields.length) return;
    const targets = this.devices
      .filter(item => item.pushable && Array.isArray(item.fieldResponseTags) && item.fieldResponseTags.length)
      .filter(item => !this.#unmetRequirement(item))
      .map(item => {
        const position = this.objectPositions.get(item.id);
        return position ? { id: item.id, x: position.x, y: position.y, tags: item.fieldResponseTags } : null;
      }).filter(Boolean);
    if (!targets.length) return;
    const sourceStates = Object.fromEntries(this.ecosystemFields
      .filter(field => field.source_id !== null)
      .map(field => [field.source_id, this.states.get(field.source_id) === true]));
    const solids = (collisionRects ?? []).filter(rect =>
      rect && [rect.x, rect.y, rect.w, rect.h].every(Number.isFinite) && rect.w > 0 && rect.h > 0
    );
    const accelerations = evaluateFields(this.ecosystemFields, targets, {
      sourceStates, occluders: solids.map(rect => [rect.x, rect.y, rect.w, rect.h])
    });
    for (const target of targets) {
      const item = this.deviceById.get(target.id), position = this.objectPositions.get(target.id);
      if (!item || !position) continue;
      const [ax, ay] = accelerations.get(target.id) ?? [0, 0];
      const velocity = this.ecosystemObjectVelocities.get(target.id) ?? { x: 0, y: 0 };
      velocity.x = (velocity.x + ax * step) * Math.exp(-2.2 * step);
      velocity.y = (velocity.y + ay * step) * Math.exp(-2.2 * step);
      const speed = Math.hypot(velocity.x, velocity.y);
      if (speed > 180) { velocity.x *= 180 / speed; velocity.y *= 180 / speed; }
      this.ecosystemObjectVelocities.set(target.id, velocity);
      const bounds = item.bounds ?? {
        minX: item.x - 280, maxX: item.x + 420,
        minY: item.y - 100, maxY: item.y + 100
      };
      this.#moveMagneticObject(item, position, velocity.x * step, velocity.y * step, bounds, solids);
      this.#syncObjectState(item);
    }
  }

  #applyMagneticFields(dt, actors = [], collisionRects = []) {
    const step = Math.max(0, Math.min(dt, 0.05));
    if (step <= 0) return;

    // Sum every active field before applying it. This makes overlapping wells
    // independent of iteration order and gives them one shared acceleration cap.
    const playerForces = new Map();
    const objectDisplacements = new Map();
    for (const actor of actors) {
      if (actor.player && actor.player.alive !== false) playerForces.set(actor.player, { x: 0, y: 0 });
    }

    const solids = (collisionRects ?? []).filter(rect =>
      rect && [rect.x, rect.y, rect.w, rect.h].every(Number.isFinite) &&
      rect.w > 0 && rect.h > 0
    );

    for (const field of this.magneticFields ?? []) {
      if (!this.#conditionMet(field.when)) continue;
      const polarity = this.states.get(field.controllerDeviceId);
      if (polarity !== 1 && polarity !== 2) continue;

      if (field.affectsPlayers === true) {
        for (const [player, force] of playerForces) {
          const dx = field.x - (player.x + player.width / 2);
          const dy = field.y - (player.y + player.height / 2);
          const distanceToField = Math.hypot(dx, dy);
          if (distanceToField <= (field.stopRadius ?? 18) || distanceToField >= field.radius) continue;
          const falloff = 1 - distanceToField / field.radius;
          const direction = polarity === 1 ? 1 : -1;
          const acceleration = field.strength * falloff * direction;
          force.x += dx / distanceToField * acceleration;
          force.y += dy / distanceToField * acceleration;
        }
      }

      for (const id of field.objectIds) {
        const item = this.deviceById.get(id);
        if (!item || this.#unmetRequirement(item)) continue;
        const position = this.objectPositions.get(id);
        if (!position) continue;

        const dx = field.x - position.x;
        const dy = field.y - position.y;
        const distanceToField = Math.hypot(dx, dy);
        if (distanceToField <= 1 || distanceToField >= field.radius) continue;

        const falloff = 1 - distanceToField / field.radius;
        const travel = Math.min(field.strength * falloff * step, 16);
        const direction = polarity === 1 ? 1 : -1;
        const amount = polarity === 1
          ? Math.min(travel, Math.max(0, distanceToField - (field.stopRadius ?? 18)))
          : travel;
        if (amount <= 0) continue;

        const displacement = objectDisplacements.get(id) ?? { item, x: 0, y: 0 };
        displacement.x += dx / distanceToField * amount * direction;
        displacement.y += dy / distanceToField * amount * direction;
        objectDisplacements.set(id, displacement);
      }
    }

    // Object fields also combine before movement, with a strict per-tick
    // displacement cap so overlapping wells cannot accelerate a relic without bound.
    for (const [id, displacement] of objectDisplacements) {
      const item = displacement.item;
      const position = this.objectPositions.get(id);
      if (!item || !position) continue;
      const magnitude = Math.hypot(displacement.x, displacement.y);
      const scale = magnitude > 16 ? 16 / magnitude : 1;
      const bounds = item.bounds ?? {
        minX: item.x - 280, maxX: item.x + 420,
        minY: item.y - 100, maxY: item.y + 100
      };
      this.#moveMagneticObject(
        item, position, displacement.x * scale, displacement.y * scale,
        bounds, solids
      );
      this.#syncObjectState(item);
    }

    const maxAcceleration = 260;
    for (const [player, force] of playerForces) {
      const magnitude = Math.hypot(force.x, force.y);
      const scale = magnitude > maxAcceleration ? maxAcceleration / magnitude : 1;
      player.vx = Math.max(-300, Math.min(300, player.vx + force.x * scale * step));
      player.vy = Math.max(-260, Math.min(260, player.vy + force.y * scale * step));
    }
  }

  #moveMagneticObject(item, position, dx, dy, bounds, solids) {
    const halfWidth = (item.w ?? 48) / 2;
    const halfHeight = (item.h ?? 38) / 2;
    const moveAxis = (axis, delta) => {
      if (!delta) return;
      const steps = Math.max(1, Math.ceil(Math.abs(delta) / 8));
      const increment = delta / steps;
      for (let index = 0; index < steps; index += 1) {
        const previous = position[axis];
        const next = previous + increment;
        const nextX = axis === 'x' ? next : position.x;
        const nextY = axis === 'y' ? next : position.y;
        if (nextX < bounds.minX || nextX > bounds.maxX ||
            nextY < bounds.minY || nextY > bounds.maxY) break;

        const left = nextX - halfWidth, right = nextX + halfWidth;
        const top = nextY - halfHeight, bottom = nextY + halfHeight;
        const oldBottom = position.y + halfHeight;
        const blocker = solids.find(rect => {
          const overlapsX = right > rect.x && left < rect.x + rect.w;
          if (!overlapsX) return false;
          if (rect.oneWay) {
            return axis === 'y' && increment > 0 && oldBottom <= rect.y && bottom >= rect.y;
          }
          return bottom > rect.y && top < rect.y + rect.h;
        });
        if (blocker) {
          if (axis === 'y' && increment > 0 && oldBottom <= blocker.y) position.y = blocker.y - halfHeight;
          else if (axis === 'y' && increment < 0 && position.y - halfHeight >= blocker.y + blocker.h) {
            position.y = blocker.y + blocker.h + halfHeight;
          }
          break;
        }
        position[axis] = next;
      }
    };

    // Resolve each axis separately and in small deterministic steps. One-way
    // platforms only stop downward crossings; solid platforms block all sides.
    moveAxis('x', dx);
    moveAxis('y', dy);
  }

  #updatePressurePlates(actors, dt, sensorEnemies = []) {
    for (const plate of this.devices.filter(item => item.type === 'plate')) {
      const platePosition = this.#position(plate), width = plate.w ?? 84, height = plate.h ?? 28;
      const left = platePosition.x - width / 2, top = platePosition.y - height / 2;
      const linkedIds = plate.linkedObjects ?? (plate.linkedObject ? [plate.linkedObject] : null);
      const acceptedTags = plate.acceptedTags ? new Set(plate.acceptedTags) : null;
      const occupants = [];
      const playerIndices = [];
      if (plate.acceptPushable !== false) {
        for (const item of this.devices.filter(device => device.pushable)) {
          if (linkedIds && !linkedIds.includes(item.id)) continue;
          if (acceptedTags && !item.tags?.some(tag => acceptedTags.has(tag))) continue;
          const position = this.objectPositions.get(item.id), objectWidth = item.w ?? 48, objectHeight = item.h ?? 38;
          if (position.x + objectWidth / 2 > left && position.x - objectWidth / 2 < left + width &&
              position.y + objectHeight / 2 > top && position.y - objectHeight / 2 < top + height) occupants.push(`object:${item.id}`);
        }
      }
      if (plate.acceptPlayer) {
        actors.forEach(({ player, index = 0, fall }) => {
          if (player && player.alive !== false && (!Number.isFinite(fall) || fall <= 0) && player.x < left + width && player.x + player.width > left &&
              player.y < top + height && player.y + player.height > top) {
            occupants.push(`player:${index}`);
            playerIndices.push(index);
          }
        });
      }
      if (plate.acceptEnemies) {
        for (const enemy of sensorEnemies) {
          if (!enemy || enemy.dead || !Number.isFinite(enemy.x) || !Number.isFinite(enemy.y)) continue;
          const enemyWidth = enemy.w ?? 30, enemyHeight = enemy.h ?? 24;
          if (enemy.x < left + width && enemy.x + enemyWidth > left &&
              enemy.y < top + height && enemy.y + enemyHeight > top) occupants.push(`enemy:${enemy.id}`);
        }
      }
      if (plate.acceptShade) {
        for (const actor of actors) {
          const shade = actor?.shadeActor;
          if (!shade || ![shade.x, shade.y, shade.width, shade.height].every(Number.isFinite)) continue;
          if (shade.x < left + width && shade.x + shade.width > left &&
              shade.y < top + height && shade.y + shade.height > top) {
            occupants.push(`shade:${actor.ownerIndex ?? 0}`);
          }
        }
      }
      if (plate.acceptCreatures) {
        for (const creature of this.schools) {
          const creatureWidth = creature.w ?? 40, creatureHeight = creature.h ?? 28;
          const centerOnPlate = creature.x - creatureWidth / 2 < left + width &&
            creature.x + creatureWidth / 2 > left &&
            creature.y - creatureHeight / 2 < top + height &&
            creature.y + creatureHeight / 2 > top;
          const memberOnPlate = creature.members?.some(member =>
            member.x - 7 < left + width && member.x + 7 > left &&
            member.y - 7 < top + height && member.y + 7 > top
          ) ?? false;
          if (centerOnPlate || memberOnPlate) occupants.push(`creature:school:${creature.id}`);
        }
        for (const creature of this.companions) {
          const creatureWidth = creature.w ?? 34, creatureHeight = creature.h ?? 28;
          if (creature.x - creatureWidth / 2 < left + width && creature.x + creatureWidth / 2 > left &&
              creature.y - creatureHeight / 2 < top + height && creature.y + creatureHeight / 2 > top) {
            occupants.push(`creature:companion:${creature.id}`);
          }
        }
      }

      const requiredCount = plate.requiredCount ?? 1;
      const releaseCount = plate.releaseCount ?? requiredCount;
      const holdMs = plate.holdMs ?? 0;
      const wasActive = this.states.get(plate.id) === true;
      const count = occupants.length;
      const qualifies = count >= requiredCount;
      const remainsActive = wasActive && count >= releaseCount;
      let elapsed = this.plateHoldTimes.get(plate.id) ?? 0;
      if (plate.latch === true) {
        if (wasActive) elapsed = Math.max(elapsed, holdMs);
        else elapsed = qualifies ? Math.min(holdMs, elapsed + dt * 1000) : 0;
      } else {
        if (wasActive) elapsed = remainsActive ? Math.max(elapsed, holdMs) : 0;
        else elapsed = qualifies ? Math.min(holdMs, elapsed + dt * 1000) : 0;
      }
      const active = plate.latch === true
        ? wasActive || (qualifies && elapsed >= holdMs)
        : wasActive ? remainsActive : qualifies && elapsed >= holdMs;
      if (active && plate.latch === true) elapsed = Math.max(elapsed, holdMs);
      this.plateHoldTimes.set(plate.id, elapsed);
      this.plateOccupancy.set(plate.id, { count, required: requiredCount, elapsedMs: elapsed, holdMs });
      this.platePlayerOccupancy.set(plate.id, playerIndices);
      this.states.set(plate.id, active);
      if (active !== wasActive) {
        this.events?.emit?.(active ? 'puzzle.plateActivated' : 'puzzle.plateReleased', {
          puzzleId: this.config.id, plateId: plate.id, count, requiredCount, releaseCount
        });
      }
    }
  }

  #updateHarmonyGates(actors) {
    const activePlayers = actors.filter(actor => actor.player && actor.player.alive !== false &&
      (!Number.isFinite(actor.fall) || actor.fall <= 0));
    for (const gate of this.harmonyGates) {
      if (this.states.get(gate.outputDeviceId) === true) continue;
      let mode = null;
      if (activePlayers.length >= 2) {
        const [aCall, bCall] = gate.calls;
        const a = this.harmonyCallHistory.filter(item => item.call === aCall);
        const b = this.harmonyCallHistory.filter(item => item.call === bCall);
        if (a.some(left => b.some(right => left.playerIndex !== right.playerIndex &&
            Math.abs(left.atMs - right.atMs) <= gate.windowMs))) mode = 'harmony';
      } else if (activePlayers.length === 1 && gate.soloFallbackDeviceId &&
          this.states.get(gate.soloFallbackDeviceId) === true) mode = 'solo-fallback';
      if (!mode) continue;
      const output = this.deviceById.get(gate.outputDeviceId);
      this.states.set(gate.outputDeviceId, true);
      if (output) output.revealMs = Math.max(output.revealMs ?? 0, 1400);
      if (this.callWaves.length >= 16) this.callWaves.shift();
      const position = output ? this.#position(output) : { x: 0, y: 0 };
      this.callWaves.push({ x: position.x, y: position.y, call: 'harmony-response',
        playerIndex: -1, remainingMs: 900, durationMs: 900 });
      this.events?.emit?.('puzzle.harmonyGateOpened', {
        puzzleId: this.config.id, gateId: gate.id, outputDeviceId: gate.outputDeviceId,
        mode, calls: mode === 'harmony' ? [...gate.calls] : []
      });
      this.events?.emit?.('puzzle.callResponse', {
        puzzleId: this.config.id, gateId: gate.id, source: mode, x: position.x, y: position.y
      });
      this.#refreshCompletion(true);
    }
  }

  #updateCooperativeGroups(actors) {
    const activePlayers = actors.filter(actor => actor.player && actor.player.alive !== false &&
      (!Number.isFinite(actor.fall) || actor.fall <= 0));
    for (const group of this.cooperativeGroups) {
      const soloMode = activePlayers.length < group.roles.length;
      const rolesSatisfied = group.roles.every(role =>
        this.states.get(role.plateId) === true &&
        (this.platePlayerOccupancy.get(role.plateId) ?? []).includes(role.playerIndex));
      const soloSatisfied = soloMode && Boolean(group.soloFallbackDeviceId) &&
        this.states.get(group.soloFallbackDeviceId) === true;
      const active = soloMode ? soloSatisfied : rolesSatisfied;
      const output = this.deviceById.get(group.outputDeviceId);
      const wasActive = this.states.get(group.outputDeviceId) === true;
      this.states.set(group.outputDeviceId, active);
      if (active !== wasActive) {
        this.events?.emit?.(active ? 'puzzle.cooperativeGroupActivated' : 'puzzle.cooperativeGroupReleased', {
          puzzleId: this.config.id, groupId: group.id, outputDeviceId: group.outputDeviceId,
          mode: soloMode ? 'solo-fallback' : 'cooperative',
          rolePlateIds: group.roles.map(role => role.plateId)
        });
      }
      if (output) output.revealMs = active ? Math.max(output.revealMs ?? 0, 1200) : 0;
    }
  }

  #refreshCompletion(emit) {
    if (!this.config) { this.completed = true; return; }
    const next = (this.config.required ?? []).every(item => this.states.get(item.deviceId) === item.value);
    if (next && !this.completed && emit) this.events?.emit?.('puzzle.completed', { puzzleId: this.config.id });
    this.completed = next;
  }

  serialize() {
    if (!this.config) return null;
    return { id: this.config.id, states: Object.fromEntries(this.states), objects: Object.fromEntries([...this.objectPositions].map(([id, position]) => [id, { ...position }])), iceFloeAngles: Object.fromEntries([...this.iceFloeMotion].map(([id, motion]) => [id, motion.angle])), waterLevels: Object.fromEntries(this.waterSurfaceLevels), kelpGrowth: Object.fromEntries(this.kelpFields.map(field => [field.id, field.growth])), shootableTimers: Object.fromEntries(this.shootableTimers), phases: Object.fromEntries(this.phaseTimes), plateHoldTimes: Object.fromEntries(this.plateHoldTimes), schools: this.schools.map(school => ({ id: school.id, x: school.x, y: school.y, lureSatisfied: school.lureSatisfied === true, ...(school.members ? { members: school.members.map(member => ({ ...member })), scatterState: school.scatterState, scatterRemaining: school.scatterRemaining, reformRemaining: school.reformRemaining, scatterDestinations: [...school.scatterDestinations.values()].map(item => ({ ...item })) } : {}) })), companions: Object.fromEntries(this.companions.map(companion => [companion.id, { x: companion.x, y: companion.y, mode: companion.mode, taskIndex: companion.taskIndex, ownerIndex: companion.ownerIndex ?? 0, waitX: companion.waitX ?? companion.x, waitY: companion.waitY ?? companion.y }])), sequenceProgress: this.sequenceProgress, completed: this.completed, processedHuntEventIds: [...this.processedHuntEventIds], ...(this.predatorPreyRuntime ? { predatorPrey: { roster: this.predatorPreyRuntime.roster.map(actor => ({ ...actor })), assignments: this.predatorPreyRuntime.assignments.map(item => ({ ...item })), huntStates: { ...this.predatorPreyRuntime.huntStates }, tickId: this.predatorPreyRuntime.tickId } } : {}) };
  }

  validateSnapshot(snapshot) {
    if (!this.config || !snapshot || snapshot.id !== this.config.id || !snapshot.states || typeof snapshot.states !== 'object' ||
        !Number.isInteger(snapshot.sequenceProgress) || snapshot.sequenceProgress < 0 ||
        snapshot.sequenceProgress > (this.config.sequence?.length ?? 0) || typeof snapshot.completed !== 'boolean') {
      throw new TypeError('Invalid saved puzzle state');
    }
    const expected = new Map(this.devices.map(item => [item.id, item]));
    const keys = Object.keys(snapshot.states);
    const missing = [...expected.keys()].filter(id => !Object.hasOwn(snapshot.states, id));
    if (keys.some(id => !expected.has(id) || !validState(expected.get(id), snapshot.states[id])) ||
        missing.some(id => !expected.get(id).external && !expected.get(id).optionalOnRestore)) {
      throw new TypeError('Saved puzzle devices do not match the active level');
    }
    const shootableTimers = snapshot.shootableTimers ?? {};
    const shootableTimerKeys = Object.keys(shootableTimers);
    const temporaryShootables = this.devices.filter(item => item.shootable === true && item.temporaryMs != null);
    if (snapshot.shootableTimers != null && (
      typeof snapshot.shootableTimers !== 'object' || Array.isArray(snapshot.shootableTimers) ||
      shootableTimerKeys.some(id => {
        const device = temporaryShootables.find(item => item.id === id);
        const remaining = shootableTimers[id];
        return !device || snapshot.states[id] !== true || !Number.isFinite(remaining) ||
          remaining <= 0 || remaining > device.temporaryMs;
      }) ||
      temporaryShootables.some(device => snapshot.states[device.id] === true &&
        !Object.hasOwn(shootableTimers, device.id))
    )) throw new TypeError('Saved Seedshot timers do not match the active puzzle');
    const waterDefinitions = this.waterVolumes ?? [];
    const waterLevels = snapshot.waterLevels ?? {};
    const waterLevelKeys = Object.keys(waterLevels);
    if ((snapshot.waterLevels != null && (typeof snapshot.waterLevels !== 'object' || Array.isArray(snapshot.waterLevels))) ||
        waterLevelKeys.some(id => !waterDefinitions.some(volume => volume.id === id)) ||
        waterDefinitions.some(volume => {
          if (snapshot.waterLevels != null && !Object.hasOwn(waterLevels, volume.id)) return true;
          const level = waterLevels[volume.id];
          return level == null ? false : !Number.isFinite(level) || level < volume.y || level > volume.y + volume.h;
        })) throw new TypeError('Saved water levels do not match the active puzzle');
    const floeDefinitions = this.iceFloes ?? [];
    const floeAngles = snapshot.iceFloeAngles ?? {};
    const floeAngleKeys = Object.keys(floeAngles);
    if ((snapshot.iceFloeAngles != null && (typeof snapshot.iceFloeAngles !== 'object' || Array.isArray(snapshot.iceFloeAngles) ||
        floeAngleKeys.length !== floeDefinitions.length || floeAngleKeys.some(id => !floeDefinitions.some(floe => floe.id === id)))) ||
        (snapshot.iceFloeAngles != null && floeDefinitions.some(floe =>
          !Number.isFinite(floeAngles[floe.id]) || floeAngles[floe.id] < 0 || floeAngles[floe.id] >= Math.PI * 2))) {
      throw new TypeError('Saved ice floe angles do not match the active puzzle');
    }
    const kelpDefinitions = this.kelpFields ?? [];
    const kelpGrowth = snapshot.kelpGrowth ?? {};
    const kelpGrowthKeys = Object.keys(kelpGrowth);
    if ((snapshot.kelpGrowth != null && (typeof snapshot.kelpGrowth !== 'object' || Array.isArray(snapshot.kelpGrowth) ||
        kelpGrowthKeys.length !== kelpDefinitions.length || kelpGrowthKeys.some(id => !kelpDefinitions.some(field => field.id === id)))) ||
        (snapshot.kelpGrowth != null && kelpDefinitions.some(field => !Number.isFinite(kelpGrowth[field.id]) || kelpGrowth[field.id] < 0 || kelpGrowth[field.id] > 1))) {
      throw new TypeError('Saved kelp growth does not match the active puzzle');
    }
    const phaseDefinitions = this.config.phases ?? [];
    const phaseKeys = Object.keys(snapshot.phases ?? {});
    if ((phaseDefinitions.length && (!snapshot.phases || typeof snapshot.phases !== 'object' || phaseKeys.length !== phaseDefinitions.length)) ||
        phaseDefinitions.some(phase => !Number.isFinite(snapshot.phases?.[phase.id]) || snapshot.phases[phase.id] < 0 || snapshot.phases[phase.id] >= phase.periodMs) ||
        (!phaseDefinitions.length && phaseKeys.length > 0)) throw new TypeError('Saved puzzle phases do not match the active level');
    const pushables = this.devices.filter(item => item.pushable);
    const objectKeys = Object.keys(snapshot.objects ?? {});
    if (!snapshot.objects || typeof snapshot.objects !== 'object' ||
        objectKeys.some(id => !pushables.some(item => item.id === id)) ||
        pushables.some(item => {
          const position = snapshot.objects[item.id];
          if (!position) return !item.optionalOnRestore;
          const bounds = item.bounds ?? { minX: item.x - 280, maxX: item.x + 420, minY: item.y - 100, maxY: item.y + 100 };
          return !Number.isFinite(position.x) || !Number.isFinite(position.y) ||
            position.x < bounds.minX || position.x > bounds.maxX ||
            position.y < bounds.minY || position.y > bounds.maxY;
        })) throw new TypeError('Saved movable puzzle objects do not match the active level');
    const plates = this.devices.filter(item => item.type === 'plate');
    const holdTimes = snapshot.plateHoldTimes;
    const holdTimeKeys = Object.keys(holdTimes ?? {});
    if (holdTimes != null && (typeof holdTimes !== 'object' || Array.isArray(holdTimes) ||
        holdTimeKeys.some(id => !plates.some(plate => plate.id === id)) ||
        plates.some(plate => {
          const elapsed = holdTimes[plate.id];
          if (elapsed == null) return !plate.optionalOnRestore;
          return !Number.isFinite(elapsed) || elapsed < 0 || elapsed > (plate.holdMs ?? 0);
        }))) {
      throw new TypeError('Saved pressure plate timers do not match the active level');
    }
    if (holdTimes != null && plates.some(plate =>
      snapshot.states[plate.id] === true && (holdTimes[plate.id] ?? 0) < (plate.holdMs ?? 0)
    )) {
      throw new TypeError('Saved pressure plate activation is inconsistent with its dwell timer');
    }
    const processedHuntEventIds = snapshot.processedHuntEventIds ?? [];
    if (!Array.isArray(processedHuntEventIds) || processedHuntEventIds.length > 512 ||
        processedHuntEventIds.some(id => typeof id !== 'string' || !id || id.length > 128) ||
        new Set(processedHuntEventIds).size !== processedHuntEventIds.length) {
      throw new TypeError('Saved hunt event ledger is invalid');
    }
    const savedPredatorPrey = snapshot.predatorPrey;
    const runtime = this.predatorPreyRuntime;
    if (runtime == null && savedPredatorPrey != null) {
      throw new TypeError('Saved predator-prey runtime does not match the active level');
    }
    if (runtime != null && savedPredatorPrey != null) {
      if (!Array.isArray(savedPredatorPrey.roster) ||
          savedPredatorPrey.roster.length !== runtime.roster.length ||
          !Array.isArray(savedPredatorPrey.assignments) ||
          savedPredatorPrey.assignments.length > runtime.roster.length ||
          !savedPredatorPrey.huntStates || typeof savedPredatorPrey.huntStates !== 'object' ||
          Array.isArray(savedPredatorPrey.huntStates) ||
          !Number.isSafeInteger(savedPredatorPrey.tickId) || savedPredatorPrey.tickId < 0) {
        throw new TypeError('Saved predator-prey runtime does not match the active level');
      }
      const dynamicFields = new Set([
        'x', 'y', 'active', 'lifecycleState', 'recoveryPolicy', 'recoveryRemaining', 'huntable',
        'vx', 'vy', 'heading', 'cooldownRemaining', 'huntState',
      ]);
      const savedById = new Map();
      for (const actor of savedPredatorPrey.roster) {
        const original = runtime.roster.find(item => item.id === actor?.id);
        const staticActor = Object.fromEntries(Object.entries(actor ?? {})
          .filter(([key]) => !dynamicFields.has(key)));
        const originalStatic = Object.fromEntries(Object.entries(original ?? {})
          .filter(([key]) => !dynamicFields.has(key)));
        const role = actor && runtime.speciesRegistry.get(actor.species_id)?.ecosystem_role;
        if (!original || JSON.stringify(staticActor) !== JSON.stringify(originalStatic) ||
            savedById.has(actor.id) || typeof actor.active !== 'boolean' ||
            !Number.isFinite(actor.x) || !Number.isFinite(actor.y) ||
            actor.x < runtime.bounds[0] || actor.x > runtime.bounds[2] ||
            actor.y < runtime.bounds[1] || actor.y > runtime.bounds[3] ||
            (actor.lifecycleState != null && ![
              'active', 'fleeing', 'in-refuge', 'consumed', 'scattered',
              'recovering', 'returned', 'displaced'
            ].includes(actor.lifecycleState)) ||
            (actor.lifecycleState != null && ((actor.lifecycleState === 'consumed' && actor.active !== false) ||
              (actor.lifecycleState !== 'consumed' && actor.lifecycleState !== 'recovering' && actor.active !== true))) ||
            ['vx', 'vy'].some(key => key in actor &&
              (!Number.isFinite(actor[key]) || Math.abs(actor[key]) > 400)) ||
            ('heading' in actor && !Number.isFinite(actor.heading)) ||
            (actor.recoveryPolicy != null && (role !== 'prey' ||
              !['return_to_school', 'respawn_at_origin', 'remain_absent'].includes(actor.recoveryPolicy))) ||
            (actor.recoveryRemaining != null && (role !== 'prey' ||
              !Number.isFinite(actor.recoveryRemaining) || actor.recoveryRemaining < 0 ||
              actor.recoveryRemaining > PREY_RECOVERY_DELAY_SECONDS)) ||
            ('huntable' in actor && typeof actor.huntable !== 'boolean') ||
            ('huntable' in original && !('huntable' in actor)) ||
            (actor.lifecycleState === 'returned' && !('huntable' in actor)) ||
            (actor.lifecycleState === 'recovering' &&
              (!actor.recoveryPolicy || actor.recoveryPolicy === 'remain_absent' ||
               !Number.isFinite(actor.recoveryRemaining) || actor.recoveryRemaining <= 0)) ||
            (actor.lifecycleState === 'returned' && actor.huntable === false &&
              (!actor.recoveryPolicy || actor.recoveryPolicy === 'remain_absent' ||
               !Number.isFinite(actor.recoveryRemaining) || actor.recoveryRemaining <= 0 ||
               actor.recoveryRemaining > PREY_RECOVERY_GRACE_SECONDS)) ||
            (['consumed', 'scattered', 'displaced'].includes(actor.lifecycleState) &&
              actor.recoveryPolicy != null && actor.recoveryPolicy !== 'remain_absent' &&
              (!Number.isFinite(actor.recoveryRemaining) || actor.recoveryRemaining <= 0)) ||
            (actor.cooldownRemaining != null && (role !== 'predator' ||
              !Number.isFinite(actor.cooldownRemaining) || actor.cooldownRemaining < 0 ||
              actor.cooldownRemaining > 60)) ||
            (actor.huntState != null && (role !== 'predator' || actor.huntState !== 'cooldown'))) {
          throw new TypeError('Saved predator-prey roster does not match the authored runtime');
        }
        savedById.set(actor.id, actor);
      }
      if (savedById.size !== runtime.roster.length) {
        throw new TypeError('Saved predator-prey roster is incomplete');
      }
      const predatorCounts = new Map();
      for (const actor of savedById.values()) {
        if (actor.active && runtime.speciesRegistry.get(actor.species_id)?.ecosystem_role === 'predator') {
          predatorCounts.set(actor.species_id, (predatorCounts.get(actor.species_id) ?? 0) + 1);
        }
      }
      const activeTags = new Set(runtime.puzzleTags.filter(id => this.states.get(id) === true));
      const assignedPredators = new Set(), assignedPrey = new Set(), relationshipCounts = new Map();
      for (const item of savedPredatorPrey.assignments) {
        const predator = savedById.get(item?.predatorId);
        const prey = savedById.get(item?.targetId);
        const relationship = runtime.relationships.find(entry => entry.id === item?.relationshipId);
        if (!predator || !prey || !relationship ||
            assignedPredators.has(predator.id) || assignedPrey.has(prey.id) ||
            !predator.active || !prey.active || predator.huntState === 'cooldown' ||
            (predator.cooldownRemaining ?? 0) > 0 ||
            runtime.speciesRegistry.get(predator.species_id)?.ecosystem_role !== 'predator' ||
            runtime.speciesRegistry.get(prey.species_id)?.ecosystem_role !== 'prey' ||
            relationship.enabled !== true || relationship.predator_species !== predator.species_id ||
            relationship.prey_species !== prey.species_id || prey.protected === true ||
            prey.huntable === false ||
            (prey.lifecycleState != null && !['active', 'fleeing', 'returned'].includes(prey.lifecycleState)) ||
            (predatorCounts.get(predator.species_id) ?? 0) < relationship.min_predator_count ||
            relationship.puzzle_tags.some(tag => !activeTags.has(tag))) {
          throw new TypeError('Saved predator-prey assignment is inconsistent');
        }
        assignedPredators.add(predator.id);
        assignedPrey.add(prey.id);
        const count = (relationshipCounts.get(relationship.id) ?? 0) + 1;
        if (relationship.max_active_hunts !== null && count > relationship.max_active_hunts) {
          throw new TypeError('Saved predator-prey assignment exceeds relationship capacity');
        }
        relationshipCounts.set(relationship.id, count);
      }
      const allowedHuntKeys = new Set([
        'state', 'telegraph', 'captureReady', 'telegraphRemaining', 'unreachableFor', 'cooldownRemaining',
      ]);
      for (const [id, state] of Object.entries(savedPredatorPrey.huntStates)) {
        const actor = savedById.get(id);
        if (!actor || runtime.speciesRegistry.get(actor.species_id)?.ecosystem_role !== 'predator' ||
            !state || typeof state !== 'object' || Array.isArray(state) ||
            !['idle', 'alert', 'pursuit', 'capture', 'cooldown', 'recover'].includes(state.state) ||
            Object.keys(state).some(key => !allowedHuntKeys.has(key)) ||
            ['telegraph', 'captureReady'].some(key => key in state && typeof state[key] !== 'boolean') ||
            ['telegraphRemaining', 'unreachableFor', 'cooldownRemaining'].some(key =>
              key in state && (!Number.isFinite(state[key]) || state[key] < 0 ||
                state[key] > (key === 'telegraphRemaining' ? 10 : 60))) ||
            (state.state === 'cooldown' && assignedPredators.has(id))) {
          throw new TypeError('Saved predator-prey hunt state is inconsistent');
        }
      }
    }
    const schoolData = snapshot.schools ?? [];
    if (!Array.isArray(schoolData) || schoolData.length > this.schools.length ||
        schoolData.some(saved => !saved || !this.schools.some(school => school.id === saved.id) ||
          !Number.isFinite(saved.x) || !Number.isFinite(saved.y) || typeof saved.lureSatisfied !== 'boolean') ||
        this.schools.some(school => {
          const saved = schoolData.find(item => item.id === school.id);
          if (!saved) return false;
          if (school.bounds && (saved.x < school.bounds.minX || saved.x > school.bounds.maxX ||
              saved.y < school.bounds.minY || saved.y > school.bounds.maxY)) return true;
          if (!school.members || saved.members == null) return false;
          return !Array.isArray(saved.members) || saved.members.length !== school.members.length ||
            new Set(saved.members.map(member => member?.id)).size !== school.members.length ||
            saved.members.some(member => !member || !school.members.some(original => original.id === member.id) ||
              !Number.isFinite(member.x) || !Number.isFinite(member.y) ||
              member.x < school.bounds.minX || member.x > school.bounds.maxX ||
              member.y < school.bounds.minY || member.y > school.bounds.maxY) ||
            !['schooling', 'scattered', 'reforming'].includes(saved.scatterState) ||
            !Number.isFinite(saved.scatterRemaining) || saved.scatterRemaining < 0 ||
            saved.scatterRemaining > (school.scatterSeconds ?? 1.5) ||
            !Number.isFinite(saved.reformRemaining) || saved.reformRemaining < 0 ||
            saved.reformRemaining > (school.reformSeconds ?? 1) ||
            !Array.isArray(saved.scatterDestinations) || saved.scatterDestinations.length > school.members.length ||
            (saved.scatterState !== 'schooling' && saved.scatterDestinations.length !== school.members.length) ||
            (saved.scatterState === 'schooling' &&
              (saved.scatterRemaining !== 0 || saved.reformRemaining !== 0 || saved.scatterDestinations.length !== 0)) ||
            (saved.scatterState === 'scattered' &&
              (saved.scatterRemaining <= 0 || saved.reformRemaining !== 0)) ||
            (saved.scatterState === 'reforming' &&
              (saved.scatterRemaining !== 0 || saved.reformRemaining <= 0)) ||
            new Set(saved.scatterDestinations.map(item => item?.memberId)).size !== saved.scatterDestinations.length ||
            saved.scatterDestinations.some(item => !item ||
              !school.members.some(member => member.id === item.memberId) ||
              !school.scatterSafePoints.some(point => point.id === item.destinationId) ||
              !Number.isFinite(item.x) || !Number.isFinite(item.y) ||
              item.x < school.bounds.minX || item.x > school.bounds.maxX ||
              item.y < school.bounds.minY || item.y > school.bounds.maxY);
        })) throw new TypeError('Saved glowfish school states do not match the active level');
    const companionData = snapshot.companions ?? {};
    if (typeof companionData !== 'object' || Array.isArray(companionData) || Object.keys(companionData).some(id => !this.companions.some(companion => companion.id === id)) || this.companions.some(companion => {
      const saved = companionData[companion.id];
      if (!saved) return false;
      return !Number.isFinite(saved.x) || !Number.isFinite(saved.y) || !['follow','wait','assist'].includes(saved.mode) ||
        !Number.isInteger(saved.taskIndex) || saved.taskIndex < 0 || saved.taskIndex > companion.tasks.length ||
        !Number.isInteger(saved.ownerIndex ?? 0) || (saved.ownerIndex ?? 0) < 0 || (saved.ownerIndex ?? 0) > 1 ||
        saved.x < companion.bounds.minX || saved.x > companion.bounds.maxX || saved.y < companion.bounds.minY || saved.y > companion.bounds.maxY ||
        !Number.isFinite(saved.waitX ?? saved.x) || !Number.isFinite(saved.waitY ?? saved.y) ||
        (saved.waitX ?? saved.x) < companion.bounds.minX || (saved.waitX ?? saved.x) > companion.bounds.maxX ||
        (saved.waitY ?? saved.y) < companion.bounds.minY || (saved.waitY ?? saved.y) > companion.bounds.maxY;
    })) throw new TypeError('Saved companion states do not match the active level');
    const solved = (this.config.required ?? []).every(item => {
      if (!missing.includes(item.deviceId)) return snapshot.states[item.deviceId] === item.value;
      const missingDevice = expected.get(item.deviceId);
      return missingDevice?.external === true || snapshot.completed === true;
    });
    if (snapshot.completed !== solved) throw new TypeError('Saved puzzle completion state is inconsistent');
    const order = this.config.sequence ?? [];
    if (order.some((id, index) => snapshot.states[id] !== (index < snapshot.sequenceProgress))) {
      throw new TypeError('Saved puzzle sequence state is inconsistent');
    }
    return true;
  }

  restore(snapshot) {
    this.validateSnapshot(snapshot);
    this.callWhistleHeld.clear();
    this.callPulseHeld.clear();
    this.callCooldowns.clear();
    this.callResponseCooldowns.clear();
    this.callWaves.length = 0;
    this.harmonyCallHistory.length = 0;
    this.acousticMemoryRecords.length = 0;
    this.acousticMemoryPlayback = null;
    this.acousticMemoryWaves.length = 0;
    this.echoTraces = this.echoTraces.filter(trace => trace.memoryReplay !== true);
    this.states = new Map(this.devices.map(item => [item.id,
      Object.hasOwn(snapshot.states, item.id) ? snapshot.states[item.id] : defaultDeviceState(item)
    ]));
    this.shootableTimers = new Map();
    for (const device of this.devices) {
      if (device.shootable !== true || device.temporaryMs == null || this.states.get(device.id) !== true) continue;
      const remainingMs = snapshot.shootableTimers?.[device.id] ?? 0;
      if (remainingMs > 0) this.shootableTimers.set(device.id, remainingMs);
      else this.states.set(device.id, false);
    }
    this.objectPositions = new Map(this.devices.filter(item => item.pushable).map(item => [
      item.id, snapshot.objects?.[item.id] ? { ...snapshot.objects[item.id] } : { x: item.x, y: item.y }
    ]));
    this.phaseTimes = new Map((this.config.phases ?? []).map(phase => [phase.id, snapshot.phases?.[phase.id] ?? phase.offsetMs ?? 0]));
    this.waterSurfaceLevels = new Map(this.waterVolumes.map(volume => [volume.id, snapshot.waterLevels?.[volume.id] ?? volume.surfaceY]));
    this.iceFloeMotion = new Map(this.iceFloes.map(floe => [floe.id, {
      vx: 0, vy: 0, angularVelocity: 0, angle: snapshot.iceFloeAngles?.[floe.id] ?? 0
    }]));
    for (const field of this.kelpFields) {
      field.growth = snapshot.kelpGrowth?.[field.id] ?? field.initialGrowth ?? 0;
      field.flowX = 0; field.flowY = 0;
    }
    this.kelpContacts.clear();
    this.thermalExposure.clear();
    this.waterObjectVelocities.clear();
    this.pressureCooldowns.clear();
    this.pressureWarnings.clear();
    this.pressurePulseMs.clear();
    this.pressureObjectVelocities.clear();
    this.plateHoldTimes = new Map(this.devices.filter(item => item.type === 'plate').map(plate => [plate.id, snapshot.plateHoldTimes?.[plate.id] ?? 0]));
    this.platePlayerOccupancy.clear();
    this.plateOccupancy.clear();
    this.processedHuntEventIds = new Set(snapshot.processedHuntEventIds ?? []);
    if (this.predatorPreyRuntime) {
      const saved = snapshot.predatorPrey;
      this.predatorPreyRuntime.roster = (saved?.roster ?? this.predatorPreyRuntime.roster)
        .map(actor => ({ ...actor }));
      this.predatorPreyRuntime.assignments = (saved?.assignments ?? []).map(item => ({ ...item }));
      this.predatorPreyRuntime.huntStates = { ...(saved?.huntStates ?? {}) };
      this.predatorPreyRuntime.tickId = saved?.tickId ?? 0;
    }
    for (const group of this.cooperativeGroups) this.states.set(group.outputDeviceId, false);
    for (const school of this.schools) {
      const saved = snapshot.schools?.find(item => item.id === school.id);
      school.x = saved?.x ?? school.recovery.x;
      school.y = saved?.y ?? school.recovery.y;
      school.lureSatisfied = saved?.lureSatisfied ?? false;
      if (school.members) {
        const savedMembers = saved?.members ?? school.homeMembers;
        for (const member of school.members) {
          const restored = savedMembers.find(item => item.id === member.id);
          member.x = restored?.x ?? school.x; member.y = restored?.y ?? school.y;
        }
        school.scatterState = saved?.scatterState ?? 'schooling';
        school.scatterRemaining = saved?.scatterRemaining ?? 0;
        school.reformRemaining = saved?.reformRemaining ?? 0;
        school.scatterDestinations = new Map((saved?.scatterDestinations ?? []).map(item => [item.memberId, { ...item }]));
      }
      school.callFollowMs = 0;
      school.callOwnerIndex = null;
      school.followingCall = false;
    }
    for (const companion of this.companions) {
      const saved = snapshot.companions?.[companion.id];
      companion.x = saved?.x ?? companion.x; companion.y = saved?.y ?? companion.y;
      companion.mode = saved?.mode ?? 'follow'; companion.taskIndex = saved?.taskIndex ?? 0; companion.ownerIndex = saved?.ownerIndex ?? 0;
      if (!saved) { companion.x = companion.recovery.x; companion.y = companion.recovery.y; companion.taskIndex = 0; companion.ownerIndex = 0; }
      companion.waitX = saved?.waitX ?? companion.x; companion.waitY = saved?.waitY ?? companion.y;
    }
    this.sequenceProgress = snapshot.sequenceProgress;
    this.completed = snapshot.completed;
    // Boss exposure and station cooldown are encounter-local; saves never restore a free damage window.
    this.bossWindowMs = 0;
    this.bossStationCooldownMs = 0;
    this.bossStationReady = false;
    return true;
  }

  render(ctx) {
    if (!this.config) return;
    if (this.config.id === 'anemone-gardens' && this.states.get('garden-flee-lamp') === true) {
      const field = this.ecosystemFields.find(item => item.id === 'garden-flee-lamp-field');
      if (field) {
        // Match the authored solid baffle and project its far edge to the field radius.
        const lamp = { x: field.center[0], y: field.center[1] };
        // Authored in Level 2 world geometry as a solid floating coral baffle.
        const blocker = { x: 3350, y: 330, w: 20, h: 26 };
        const farTop = { x: blocker.x + blocker.w, y: blocker.y };
        const farBottom = { x: blocker.x + blocker.w, y: blocker.y + blocker.h };
        const project = point => {
          const dx = point.x - lamp.x, dy = point.y - lamp.y;
          const distance = Math.hypot(dx, dy) || 1;
          return { x: lamp.x + dx / distance * field.radius, y: lamp.y + dy / distance * field.radius };
        };
        const shadowTop = project(farTop), shadowBottom = project(farBottom);
        ctx.save();
        ctx.fillStyle = 'rgba(3, 17, 31, 0.48)';
        ctx.strokeStyle = 'rgba(168, 220, 235, 0.72)';
        ctx.lineWidth = 2;
        ctx.beginPath();
        ctx.moveTo(farTop.x, farTop.y);
        ctx.lineTo(farBottom.x, farBottom.y);
        ctx.lineTo(shadowBottom.x, shadowBottom.y);
        ctx.lineTo(shadowTop.x, shadowTop.y);
        ctx.closePath();
        ctx.fill();
        ctx.stroke();
        ctx.fillStyle = '#d7f4ff';
        ctx.font = 'bold 10px system-ui, sans-serif';
        ctx.textAlign = 'center';
        ctx.fillText('OCCLUDED SHADOW', (farTop.x + shadowTop.x) / 2, (farTop.y + shadowTop.y) / 2 - 7);
        ctx.restore();
        ctx.save();
        ctx.globalAlpha = 0.2;
        ctx.fillStyle = '#9deaff';
        ctx.beginPath();
        ctx.arc(field.center[0], field.center[1], field.radius, 0, Math.PI * 2);
        ctx.fill();
        ctx.globalAlpha = 0.82;
        ctx.strokeStyle = '#a8edff';
        ctx.lineWidth = 2;
        ctx.setLineDash([12, 9]);
        ctx.beginPath();
        ctx.arc(field.center[0], field.center[1], field.radius, 0, Math.PI * 2);
        ctx.stroke();
        ctx.setLineDash([]);
        ctx.globalAlpha = 0.95;
        ctx.fillStyle = '#d9f8ff';
        ctx.font = 'bold 11px system-ui, sans-serif';
        ctx.textAlign = 'center';
        ctx.fillText('FLEE-LIGHT FIELD · SOLID GEOMETRY BLOCKS INFLUENCE', field.center[0], field.center[1] - field.radius - 12);
        ctx.restore();
      }
    }
    for (const anchor of this.kelpAnchors) {
      const held = [...this.kelpAnchorHolds.values()].some(item => item.id === anchor.id);
      const color = held ? '#d9ffad' : '#9be8bd';
      ctx.save();
      ctx.globalAlpha = held ? 0.98 : 0.72;
      ctx.strokeStyle = color; ctx.fillStyle = 'rgba(5,35,30,.82)';
      ctx.lineWidth = 3; ctx.shadowColor = color; ctx.shadowBlur = held ? 18 : 8;
      ctx.beginPath(); ctx.arc(anchor.x, anchor.y, 13, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(anchor.x - 4, anchor.y + 8);
      ctx.quadraticCurveTo(anchor.x - 18, anchor.y + 20, anchor.x - 10, anchor.y + 30);
      ctx.moveTo(anchor.x + 4, anchor.y + 8);
      ctx.quadraticCurveTo(anchor.x + 18, anchor.y + 20, anchor.x + 10, anchor.y + 30);
      ctx.stroke();
      ctx.shadowBlur = 0; ctx.fillStyle = '#f1fff5';
      ctx.font = 'bold 9px system-ui, sans-serif'; ctx.textAlign = 'center';
      ctx.fillText(held ? 'RELEASE INTERACT' : 'HOLD INTERACT', anchor.x, anchor.y - 22);
      ctx.restore();
    }
    for (const wave of this.callWaves) {
      const progress = 1 - wave.remainingMs / wave.durationMs;
      const radius = 18 + progress * 230;
      ctx.save();
      ctx.globalAlpha = Math.max(0, 1 - progress);
      const isPulse = wave.call === 'pulse';
      const isContact = wave.call === 'contact' || wave.call === 'contact-response';
      const isWhistleResponse = wave.call === 'whistle-response';
      const isHarmonyResponse = wave.call === 'harmony-response';
      ctx.strokeStyle = isPulse ? '#ffd78a' : isContact ? '#b9f4cf' : isWhistleResponse || isHarmonyResponse ? '#a8ffd9' : '#c9f4ff';
      ctx.shadowColor = isPulse ? '#ffc66e' : isContact || isWhistleResponse || isHarmonyResponse ? '#9dffc2' : '#a4eaff';
      ctx.shadowBlur = 12;
      ctx.lineWidth = isPulse ? 4 : isContact ? 3 : 2.5;
      ctx.setLineDash(isPulse ? [] : isContact ? [2, 7] : [6, 5]);
      for (const scale of (isPulse || isContact ? [1] : [1, 0.7])) {
        ctx.beginPath();
        ctx.arc(wave.x, wave.y, radius * scale, 0, Math.PI * 2);
        ctx.stroke();
      }
      ctx.setLineDash([]);
      ctx.shadowBlur = 0;
      ctx.fillStyle = isPulse ? '#fff0cc' : isContact || isWhistleResponse || isHarmonyResponse ? '#e2ffed' : '#e7fbff';
      ctx.font = 'bold 10px system-ui, sans-serif';
      ctx.textAlign = 'center';
      const caption = wave.call === 'contact-response' ? 'POD RESPONSE' : isHarmonyResponse ? 'HARMONY' : isWhistleResponse ? 'SCHOOL RESPONDS' : isContact ? 'CONTACT CALL' : isPulse ? 'LOW PULSE' : 'WHISTLE';
      ctx.fillText(caption, wave.x, wave.y - radius - 8);
      ctx.restore();
    }
    if (this.bossStation) {
      const station = this.bossStation;
      const ready = this.bossStationReady && this.bossStationCooldownMs <= 0;
      const active = this.bossWindowMs > 0;
      const color = active ? '#fff0a8' : ready ? '#8df4d5' : '#9aafbd';
      ctx.save();
      ctx.globalAlpha = this.completed ? 0.92 : 0.35;
      ctx.strokeStyle = color; ctx.fillStyle = 'rgba(8,28,43,.86)'; ctx.lineWidth = 4;
      ctx.shadowColor = color; ctx.shadowBlur = ready || active ? 18 : 5;
      ctx.beginPath(); ctx.arc(station.x, station.y, 27, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(station.x - 12, station.y); ctx.lineTo(station.x + 12, station.y);
      ctx.moveTo(station.x, station.y - 12); ctx.lineTo(station.x, station.y + 12); ctx.stroke();
      ctx.shadowBlur = 0; ctx.fillStyle = '#f2fbff'; ctx.font = 'bold 12px system-ui, sans-serif'; ctx.textAlign = 'center';
      ctx.fillText(station.label ?? 'GUARDIAN STATION', station.x, station.y - 43);
      if (this.bossStationCooldownMs > 0) {
        ctx.globalAlpha = 0.65; ctx.fillStyle = '#172638'; ctx.fillRect(station.x - 22, station.y + 35, 44, 4);
        ctx.fillStyle = color; ctx.fillRect(station.x - 22, station.y + 35, 44 * (1 - this.bossStationCooldownMs / (station.cooldownMs ?? 2600)), 4);
      }
      ctx.shadowBlur = 0; ctx.fillStyle = color; ctx.font = 'bold 9px system-ui, sans-serif'; ctx.textAlign = 'center';
      ctx.fillText(active ? 'CORE EXPOSED' : this.bossStationCooldownMs > 0 ? 'RECHARGING' : ready ? 'READY · INTERACT' : 'WAIT FOR RECOVERY', station.x, station.y + 54);
      ctx.restore();
    }
    for (const beam of this.config.beams ?? []) {
      const aligned = this.states.get(beam.deviceId) === beam.target;
      ctx.save(); ctx.globalAlpha = aligned ? 0.95 : 0.22;
      ctx.strokeStyle = aligned ? '#fff4a8' : '#9db7c7'; ctx.lineWidth = aligned ? 5 : 3;
      ctx.shadowColor = '#fff4a8'; ctx.shadowBlur = aligned ? 14 : 0;
      ctx.beginPath(); ctx.moveTo(beam.from.x, beam.from.y); ctx.lineTo(beam.to.x, beam.to.y); ctx.stroke(); ctx.restore();
    }
    for (const volume of this.waterVolumes ?? []) {
      const surfaceY = this.waterSurfaceLevels.get(volume.id) ?? volume.surfaceY;
      const active = this.#conditionMet(volume.when) && volume.activeSurfaceY != null;
      const target = active ? volume.activeSurfaceY : volume.surfaceY;
      const moving = Math.abs(target - surfaceY) > 0.5;
      ctx.save();
      ctx.globalAlpha = 0.13; ctx.fillStyle = '#42bfe8';
      ctx.fillRect(volume.x, surfaceY, volume.w, volume.y + volume.h - surfaceY);
      ctx.globalAlpha = 0.82; ctx.strokeStyle = '#8deaff'; ctx.lineWidth = 3;
      ctx.beginPath(); ctx.moveTo(volume.x, surfaceY); ctx.lineTo(volume.x + volume.w, surfaceY); ctx.stroke();
      ctx.fillStyle = '#d9f8ff'; ctx.font = 'bold 10px system-ui, sans-serif'; ctx.textAlign = 'center';
      ctx.fillText(moving ? (target < surfaceY ? 'WATER RISING' : 'WATER FALLING') : active ? 'HIGH WATER' : 'LOW WATER', volume.x + volume.w / 2, surfaceY - 10);
      ctx.restore();
    }
    for (const field of this.thermalFields ?? []) {
      const active = this.#conditionMet(field.when);
      const hot = field.temperature >= 0;
      const color = hot ? '#ffb36b' : '#8ddfff';
      ctx.save();
      ctx.globalAlpha = active ? 0.16 : 0.045;
      ctx.fillStyle = color; ctx.strokeStyle = color; ctx.lineWidth = 2;
      ctx.fillRect(field.x, field.y, field.w, field.h);
      ctx.globalAlpha = active ? 0.72 : 0.18;
      ctx.setLineDash([9, 7]); ctx.strokeRect(field.x, field.y, field.w, field.h); ctx.setLineDash([]);
      ctx.globalAlpha = active ? 0.95 : 0.45;
      ctx.fillStyle = hot ? '#ffe0bd' : '#d8f5ff';
      ctx.font = 'bold 10px system-ui, sans-serif'; ctx.textAlign = 'center';
      ctx.fillText(`${field.label ?? (hot ? 'THERMAL VENT' : 'FROST FIELD')} · ${field.temperature > 0 ? '+' : ''}${field.temperature}°`,
        field.x + field.w / 2, field.y - 9);
      ctx.restore();
    }
    for (const field of this.pressureFields ?? []) {
      const active = this.#conditionMet(field.when);
      const magnitude = Math.hypot(field.vx, field.vy) || 1;
      const ux = field.vx / magnitude, uy = field.vy / magnitude;
      ctx.save(); ctx.globalAlpha = active ? 0.48 : 0.1;
      ctx.fillStyle = 'rgba(255,190,112,.12)'; ctx.strokeStyle = '#ffd18a'; ctx.lineWidth = 2;
      ctx.fillRect(field.x, field.y, field.w, field.h); ctx.strokeRect(field.x, field.y, field.w, field.h);
      for (let x = field.x + 55; x < field.x + field.w - 24; x += 125) {
        const y = field.y + field.h / 2, tipX = x + ux * 34, tipY = y + uy * 34;
        ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(tipX, tipY);
        ctx.lineTo(tipX - ux * 10 - uy * 5, tipY - uy * 10 + ux * 5);
        ctx.moveTo(tipX, tipY); ctx.lineTo(tipX - ux * 10 + uy * 5, tipY - uy * 10 - ux * 5); ctx.stroke();
      }
      ctx.fillStyle = '#fff0d6'; ctx.font = 'bold 10px system-ui, sans-serif'; ctx.textAlign = 'center';
      ctx.fillText(active ? 'PRESSURE FLOW' : 'PRESSURE SEALED', field.x + field.w / 2, field.y - 8);
      ctx.restore();
    }
    for (const current of this.config.currents ?? []) {
      const active = this.#conditionMet(current.when);
      ctx.save(); ctx.globalAlpha = active ? 0.45 : 0.12; ctx.strokeStyle = '#9cecff'; ctx.lineWidth = 3;
      const speed = Math.hypot(current.vx ?? 0, current.vy ?? 0) || 1;
      const ux = (current.vx ?? 0) / speed, uy = (current.vy ?? 0) / speed;
      const tipOffset = 28, headLength = 12, headWidth = 6;
      for (let x = current.x + 38; x < current.x + current.w - 20; x += 95) {
        const y = current.y + current.h / 2;
        const tipX = x + ux * tipOffset, tipY = y + uy * tipOffset;
        const baseX = tipX - ux * headLength, baseY = tipY - uy * headLength;
        const perpX = -uy * headWidth, perpY = ux * headWidth;
        ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(tipX, tipY); ctx.stroke();
        ctx.beginPath();
        ctx.moveTo(tipX, tipY);
        ctx.lineTo(baseX + perpX, baseY + perpY);
        ctx.moveTo(tipX, tipY);
        ctx.lineTo(baseX - perpX, baseY - perpY);
        ctx.stroke();
      }
      ctx.restore();
    }
    for (const field of this.magneticFields ?? []) {
      const polarity = this.states.get(field.controllerDeviceId) ?? 0;
      const conditionActive = this.#conditionMet(field.when);
      const active = conditionActive && (polarity === 1 || polarity === 2);
      const color = polarity === 1 ? '#77dfff' : polarity === 2 ? '#ffb36b' : '#9aafbd';
      ctx.save();
      ctx.globalAlpha = active ? 0.24 : 0.08;
      ctx.strokeStyle = color;
      ctx.lineWidth = active ? 3 : 2;
      ctx.setLineDash([12, 9]);
      ctx.beginPath();
      ctx.arc(field.x, field.y, field.radius, 0, Math.PI * 2);
      ctx.stroke();
      ctx.setLineDash([]);
      if (active) {
        for (let index = 0; index < 8; index += 1) {
          const angle = index * Math.PI / 4;
          const inward = polarity === 1;
          const startRadius = field.radius * (inward ? 0.9 : 0.68);
          const endRadius = field.radius * (inward ? 0.68 : 0.9);
          const startX = field.x + Math.cos(angle) * startRadius;
          const startY = field.y + Math.sin(angle) * startRadius;
          const endX = field.x + Math.cos(angle) * endRadius;
          const endY = field.y + Math.sin(angle) * endRadius;
          ctx.beginPath();
          ctx.moveTo(startX, startY);
          ctx.lineTo(endX, endY);
          ctx.stroke();
        }
      }
      ctx.globalAlpha = active ? 0.88 : 0.42;
      ctx.fillStyle = color;
      ctx.font = 'bold 11px system-ui, sans-serif';
      ctx.textAlign = 'center';
      ctx.fillText(
        !conditionActive || polarity === 0 ? (field.affectsPlayers === true ? 'GRAVITY WELL OFF' : 'MAGNETIC FIELD OFF') : polarity === 1 ? 'ATTRACT' : 'REPEL',
        field.x, field.y - field.radius - 12
      );
      ctx.restore();
    }
    for (const emitter of [...(this.pressureEmitters ?? []), ...(this.pressureRelays ?? [])]) {
      const parent = emitter.emitterId ? this.pressureEmitters.find(source => source.id === emitter.emitterId) : null;
      const active = parent ? this.states.get(parent.deviceId) === true && this.#conditionMet(parent.when) : this.states.get(emitter.deviceId) === true && this.#conditionMet(emitter.when);
      const pulsing = (this.pressurePulseMs.get(emitter.id) ?? 0) > 0;
      const length = emitter.range;
      const angle = Math.atan2(emitter.direction.y, emitter.direction.x);
      ctx.save();
      const warning = (this.pressureWarnings.get(emitter.id) ?? 0) > 0;
      ctx.globalAlpha = active ? (pulsing || warning ? 0.8 : 0.22) : 0.08;
      ctx.strokeStyle = pulsing || warning ? '#ffe4a8' : '#70dcf5';
      ctx.fillStyle = 'rgba(77,205,235,.10)';
      ctx.lineWidth = pulsing || warning ? 4 : 2;
      ctx.beginPath();
      ctx.moveTo(emitter.x, emitter.y);
      ctx.arc(emitter.x, emitter.y, length, angle - (emitter.halfAngle ?? 0.55), angle + (emitter.halfAngle ?? 0.55));
      ctx.closePath();
      ctx.fill(); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(emitter.x, emitter.y);
      ctx.lineTo(emitter.x + emitter.direction.x * Math.min(84, length), emitter.y + emitter.direction.y * Math.min(84, length));
      ctx.stroke();
      ctx.fillStyle = '#d8f8ff'; ctx.font = 'bold 10px system-ui, sans-serif'; ctx.textAlign = 'center';
      ctx.fillText(pulsing ? 'PRESSURE BURST' : warning ? 'PRESSURE WARNING' : active ? 'BURST READY' : 'PRESSURE OFF', emitter.x, emitter.y - 18);
      ctx.restore();
    }
    for (const phase of this.config.phases ?? []) {
      const active = this.#phaseActive(phase.id);
      const x = phase.x ?? 0, y = phase.y ?? 0;
      ctx.save(); ctx.globalAlpha = 0.92; ctx.fillStyle = active ? '#ffd78a' : '#9bb8c8';
      ctx.font = 'bold 12px system-ui, sans-serif'; ctx.textAlign = 'center';
      ctx.fillText(`${phase.label ?? phase.id}: ${active ? (phase.activeLabel ?? 'SURGE') : (phase.restLabel ?? 'LULL')}`, x, y);
      ctx.globalAlpha = 0.28; ctx.fillRect(x - 54, y + 7, 108, 4);
      ctx.globalAlpha = 0.9; ctx.fillRect(x - 54, y + 7, 108 * ((this.phaseTimes.get(phase.id) ?? 0) / phase.periodMs), 4);
      ctx.restore();
    }
    for (const companion of this.companions) {
      ctx.save(); ctx.translate(companion.x, companion.y); ctx.fillStyle = '#b7ffd7'; ctx.strokeStyle = '#e6fff2'; ctx.lineWidth = 2; ctx.shadowColor = '#78f0bd'; ctx.shadowBlur = 14;
      ctx.beginPath(); ctx.ellipse(0, 0, 18, 12, 0, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(-14, 0); ctx.lineTo(-25, -8); ctx.lineTo(-25, 8); ctx.closePath(); ctx.fill();
      ctx.fillStyle = '#163d38'; ctx.beginPath(); ctx.arc(8, -3, 2, 0, Math.PI * 2); ctx.fill(); ctx.restore();
    }
    for (const field of this.kelpFields) {
      if (field.growth <= 0.01) continue;
      const growth = field.growth;
      const flowMagnitude = Math.hypot(field.flowX ?? 0, field.flowY ?? 0);
      const lean = Math.max(-0.45, Math.min(0.45,
        (field.flowX ?? 0) / Math.max(1, flowMagnitude) * Math.min(1, flowMagnitude / 220) * 0.45));
      ctx.save();
      ctx.globalAlpha = 0.35 + growth * 0.6;
      ctx.strokeStyle = '#65cba7'; ctx.fillStyle = '#9be8bd'; ctx.lineWidth = 5;
      const blades = Math.max(3, Math.min(9, Math.floor(field.w / 24)));
      for (let index = 0; index < blades; index += 1) {
        const baseX = field.x + (index + 0.5) * field.w / blades;
        const baseY = field.y + field.h;
        const height = field.h * (0.28 + growth * 0.72) * (0.72 + (index % 3) * 0.12);
        const tipX = baseX + lean * height;
        const tipY = baseY - height;
        ctx.beginPath(); ctx.moveTo(baseX, baseY);
        ctx.quadraticCurveTo(baseX - lean * height * 0.3, baseY - height * 0.58, tipX, tipY);
        ctx.stroke();
        ctx.beginPath(); ctx.ellipse(tipX, tipY + 9, 5, 11, lean, 0, Math.PI * 2); ctx.fill();
      }
      if (field.gate && growth >= (field.gateThreshold ?? 0.92)) {
        ctx.globalAlpha = 0.75;
        ctx.strokeStyle = '#b7f1c8'; ctx.lineWidth = 4; ctx.setLineDash([7, 5]);
        ctx.strokeRect(field.gate.x, field.gate.y, field.gate.w, field.gate.h);
      }
      ctx.restore();
    }
    for (const school of this.schools) {
      if (school.members?.length) {
        ctx.save(); ctx.fillStyle = '#baf7ff'; ctx.shadowColor = '#71eaff'; ctx.shadowBlur = 12;
        for (const member of school.members) {
          ctx.beginPath(); ctx.ellipse(member.x, member.y, 7, 4, 0, 0, Math.PI * 2); ctx.fill();
          ctx.beginPath(); ctx.moveTo(member.x - 5, member.y); ctx.lineTo(member.x - 11, member.y - 4); ctx.lineTo(member.x - 11, member.y + 4); ctx.closePath(); ctx.fill();
        }
        ctx.restore();
        continue;
      }
      ctx.save(); ctx.translate(school.x, school.y); ctx.fillStyle = '#baf7ff'; ctx.shadowColor = '#71eaff'; ctx.shadowBlur = 12;
      for (let i = 0; i < 5; i++) {
        const offset = (i - 2) * 15;
        ctx.beginPath(); ctx.ellipse(offset, Math.sin((school.x + i * 19) * 0.015) * 5, 7, 4, 0, 0, Math.PI * 2); ctx.fill();
        ctx.beginPath(); ctx.moveTo(offset - 5, 0); ctx.lineTo(offset - 11, -4); ctx.lineTo(offset - 11, 4); ctx.closePath(); ctx.fill();
      }
      ctx.restore();
    }
    const livingReef = this.config.id === 'living-reef';
    if (livingReef) {
      const blooms = this.devices.filter(item => (this.config.required ?? []).some(required => required.deviceId === item.id));
      const points = [...blooms.map(item => this.#position(item)), ...(this.config.gateTarget ? [this.config.gateTarget] : [])];
      ctx.save();
      for (let index = 0; index < points.length - 1; index += 1) {
        const from = points[index], to = points[index + 1];
        const lit = index < blooms.length && this.states.get(blooms[index].id) === true;
        const dx = to.x - from.x;
        const control1 = { x: from.x + dx * 0.34, y: from.y - 62 };
        const control2 = { x: from.x + dx * 0.68, y: to.y - 62 };
        ctx.globalAlpha = lit ? 0.78 : 0.13;
        ctx.strokeStyle = lit ? '#8df4d5' : '#9bc9c1';
        ctx.lineWidth = lit ? 5 : 2;
        ctx.shadowColor = '#8df4d5';
        ctx.shadowBlur = lit ? 15 : 0;
        ctx.beginPath();
        ctx.moveTo(from.x, from.y);
        ctx.bezierCurveTo(control1.x, control1.y, control2.x, control2.y, to.x, to.y);
        ctx.stroke();
        if (lit) {
          const progress = (this.elapsedMs % 1500) / 1500;
          for (let dot = 0; dot < 3; dot += 1) {
            const t = (progress + dot / 3) % 1;
            const inverse = 1 - t;
            const x = inverse ** 3 * from.x + 3 * inverse ** 2 * t * control1.x +
              3 * inverse * t ** 2 * control2.x + t ** 3 * to.x;
            const y = inverse ** 3 * from.y + 3 * inverse ** 2 * t * control1.y +
              3 * inverse * t ** 2 * control2.y + t ** 3 * to.y;
            ctx.globalAlpha = 0.95;
            ctx.fillStyle = '#d8fff1';
            ctx.beginPath(); ctx.arc(x, y, 4, 0, Math.PI * 2); ctx.fill();
          }
        }
      }
      ctx.restore();
    }

    for (const item of this.devices) {
      if (!this.#visible(item)) continue;
      const state = this.states.get(item.id), position = this.#position(item);
      const active = state === true || (item.type === 'polarity' ? state !== 0 : (typeof state === 'number' && state === (item.target ?? 1)));
      const sequenceIndex = this.config.sequence?.indexOf(item.id) ?? -1;
      const waitingForSequence = sequenceIndex >= 0 && sequenceIndex === this.sequenceProgress && !active;
      const color = active ? '#8df4c7' : '#f5c879';
      const pulse = Math.min(1, (item.pulseMs ?? 0) / 1250);
      ctx.save(); ctx.translate(position.x, position.y);
      ctx.globalAlpha = item.hidden ? Math.min(1, item.revealMs / 700) : 1;
      if (waitingForSequence) {
        ctx.save();
        ctx.globalAlpha = 0.72;
        ctx.strokeStyle = '#fff4a8';
        ctx.lineWidth = 3;
        ctx.beginPath(); ctx.arc(0, 0, 29 + Math.sin(this.elapsedMs / 180) * 3, 0, Math.PI * 2); ctx.stroke();
        ctx.restore();
      }
      if (this.iceFloeById.has(item.id)) {
        ctx.save();
        const motion = this.iceFloeMotion.get(item.id);
        ctx.rotate(motion?.angle ?? 0);
        const halfW = (item.w ?? 58) / 2, halfH = (item.h ?? 48) / 2;
        ctx.shadowColor = '#a8edff'; ctx.shadowBlur = active ? 16 : 9;
        ctx.fillStyle = '#9eddf0'; ctx.strokeStyle = '#e5fbff'; ctx.lineWidth = 3;
        ctx.beginPath();
        ctx.moveTo(-halfW * 0.78, -halfH); ctx.lineTo(halfW * 0.55, -halfH);
        ctx.lineTo(halfW, -halfH * 0.18); ctx.lineTo(halfW * 0.72, halfH);
        ctx.lineTo(-halfW * 0.72, halfH); ctx.lineTo(-halfW, halfH * 0.12);
        ctx.closePath(); ctx.fill(); ctx.stroke();
        ctx.shadowBlur = 0; ctx.strokeStyle = 'rgba(255,255,255,.72)'; ctx.lineWidth = 2;
        ctx.beginPath(); ctx.moveTo(-halfW * 0.52, -halfH * 0.45); ctx.lineTo(halfW * 0.36, halfH * 0.42); ctx.stroke();
        ctx.restore();
      } else if (item.type === 'polarity') {
        drawMagneticCoil(ctx, state, this.elapsedMs);
      } else if (item.magnetic && item.type === 'move') {
        drawMagneticRelic(ctx, active, this.elapsedMs);
      } else if (item.resonant) {
        drawResonantCrystal(ctx, active, this.elapsedMs, item.listensTo?.includes('whistle') === true);
      } else if (livingReef && item.id === 'bubble-vent') {
        drawBubbleGeyser(ctx, active, this.elapsedMs);
      } else if (livingReef) {
        drawCoralBloom(ctx, item, active, this.elapsedMs);
      } else if (this.config.id === 'anemone-gardens' && item.id === 'garden-shell-weight') {
        drawPearlShell(ctx, active, this.elapsedMs);
      } else if (this.config.id === 'anemone-gardens' && item.id === 'shell-plate') {
        drawPressureCradle(ctx, active);
      } else if (this.config.id === 'anemone-gardens' && item.id === 'garden-lantern') {
        drawGardenLantern(ctx, active, this.elapsedMs);
      } else if (this.config.id === 'anemone-gardens') {
        drawAnemone(ctx, item, active, this.elapsedMs);
      } else if (this.config.id === 'heart-of-the-reef') {
        drawReefHeart(ctx, item, active, this.elapsedMs);
      } else if (['forgotten-entrance', 'colossus-sanctuary'].includes(this.config.id) && item.type === 'rotate') {
        drawTempleMirror(ctx, state, active, this.elapsedMs);
      } else if (['forgotten-entrance', 'colossus-sanctuary'].includes(this.config.id) && item.type === 'receiver') {
        drawRuinPrism(ctx, active, this.elapsedMs);
      } else if (this.config.id === 'flooded-archives' && item.type === 'toggle') {
        drawSluiceGate(ctx, active, this.elapsedMs);
      } else if (this.config.id === 'flooded-archives' && (item.type === 'move' || item.type === 'plate')) {
        if (item.type === 'move') drawStoneWeight(ctx, active);
        else drawPressureCradle(ctx, active);
      } else if (this.config.id === 'colossus-sanctuary' && item.type === 'toggle') {
        drawPressureValve(ctx, active, this.elapsedMs);
      } else if (this.config.id === 'colossus-sanctuary' && (item.type === 'move' || item.type === 'plate')) {
        if (item.type === 'move') drawStoneWeight(ctx, active);
        else drawPressureCradle(ctx, active);
      } else {
        ctx.shadowColor = color; ctx.shadowBlur = active ? 16 : 7;
        ctx.fillStyle = active ? 'rgba(75,220,165,.28)' : 'rgba(245,200,121,.2)';
        ctx.strokeStyle = color; ctx.lineWidth = 3; ctx.beginPath();
        if (item.type === 'rotate') ctx.rect(-17, -17, 34, 34);
        else if (item.type === 'move') ctx.rect(-19, -13, 38, 26);
        else if (item.type === 'plate') ctx.rect(-(item.w ?? 84) / 2, -(item.h ?? 28) / 2, item.w ?? 84, item.h ?? 28);
        else ctx.arc(0, 0, 19, 0, Math.PI * 2);
        ctx.fill(); ctx.stroke();
      }
      if (pulse > 0) {
        ctx.save();
        ctx.globalAlpha = pulse * 0.9;
        ctx.strokeStyle = livingReef ? '#e5fff4' : color;
        ctx.lineWidth = 4;
        ctx.shadowColor = livingReef ? '#a4ffdf' : color;
        ctx.shadowBlur = 18;
        ctx.beginPath(); ctx.arc(0, 0, 23 + (1 - pulse) * 54, 0, Math.PI * 2); ctx.stroke();
        ctx.restore();
      }
      ctx.shadowBlur = 0;
      ctx.fillStyle = color; ctx.font = 'bold 12px system-ui, sans-serif'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      const occupancy = this.plateOccupancy.get(item.id);
      const glyph = item.type === 'plate' && occupancy ? `${Math.min(occupancy.count, 9)}/${occupancy.required}` :
        sequenceIndex >= 0 ? (active ? '✓' : String(sequenceIndex + 1)) :
        item.type === 'polarity' ? (state === 1 ? '+' : state === 2 ? '−' : '○') :
        item.type === 'rotate' || item.type === 'move' ? String(state + 1) : active ? '✓' : '○';
      if (!livingReef && this.config.id !== 'heart-of-the-reef') ctx.fillText(glyph, 0, 1);
      ctx.fillStyle = '#f2fbff'; ctx.font = '11px system-ui, sans-serif';
      const hasCustomIcon = ['living-reef', 'anemone-gardens', 'heart-of-the-reef'].includes(this.config.id);
      ctx.fillText(item.label, 0, hasCustomIcon ? -48 : -31);
      ctx.restore();
    }
    for (const wave of this.acousticMemoryWaves) {
      const progress = 1 - wave.remainingMs / 1250;
      const radius = 18 + progress * Math.max(180, wave.range);
      ctx.save();
      ctx.globalAlpha = Math.max(0, 1 - progress);
      ctx.strokeStyle = wave.playerIndex === 1 ? '#ffd59b' : '#9df5ee';
      ctx.lineWidth = 3;
      ctx.setLineDash(wave.playerIndex === 1 ? [5, 5] : []);
      ctx.beginPath(); ctx.arc(wave.x, wave.y, radius, 0, Math.PI * 2); ctx.stroke();
      ctx.beginPath(); ctx.arc(wave.x, wave.y, radius * 0.72, 0, Math.PI * 2); ctx.stroke();
      ctx.restore();
    }
    for (const trace of this.echoTraces) {
      const alpha = Math.min(1, trace.remainingMs / 700) * (trace.intensity ?? 1);
      const color = trace.signature === 'ring' ? '#c7a9ff' :
        trace.signature === 'damped' || trace.signature === 'muffled' ? '#91a2b1' :
        trace.signature === 'faceted' ? '#ffe4a8' :
        trace.signature === 'relay' ? '#8df4d5' : '#a9efff';
      ctx.save();
      ctx.globalAlpha = alpha;
      ctx.strokeStyle = color;
      ctx.fillStyle = color;
      ctx.lineWidth = trace.memoryReplay ? 3 : trace.signature === 'relay' ? 4 : trace.signature === 'faceted' ? 3 : 2;
      ctx.setLineDash(
        trace.memoryReplay ? [9, 4, 2, 4] :
        trace.signature === 'ring' ? [4, 6] :
        trace.signature === 'damped' || trace.signature === 'muffled' ? [2, 7] :
        trace.signature === 'faceted' ? [7, 3, 1, 3] : []
      );
      ctx.beginPath();
      ctx.moveTo(trace.x1, trace.y1);
      ctx.lineTo(trace.x2, trace.y2);
      ctx.stroke();
      ctx.setLineDash([]);
      if (trace.signature === 'faceted') {
        ctx.beginPath();
        ctx.moveTo(trace.x2, trace.y2 - 9); ctx.lineTo(trace.x2 + 8, trace.y2);
        ctx.lineTo(trace.x2, trace.y2 + 9); ctx.lineTo(trace.x2 - 8, trace.y2);
        ctx.closePath(); ctx.stroke();
        ctx.beginPath(); ctx.moveTo(trace.x2 - 4, trace.y2); ctx.lineTo(trace.x2 + 4, trace.y2); ctx.stroke();
      } else if (trace.signature === 'muffled') {
        ctx.beginPath(); ctx.arc(trace.x2, trace.y2, 7, -Math.PI * 0.7, Math.PI * 0.7); ctx.stroke();
        ctx.beginPath(); ctx.arc(trace.x2, trace.y2, 12, -Math.PI * 0.55, Math.PI * 0.55); ctx.stroke();
      } else {
        ctx.beginPath();
        ctx.arc(trace.x2, trace.y2, trace.signature === 'ring' ? 13 : trace.signature === 'relay' ? 8 : 5, 0, Math.PI * 2);
        ctx.stroke();
      }
      ctx.restore();
    }
    if (this.acousticMemoryConfig) {
      const memory = this.acousticMemoryConfig;
      const console = memory.console;
      ctx.save();
      ctx.globalAlpha = 0.2;
      ctx.strokeStyle = '#8edfe8'; ctx.lineWidth = 2; ctx.setLineDash([10, 10]);
      ctx.strokeRect(memory.bounds.x, memory.bounds.y, memory.bounds.w, memory.bounds.h);
      ctx.setLineDash([]);
      ctx.globalAlpha = 0.84;
      ctx.strokeStyle = '#9df5ee'; ctx.fillStyle = 'rgba(11, 48, 65, .8)';
      ctx.shadowColor = '#7ce4ea'; ctx.shadowBlur = 12;
      ctx.lineWidth = 3;
      ctx.beginPath(); ctx.arc(console.x, console.y, 22, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
      ctx.beginPath(); ctx.arc(console.x, console.y, 13 + Math.sin(this.elapsedMs / 240) * 2, 0, Math.PI * 2); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(console.x - 7, console.y); ctx.lineTo(console.x + 7, console.y);
      ctx.moveTo(console.x, console.y - 7); ctx.lineTo(console.x, console.y + 7); ctx.stroke();
      ctx.shadowBlur = 0; ctx.fillStyle = '#dcfcff'; ctx.font = 'bold 10px system-ui, sans-serif';
      ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      ctx.fillText('ECHO MEMORY', console.x, console.y - 38);
      ctx.fillText(`${this.acousticMemoryRecords.length}/${memory.maxPulses ?? 4} RECORDED`, console.x, console.y + 39);
      ctx.restore();
    }
    if (this.nearbyCompanion) {
      const labels = { follow: 'WAIT', wait: 'ASSIST', assist: 'FOLLOW' };
      ctx.save(); ctx.fillStyle = '#e8fff3'; ctx.font = 'bold 12px system-ui, sans-serif'; ctx.textAlign = 'center';
      ctx.fillText(`E  COMMAND: ${labels[this.nearbyCompanion.mode] ?? 'FOLLOW'}`, this.nearbyCompanion.x, this.nearbyCompanion.y - 34); ctx.restore();
    }
    if ((!this.completed || this.nearby?.acousticMemoryConsole) && this.nearby && this.#visible(this.nearby)) {
      const position = this.#position(this.nearby);
      ctx.save(); ctx.fillStyle = '#f5fbff'; ctx.font = 'bold 13px system-ui, sans-serif'; ctx.textAlign = 'center';
      const prompt = this.nearby.acousticMemoryConsole
        ? (this.acousticMemoryPlayback
          ? 'E  STOP MEMORY PLAYBACK'
          : this.acousticMemoryRecords.length >= (this.acousticMemoryConfig.solution.minPulses ?? 2)
            ? `E  REPLAY ECHO MEMORY · ${this.acousticMemoryRecords.length}/${this.acousticMemoryConfig.maxPulses ?? 4}`
            : `Q  RECORD SONAR · ${this.acousticMemoryRecords.length}/${this.acousticMemoryConfig.maxPulses ?? 4}`)
        : this.nearby.pushable ? 'SWIM TO PUSH'
          : this.nearby.type === 'polarity' ? 'E  CHANGE POLARITY' : 'E  INTERACT';
      ctx.fillText(prompt, position.x, position.y - 52); ctx.restore();
    }
  }
}

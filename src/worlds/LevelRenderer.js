import { GAME_CONFIG } from '../game-config.js';

/**
 * Return an edge-clamped screen position and heading for a world-space sonar target.
 * Targets already inside the safe viewport return null.
 */
export function getSonarEdgeIndicator(target, cameraX, cameraY, width, height, margin = 34) {
  const x = target.x - cameraX, y = target.y - cameraY;
  if (x >= margin && x <= width - margin && y >= margin && y <= height - margin) return null;
  const dx = x - width / 2, dy = y - height / 2;
  if (Math.abs(dx) < 0.001 && Math.abs(dy) < 0.001) return null;
  const scaleX = Math.abs(dx) < 0.001 ? Infinity : (width / 2 - margin) / Math.abs(dx);
  const scaleY = Math.abs(dy) < 0.001 ? Infinity : (height / 2 - margin) / Math.abs(dy);
  const scale = Math.min(scaleX, scaleY);
  return {
    x: width / 2 + dx * scale,
    y: height / 2 + dy * scale,
    angle: Math.atan2(dy, dx),
    distance: Math.hypot(dx, dy)
  };
}

function drawSonarEdgeIndicators(world, ctx) {
  if (world.state?.settings?.soundRadarEnabled === false) return;
  const width = GAME_CONFIG.canvas.width, height = GAME_CONFIG.canvas.height;
  const targets = (world.puzzles?.devices ?? [])
    .filter(device => device.hidden && device.revealMs > 0)
    .map(device => ({
      device,
      distance: Math.hypot(device.x - world.player.x, device.y - world.player.y)
    }))
    .sort((a, b) => a.distance - b.distance)
    .slice(0, 6);
  for (const { device } of targets) {
    const marker = getSonarEdgeIndicator(device, world.cameraX, world.cameraY, width, height);
    if (!marker) continue;
    const screenX = Math.max(34, Math.min(width - 34, marker.x));
    const screenY = Math.max(34, Math.min(height - 34, marker.y));
    ctx.save();
    ctx.translate(screenX, screenY);
    ctx.rotate(marker.angle + Math.PI / 2);
    ctx.fillStyle = 'rgba(3,24,42,.92)';
    ctx.strokeStyle = '#e8fbff';
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.arc(0, 0, 15, 0, Math.PI * 2);
    ctx.fill();
    ctx.stroke();
    ctx.fillStyle = '#fff';
    ctx.beginPath();
    ctx.moveTo(0, -11);
    ctx.lineTo(-7, 7);
    ctx.lineTo(0, 3);
    ctx.lineTo(7, 7);
    ctx.closePath();
    ctx.fill();
    ctx.restore();
    ctx.save();
    ctx.font = 'bold 9px system-ui, sans-serif';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'top';
    ctx.fillStyle = 'rgba(3,24,42,.9)';
    ctx.fillRect(screenX - 20, screenY + 18, 40, 13);
    ctx.fillStyle = '#fff';
    ctx.fillText('ECHO', screenX, screenY + 20);
    ctx.restore();
  }
}


function drawNornsShade(ctx, actor, ownerIndex = 0) {
  if (!actor) return;
  const width = actor.width ?? 48, height = actor.height ?? 36;
  ctx.save();
  ctx.translate(actor.x + width / 2, actor.y + height / 2);
  ctx.globalAlpha = 0.62;
  ctx.shadowColor = ownerIndex === 0 ? '#9ceeff' : '#d8b8ff';
  ctx.shadowBlur = 18;
  ctx.fillStyle = ownerIndex === 0 ? '#72dff4' : '#c6a5ff';
  ctx.strokeStyle = '#e8fbff';
  ctx.lineWidth = 1.8;
  ctx.beginPath();
  ctx.ellipse(0, 0, width * 0.48, height * 0.31, 0, 0, Math.PI * 2);
  ctx.fill();
  ctx.stroke();
  ctx.beginPath();
  ctx.moveTo(-width * 0.4, 0);
  ctx.lineTo(-width * 0.62, -height * 0.2);
  ctx.lineTo(-width * 0.57, 0);
  ctx.lineTo(-width * 0.62, height * 0.2);
  ctx.closePath();
  ctx.fill();
  ctx.beginPath();
  ctx.moveTo(-width * 0.08, -height * 0.2);
  ctx.lineTo(width * 0.05, -height * 0.55);
  ctx.lineTo(width * 0.2, -height * 0.18);
  ctx.closePath();
  ctx.fill();
  ctx.fillStyle = '#f4fdff';
  ctx.beginPath();
  ctx.ellipse(width * 0.22, -height * 0.04, width * 0.13, height * 0.1, -0.2, 0, Math.PI * 2);
  ctx.fill();
  ctx.fillStyle = '#163c55';
  ctx.beginPath();
  ctx.arc(width * 0.25, -height * 0.05, 1.8, 0, Math.PI * 2);
  ctx.fill();
  ctx.shadowBlur = 0;
  ctx.globalAlpha = 0.9;
  ctx.fillStyle = '#f2fcff';
  ctx.font = 'bold 8px system-ui, sans-serif';
  ctx.textAlign = 'center';
  ctx.fillText('SHADE', 0, height * 0.72);
  ctx.restore();
}

function drawBreathingHoles(ctx, zone) {
  if (!zone) return;
  for (const hole of zone.holes) {
    const cx = hole.x + hole.w / 2;
    ctx.save();
    ctx.shadowColor = '#a8f3ff';
    ctx.shadowBlur = 18;
    ctx.fillStyle = 'rgba(125,224,255,.12)';
    ctx.fillRect(cx - 16, hole.y + hole.h - 4, 32, 235);
    ctx.shadowBlur = 0;
    ctx.strokeStyle = '#d8fbff';
    ctx.lineWidth = 4;
    ctx.beginPath();
    ctx.ellipse(cx, hole.y + 8, hole.w * .43, 15, 0, 0, Math.PI * 2);
    ctx.stroke();
    ctx.strokeStyle = 'rgba(161,238,255,.85)';
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.ellipse(cx, hole.y + 8, hole.w * .34, 9, 0, 0, Math.PI * 2);
    ctx.stroke();
    for (let bubble = 0; bubble < 4; bubble += 1) {
      const bx = cx + Math.sin(bubble * 1.7) * 13;
      const by = hole.y + 38 + bubble * 42;
      ctx.beginPath();
      ctx.arc(bx, by, 3 + bubble % 2, 0, Math.PI * 2);
      ctx.stroke();
    }
    ctx.fillStyle = '#effcff';
    ctx.font = 'bold 10px system-ui, sans-serif';
    ctx.textAlign = 'center';
    ctx.fillText('AIR', cx, hole.y - 12);
    ctx.restore();
  }
}

function drawPressureDomes(world, ctx, zone) {
  if (!zone || !world.pressureDepth?.enabled) return;
  const powered = new Map(world.pressureDepth.getPoweredDomes(dome =>
    !dome.when || world.puzzles?.states?.get(dome.when.deviceId) === dome.when.value
  ).map(dome => [dome.id, dome.powered]));
  for (const dome of zone.domes) {
    const active = powered.get(dome.id) === true;
    const cx = dome.x + dome.w / 2;
    const cy = dome.y + dome.h;
    ctx.save();
    ctx.shadowColor = active ? '#69f5e1' : '#f08c83';
    ctx.shadowBlur = active ? 24 : 8;
    ctx.fillStyle = active ? 'rgba(77,222,210,.13)' : 'rgba(170,105,113,.08)';
    ctx.strokeStyle = active ? 'rgba(155,255,239,.92)' : 'rgba(255,174,166,.62)';
    ctx.lineWidth = 3;
    ctx.beginPath();
    ctx.moveTo(dome.x + 5, cy);
    ctx.lineTo(dome.x + 5, dome.y + 44);
    ctx.quadraticCurveTo(cx, dome.y - 28, dome.x + dome.w - 5, dome.y + 44);
    ctx.lineTo(dome.x + dome.w - 5, cy);
    ctx.stroke();
    ctx.beginPath();
    ctx.ellipse(cx, cy - 3, dome.w * .48, 12, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.stroke();
    ctx.shadowBlur = 0;
    ctx.fillStyle = active ? '#d9fff8' : '#ffd8d2';
    ctx.font = 'bold 11px system-ui, sans-serif';
    ctx.textAlign = 'center';
    ctx.fillText(active ? 'PRESSURE DOME' : 'DOME OFFLINE', cx, dome.y + 30);
    ctx.strokeStyle = active ? 'rgba(140,255,239,.65)' : 'rgba(255,180,170,.45)';
    ctx.lineWidth = 1.5;
    for (let bubble = 0; bubble < 3; bubble += 1) {
      ctx.beginPath();
      ctx.arc(cx + (bubble - 1) * 34, dome.y + 58 + bubble * 18, 3 + bubble, 0, Math.PI * 2);
      ctx.stroke();
    }
    ctx.restore();
  }
}

function drawPressureHud(world, ctx) {
  const system = world.pressureDepth;
  if (!system?.enabled) return;
  const players = world.players ?? [world.player];
  const width = 190, height = 13;
  players.forEach((player, index) => {
    const state = system.getPlayerState(index);
    const exposure = state?.exposure ?? 0;
    const ratio = Math.max(0, Math.min(1, exposure / system.config.settings.maxExposure));
    const x = GAME_CONFIG.canvas.width - width - 22;
    const y = GAME_CONFIG.canvas.height - 32 - index * 30;
    ctx.save();
    ctx.fillStyle = 'rgba(3,18,34,.84)';
    ctx.fillRect(x - 9, y - 16, width + 18, 27);
    ctx.fillStyle = '#eafaff';
    ctx.font = 'bold 10px system-ui, sans-serif';
    ctx.textAlign = 'left';
    ctx.fillText(`DEPTH P${index + 1}`, x, y - 5);
    ctx.fillStyle = 'rgba(255,255,255,.2)';
    ctx.fillRect(x, y, width, height);
    ctx.fillStyle = state?.warning ? '#ff8b79' : '#68d9d0';
    ctx.fillRect(x, y, width * ratio, height);
    ctx.strokeStyle = '#eafaff';
    ctx.lineWidth = 1;
    ctx.strokeRect(x, y, width, height);
    if (state?.critical) {
      ctx.fillStyle = '#ffe0d7';
      ctx.font = 'bold 9px system-ui, sans-serif';
      ctx.fillText(state.graceRemainingMs > 0 ? `FIND DOME — ${Math.ceil(state.graceRemainingMs / 1000)}s GRACE` : 'CRUSH DEPTH', x, y - 5);
    } else if (state?.warning) {
      ctx.fillStyle = '#ffe0d7';
      ctx.font = 'bold 9px system-ui, sans-serif';
      ctx.fillText('HIGH PRESSURE — FIND DOME', x, y - 5);
    } else if (state?.domeId) {
      ctx.fillStyle = '#c9fff3';
      ctx.font = 'bold 9px system-ui, sans-serif';
      ctx.fillText('PRESSURE STABLE', x, y - 5);
    }
    ctx.restore();
  });
}

function drawShadeHud(world, ctx) {
  if (!world.shadesEnabled) return;
  const activeSlots = world.players ?? [world.player];
  const width = 154, rowHeight = 14, x = GAME_CONFIG.canvas.width - width - 16, y = 42;
  ctx.save();
  ctx.fillStyle = 'rgba(3,18,34,.84)';
  ctx.fillRect(x - 7, y - 13, width + 14, 17 + activeSlots.length * rowHeight);
  ctx.font = 'bold 9px system-ui, sans-serif';
  ctx.textAlign = 'left';
  activeSlots.forEach((player, index) => {
    const shade = world.shades[index];
    const status = shade?.isRecording ? 'RECORDING' : shade?.isPlaying ? 'PLAYING'
      : shade?.actor ? 'RESTING' : shade?.hasTrace ? 'READY' : 'EMPTY';
    ctx.fillStyle = shade?.isRecording ? '#ffca87' : shade?.isPlaying ? '#9ceeff'
      : shade?.actor ? '#c8b3ff' : '#c1d5e0';
    ctx.fillText(`SHADE P${index + 1}  ·  ${status}`, x, y + index * rowHeight);
  });
  ctx.restore();
}

function drawBreathHud(world, ctx) {
  const breath = world.breath;
  if (!breath?.enabled) return;
  const players = world.players ?? [world.player];
  const width = 190, height = 13;
  players.forEach((player, index) => {
    const state = breath.getPlayerState(index);
    const air = state?.air ?? breath.config.settings.maxAir;
    const ratio = Math.max(0, Math.min(1, air / breath.config.settings.maxAir));
    const x = GAME_CONFIG.canvas.width - width - 22;
    const y = GAME_CONFIG.canvas.height - 32 - index * 30;
    ctx.save();
    ctx.fillStyle = 'rgba(3,18,34,.82)';
    ctx.fillRect(x - 9, y - 16, width + 18, 27);
    ctx.fillStyle = '#eafaff';
    ctx.font = 'bold 10px system-ui, sans-serif';
    ctx.textAlign = 'left';
    ctx.fillText(`AIR P${index + 1}`, x, y - 5);
    ctx.fillStyle = 'rgba(255,255,255,.2)';
    ctx.fillRect(x, y, width, height);
    ctx.fillStyle = state?.warning || air <= 0 ? '#ff8b79' : '#74d9f3';
    ctx.fillRect(x, y, width * ratio, height);
    ctx.strokeStyle = '#eafaff';
    ctx.lineWidth = 1;
    ctx.strokeRect(x, y, width, height);
    if (state?.depleted) {
      ctx.fillStyle = '#ffe0d7';
      ctx.font = 'bold 9px system-ui, sans-serif';
      ctx.fillText(state.graceRemainingMs > 0 ? `FIND AIR — ${Math.ceil(state.graceRemainingMs / 1000)}s GRACE` : 'NO AIR', x, y - 5);
    } else if (state?.warning) {
      ctx.fillStyle = '#ffe0d7';
      ctx.font = 'bold 9px system-ui, sans-serif';
      ctx.fillText('LOW AIR — FIND A SHAFT', x, y - 5);
    }
    ctx.restore();
  });
}

/** Canvas y where the puzzle panel starts, just under the DOM HUD. */
const PUZZLE_PANEL_TOP = 42;

function drawBonusBackdrop(ctx,backdrop,cameraX){
  if(!backdrop)return;
  const width=GAME_CONFIG.canvas.width;
  const xAt=(x,factor=.12)=>((x-cameraX*factor)%(width+240)+(width+240))%(width+240)-120;
  ctx.save();ctx.globalAlpha=.42;ctx.lineWidth=5;ctx.strokeStyle=backdrop.glow;ctx.fillStyle=backdrop.glow;
  const xs=[80,360,660,930];
  if(backdrop.style==='coral-reef'){
    xs.forEach((v,i)=>{const x=xAt(v);ctx.beginPath();ctx.moveTo(x,540);ctx.bezierCurveTo(x-25,440,x+20,390,x,315-i%2*35);ctx.moveTo(x,445);ctx.quadraticCurveTo(x-70,390,x-82,350);ctx.moveTo(x+2,420);ctx.quadraticCurveTo(x+72,370,x+82,325);ctx.stroke();ctx.beginPath();ctx.arc(x,315-i%2*35,12,0,Math.PI*2);ctx.fill();});
  }else if(backdrop.style==='sunken-ruins'){
    xs.forEach(v=>{const x=xAt(v);ctx.fillRect(x-24,300,48,240);ctx.fillRect(x-38,292,76,15);ctx.fillRect(x-32,370,64,8);ctx.beginPath();ctx.moveTo(x-52,300);ctx.lineTo(x,245);ctx.lineTo(x+52,300);ctx.stroke();});
  }else if(backdrop.style==='deep-trench'){
    xs.forEach((v,i)=>{const x=xAt(v);ctx.beginPath();ctx.moveTo(x-42,540);ctx.lineTo(x-8,260+i%2*45);ctx.lineTo(x+18,540);ctx.closePath();ctx.fill();ctx.beginPath();ctx.ellipse(x,365+i%2*35,54,18,0,0,Math.PI*2);ctx.stroke();});
  }else if(backdrop.style==='kelp-cathedral'){
    xs.forEach(v=>{const x=xAt(v);ctx.beginPath();ctx.moveTo(x,540);ctx.bezierCurveTo(x-65,430,x+65,370,x+5,245);ctx.bezierCurveTo(x+65,360,x-35,430,x+10,540);ctx.stroke();ctx.beginPath();ctx.moveTo(x,420);ctx.quadraticCurveTo(x-58,385,x-72,335);ctx.moveTo(x+4,380);ctx.quadraticCurveTo(x+60,350,x+78,295);ctx.stroke();});
  }else if(backdrop.style==='whiteout-glacier'){
    xs.forEach((v,i)=>{const x=xAt(v);ctx.beginPath();ctx.moveTo(x-95,540);ctx.lineTo(x-42,370);ctx.lineTo(x-12,415);ctx.lineTo(x+28,285+i%2*35);ctx.lineTo(x+105,540);ctx.closePath();ctx.fill();ctx.beginPath();ctx.moveTo(x-110,245+i%2*24);ctx.quadraticCurveTo(x,180-i%2*15,x+110,230);ctx.stroke();});
  }else if(backdrop.style==='hadal-vent-cathedral'){
    xs.forEach((v,i)=>{const x=xAt(v);ctx.fillRect(x-25,410,50,130);ctx.beginPath();ctx.moveTo(x-35,415);ctx.lineTo(x-20,330);ctx.lineTo(x+15,330);ctx.lineTo(x+35,415);ctx.closePath();ctx.fill();ctx.beginPath();ctx.arc(x,300,24+i%2*10,Math.PI,Math.PI*2);ctx.stroke();ctx.beginPath();ctx.arc(x-20,270,4,0,Math.PI*2);ctx.arc(x+18,250,6,0,Math.PI*2);ctx.fill();});
  }else if(backdrop.style==='ragnarok-fjord'){
    xs.forEach(v=>{const x=xAt(v);ctx.fillRect(x-18,340,36,200);ctx.beginPath();ctx.moveTo(x-32,340);ctx.lineTo(x,285);ctx.lineTo(x+32,340);ctx.stroke();ctx.beginPath();ctx.moveTo(x,540);ctx.bezierCurveTo(x-80,455,x-55,390,x-110,330);ctx.moveTo(x,465);ctx.bezierCurveTo(x+72,400,x+50,345,x+115,285);ctx.stroke();ctx.beginPath();ctx.moveTo(x-7,385);ctx.lineTo(x+7,385);ctx.moveTo(x,374);ctx.lineTo(x,396);ctx.stroke();});
  }
  ctx.restore();
}


function getBonusObjectiveHint(puzzles) {
  const state = puzzles.states;
  const has = id => state.get(id) === true;
  const is = (id, value) => state.get(id) === value;

  if (puzzles.config.id === 'final-convergence-heart') {
    if (!has('convergence-shard-a')) return 'AWAKEN THE FIRST REALM FRAGMENT';
    if (!has('convergence-shard-b')) return 'FOLLOW THE FRAGMENT SEQUENCE  ·  AWAKEN THE SECOND';
    if (!has('convergence-shard-c')) return 'AWAKEN THE THIRD REALM FRAGMENT';
    if (!has('convergence-shard-d')) return 'AWAKEN THE FINAL REALM FRAGMENT';
    if (!has('convergence-west-prism')) return 'FOCUS THE WESTERN MIRROR TO LIGHT ITS PRISM';
    if (!has('convergence-east-prism')) return 'FOCUS THE EASTERN MIRROR TO LIGHT ITS PRISM';
    return 'BOTH REALM PRISMS ARE LIT  ·  AWAKEN THE CONVERGENCE HEART';
  }

  switch (puzzles.config.bonusIndex) {
    case 1:
      if (!has('echo-pearl-a')) return 'FOLLOW THE GLOWFISH  ·  AWAKEN CHORUS PEARL 1';
      if (!has('echo-pearl-b')) return 'AWAKEN CHORUS PEARL 2';
      if (!has('echo-pearl-c')) return 'AWAKEN CHORUS PEARL 3';
      if (!is('tidal-vane', 1)) return 'TURN THE TIDAL VANE TO OPEN THE CROWN CURRENT';
      if (!is('coral-crown-mirror', 2)) return 'ALIGN THE CORAL CROWN MIRROR';
      return 'THE CORAL ECHO PRISM IS LIT';
    case 2:
      if (!is('foundry-west-weight', 1)) return 'PUSH THE WESTERN WEIGHT INTO ITS CRADLE';
      if (!has('resonance-switch')) return 'OPEN THE RESONANCE BRIDGE';
      if (!is('foundry-east-weight', 1)) return 'PUSH THE EASTERN WEIGHT INTO ITS CRADLE';
      if (!has('colossus-drum')) return 'STRIKE THE COLOSSUS DRUM';
      if (!is('foundry-seal-mirror', 2)) return 'ALIGN THE FOUNDRY SEAL MIRROR';
      return 'THE FOUNDRY SEAL PRISM IS LIT';
    case 3:
      if (!has('void-signature-a')) return 'Q: SONAR TO TRACK THE FIRST VOID SIGNATURE';
      if (!has('void-signature-b')) return 'FOLLOW THE VOID TIDE  ·  Q: FIND THE SECOND SIGNATURE';
      if (!has('void-signature-c')) return 'Q: SONAR NEAR THE FAR RIFT TO FIND THE FINAL SIGNATURE';
      return 'BIND THE VOID HEART ANCHOR';
    case 4:
      if (!has('thorn-bloom-a')) return 'FOLLOW THE GLOWFISH  ·  AWAKEN THORN BLOOM 1';
      if (!has('thorn-bloom-b')) return 'AWAKEN THORN BLOOM 2';
      if (!has('thorn-bloom-c')) return 'AWAKEN THORN BLOOM 3';
      if (!is('thornheart-fan', 2)) return 'AIM THE THORNHEART FAN TO RELEASE THE SEED CURRENT';
      if (!is('thornheart-seed', 1)) return 'LET THE CURRENT CARRY THE THORNHEART SEED';
      if (!has('thornheart-seal')) return 'WAKE THE THORNHEART SEAL';
      return 'THE THORNHEART CIRCUIT IS RESTORED';
    case 5:
      if (!has('whiteout-prism-a')) return 'ALIGN THE SHORELINE MIRROR TO LIGHT PRISM 1';
      if (!has('whiteout-prism-b')) return 'ALIGN THE GLACIER MIRROR TO LIGHT PRISM 2';
      if (!has('hidden-whiteout-shard')) return 'Q: SONAR TO FIND THE SHARD BEHIND THE WHITEOUT';
      if (!has('whiteout-prism-c')) return 'ALIGN THE AURORA CROWN MIRROR TO LIGHT PRISM 3';
      return 'ALL THREE WHITEOUT PRISMS ARE LIT';
    case 6:
      if (!has('deep-pressure-valve-a')) return 'OPEN THE WESTERN PRESSURE VALVE';
      if (!has('deep-pressure-valve-b')) return 'OPEN THE EASTERN PRESSURE VALVE';
      if (!is('deep-pressure-core', 1)) return 'TIME THE PRESSURE SURGE TO CARRY THE CORE INTO ITS CRADLE';
      if (!is('pressure-relief-wheel', 1)) return 'SET THE PRESSURE RELIEF WHEEL';
      return 'RELEASE THE SOVEREIGN SEAL';
    case 7:
      if (!has('echo-rune-a')) return 'RESTORE THE FIRST ECHO RUNE';
      if (!has('echo-rune-b')) return 'RESTORE THE SECOND ECHO RUNE';
      if (!has('echo-rune-c')) return 'Q: SONAR TO REVEAL THE LAST ECHO RUNE';
      if (!has('echo-root-valve')) return 'OPEN THE LAST WORLD-ROOT CURRENT';
      if (!is('echo-root-anchor', 1)) return 'LET THE ROOT CURRENT GUIDE THE ANCHOR INTO ITS CRADLE';
      if (!is('ragnarok-echo-prism', true)) return 'ALIGN THE RAGNAROK MIRROR TO LIGHT THE ECHO PRISM';
      if (!has('hidden-aurora-seal')) return 'Q: SONAR NEAR THE ROOT CRADLE  ·  E: WAKE THE AURORA SEAL';
      return 'THE LAST WORLD ROOT IS SEALED';
    default:
      return null;
  }
}

function getCurrentSurfHint(players) {
  const inFlow = players.filter(player =>
    Math.hypot(player.currentFlowX ?? 0, player.currentFlowY ?? 0) > 0
  );
  if (!inFlow.length) return null;
  return inFlow.some(player => player.isSurfingCurrent)
    ? 'SURFING CURRENT · STEER AGAINST FLOW TO TURN'
    : 'CURRENT ACTIVE · SWIM WITH THE FLOW TO GAIN SPEED';
}

/** Draws the active level and its world-space entities. */

export class LevelRenderer {
  render(world, ctx) {
    if (!world.level) {
      ctx.fillStyle = '#063b58';
      ctx.fillRect(0, 0, GAME_CONFIG.canvas.width, GAME_CONFIG.canvas.height);
      world.player.render(ctx, 0);
      return;
    }
    const level = world.level;
    const [top, bottom] = level.background;
    const theme = level.theme ?? { terrain: '#143d48', trim: '#4eb7a1', accent: '#70d8c2', detail: '#d8f2e8' };
    const gradient = ctx.createLinearGradient(0, 0, 0, GAME_CONFIG.canvas.height);
    gradient.addColorStop(0, top);
    gradient.addColorStop(1, bottom);
    ctx.fillStyle = gradient;
    ctx.fillRect(0, 0, GAME_CONFIG.canvas.width, GAME_CONFIG.canvas.height);

    drawBonusBackdrop(ctx,level.bonusBackdrop,world.cameraX);

    for (let i = 0; i < 12; i++) {
      const x = ((i * 173 - world.cameraX * 0.18 - world.cameraY * 0.08) % (GAME_CONFIG.canvas.width + 100) + GAME_CONFIG.canvas.width + 100) % (GAME_CONFIG.canvas.width + 100);
      ctx.fillStyle = 'rgba(210,245,255,0.045)';
      ctx.fillRect(x, 0, 22, GAME_CONFIG.canvas.height);
      ctx.strokeStyle = 'rgba(210,245,255,0.22)';
      ctx.beginPath();
      ctx.arc(x + 38, 75 + (i * 31) % 330, 3 + i % 4, 0, Math.PI * 2);
      ctx.stroke();
    }

    ctx.save();
    ctx.translate(-world.cameraX, -world.cameraY);
    for (const platform of level.platforms) {
      if (platform.id === 'garden-flee-light-baffle') {
        // Match the authored Level 2 flee-light source (3260, 420), radius 440.
        // Project the baffle's far edge to the field boundary to show its occluded pocket.
        const lamp = { x: 3260, y: 420 };
        const radius = 440;
        const farTop = { x: platform.x + platform.w, y: platform.y };
        const farBottom = { x: platform.x + platform.w, y: platform.y + platform.h };
        const projectToRadius = point => {
          const dx = point.x - lamp.x, dy = point.y - lamp.y;
          const distance = Math.hypot(dx, dy) || 1;
          return { x: lamp.x + dx / distance * radius, y: lamp.y + dy / distance * radius };
        };
        const shadowTop = projectToRadius(farTop);
        const shadowBottom = projectToRadius(farBottom);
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
        ctx.shadowColor = '#7ce9f4';
        ctx.shadowBlur = 12;
        ctx.fillStyle = '#184c5b';
        ctx.strokeStyle = '#77dce8';
        ctx.lineWidth = 3;
        ctx.fillRect(platform.x, platform.y, platform.w, platform.h);
        ctx.strokeRect(platform.x, platform.y, platform.w, platform.h);
        ctx.shadowBlur = 0;
        ctx.strokeStyle = '#3f9caf';
        ctx.lineWidth = 2;
        for (let y = platform.y + 10; y < platform.y + platform.h - 4; y += 18) {
          ctx.beginPath();
          ctx.moveTo(platform.x + 3, y);
          ctx.lineTo(platform.x + platform.w - 3, y - 5);
          ctx.stroke();
        }
        ctx.restore();
        continue;
      }
      if (platform.puzzleGrowthId) {
        ctx.save();
        ctx.shadowColor = '#7ce9bd';
        ctx.shadowBlur = 14;
        ctx.fillStyle = '#286f66';
        ctx.strokeStyle = '#baffdf';
        ctx.lineWidth = 2.5;
        ctx.beginPath();
        ctx.moveTo(platform.x, platform.y + platform.h);
        ctx.lineTo(platform.x + 8, platform.y + 5);
        for (let x = platform.x + 8; x < platform.x + platform.w - 8; x += 34) {
          ctx.quadraticCurveTo(x + 13, platform.y - 7, Math.min(platform.x + platform.w - 8, x + 34), platform.y + 5);
        }
        ctx.lineTo(platform.x + platform.w, platform.y + platform.h);
        ctx.closePath();
        ctx.fill();
        ctx.stroke();
        ctx.shadowBlur = 0;
        ctx.strokeStyle = '#8ff1c7';
        ctx.lineWidth = 2;
        for (let x = platform.x + 18; x < platform.x + platform.w - 10; x += 38) {
          ctx.beginPath();
          ctx.moveTo(x, platform.y + 4);
          ctx.quadraticCurveTo(x + 5, platform.y - 5, x + 12, platform.y - 2);
          ctx.stroke();
        }
        ctx.restore();
        continue;
      }
      if (platform.puzzleGateId) {
        ctx.fillStyle = '#263d4c';
        ctx.fillRect(platform.x, platform.y, platform.w, platform.h);
        ctx.strokeStyle = theme.trim;
        ctx.lineWidth = 5;
        for (let y = platform.y + 14; y < platform.y + platform.h - 8; y += 34) {
          ctx.beginPath();
          ctx.moveTo(platform.x + 4, y);
          ctx.bezierCurveTo(platform.x + 18, y - 12, platform.x + 32, y + 12, platform.x + platform.w - 4, y);
          ctx.stroke();
        }
        ctx.strokeStyle = theme.accent;
        ctx.lineWidth = 4;
        for (let x = platform.x + 12; x < platform.x + platform.w; x += 22) {
          ctx.beginPath();
          ctx.moveTo(x, platform.y + 5);
          ctx.lineTo(x + 4, platform.y + platform.h - 5);
          ctx.stroke();
        }
        ctx.fillStyle = theme.detail;
        for (let y = platform.y + 24; y < platform.y + platform.h - 12; y += 68) {
          ctx.beginPath();
          ctx.arc(platform.x + platform.w / 2, y, 3, 0, Math.PI * 2);
          ctx.fill();
        }
        continue;
      }
      ctx.fillStyle = theme.terrain;
      ctx.fillRect(platform.x, platform.y, platform.w, platform.h);
      ctx.fillStyle = theme.trim;
      ctx.fillRect(platform.x, platform.y, platform.w, platform.id.includes('floor') || platform.id.includes('bank') || platform.id.includes('shore') ? 8 : 5);
      if (platform.oneWay) {
        ctx.fillStyle = theme.accent;
        ctx.fillRect(platform.x + 5, platform.y + 6, Math.max(0, platform.w - 10), 3);
      }
    }
    drawBreathingHoles(ctx, level.breathZone);
    drawPressureDomes(world, ctx, level.pressureZone);
    for (const decoration of level.decorations ?? []) this.#drawDecoration(ctx, decoration, theme);
    world.puzzles?.render?.(ctx);
    world.lightBeams?.render?.(ctx);
    for (const hazard of level.hazards ?? []) this.#drawHazard(ctx, hazard, theme);
    const puzzleOpen = world.puzzles?.isComplete?.() ?? true;
    ctx.fillStyle = puzzleOpen ? theme.detail : '#8a5264';
    ctx.fillRect(level.exit.x, level.exit.y, level.exit.w, level.exit.h);
    ctx.fillStyle = puzzleOpen ? '#174f61' : '#382b43';
    ctx.fillRect(level.exit.x + 10, level.exit.y + 10, level.exit.w - 20, level.exit.h - 10);
    if (!puzzleOpen) {
      ctx.fillStyle = '#ffe4a8'; ctx.font = 'bold 10px system-ui, sans-serif';
      ctx.textAlign = 'center'; ctx.fillText('SEALED', level.exit.x + level.exit.w / 2, level.exit.y - 8);
    }
    for (const item of level.collectibles) this.#drawCollectible(ctx, item, world.collectibleState.has(item.id));
    for (const player of world.players ?? [world.player]) player.render(ctx);
    for (let index = 0; index < (world.shades?.length ?? 0); index += 1) {
      if (world.shades[index]?.actor) drawNornsShade(ctx, world.shades[index].actor, index);
    }
    world.encounters.renderEnemies(ctx, { x: world.cameraX, y: world.cameraY });
    ctx.restore();
    world.bioluminescence?.render(ctx, world.cameraX, world.cameraY, level.hazards);
    drawBreathHud(world, ctx);
    drawPressureHud(world, ctx);
    drawShadeHud(world, ctx);
    if (world.puzzles?.config) {
      const progress = world.puzzles.getProgress();
      // The DOM HUD (stats, buttons) covers the top of the canvas, so the puzzle panel sits below it.
      const top = PUZZLE_PANEL_TOP;
      ctx.save();
      const surfHint = getCurrentSurfHint(world.players ?? [world.player]);
      const hasBossHint = world.bossEncounterStarted && world.puzzles.config.bossWeakness;
      const shadeHint = world.shadesEnabled;
      const panelHeight = 58 + (shadeHint ? 18 : 0) + (surfHint ? 18 : 0) + (hasBossHint ? 22 : 0);
      ctx.fillStyle = 'rgba(5,20,38,.68)'; ctx.fillRect(16, top, Math.min(430, GAME_CONFIG.canvas.width - 32), panelHeight);
      ctx.fillStyle = '#f2fbff'; ctx.font = 'bold 13px system-ui, sans-serif'; ctx.textAlign = 'left';
      ctx.fillText(world.puzzles.config.title ?? 'Environmental puzzle', 28, top + 17);
      ctx.fillStyle = '#9cecff'; ctx.font = '11px system-ui, sans-serif';
      ctx.fillText(`MECHANISMS ${progress.solved}/${progress.total}`, 28, top + 33);
      const hasSonar = world.puzzles.devices.some(device => device.hidden) || Boolean(world.puzzles.config.bossWeakness);
      const hasPushable = world.puzzles.devices.some(device => device.pushable);
      ctx.fillStyle = '#d8eaf5'; ctx.font = '10px system-ui, sans-serif';
      const puzzleHint = getBonusObjectiveHint(world.puzzles) ?? (world.puzzles.config.id === 'living-reef'
        ? !world.puzzles.states.get('outer-bud') ? 'E: AWAKEN THE FIRST BLOOM  ·  GLOWFISH WILL JOIN YOU'
          : !world.puzzles.states.get('bubble-vent') ? (!world.puzzles.states.get('seedshot-bud')
            ? 'OPTIONAL: SHOOT THE GLOWING BUD TO GROW A TEMPORARY REEF SHELF'
            : 'SEEDSHOT SHELF IS OPEN — CROSS THE THORN GAP BEFORE IT RETRACTS')
            : !world.puzzles.states.get('shell-organism') ? 'OPEN THE SHELL NURSERY  ·  FOLLOW THE REEF CURRENT'
              : !world.puzzles.states.get('nursery-bud') ? 'AWAKEN THE NURSERY BLOOM'
                : !world.puzzles.states.get('reef-anemone') ? 'WAKE THE REEF ANEMONE'
                  : 'AWAKEN THE FINAL CORAL BUD'
        : world.puzzles.config.id === 'anemone-gardens'
          ? !world.puzzles.states.get('blue-anemone') ? 'FOLLOW GLOWFISH TO THE BLUE ANEMONE'
            : !world.puzzles.states.get('garden-resonator') ? 'OPTIONAL: C / NUM * WHISTLE — GARDEN CRYSTAL'
              : !world.puzzles.states.get('crosscurrent-anemone') ? 'FOLLOW GLOWFISH TO THE CROSSCURRENT ANEMONE'
              : !world.puzzles.states.get('shell-plate') ? 'PUSH THE PEARL SHELL ONTO ITS PLATE  ·  OPEN THE CURRENT'
                : !world.puzzles.states.get('hollow-anemone') ? 'FOLLOW GLOWFISH TO THE HOLLOW ANEMONE'
                  : 'FOLLOW THE CURRENT TO THE GARDEN LANTERN'
          : world.puzzles.config.id === 'heart-of-the-reef'
            ? !world.puzzles.states.get('tide-heart') ? 'E: RESTORE THE TIDE HEART  ·  GLOWFISH WILL JOIN YOU'
              : !world.puzzles.states.get('glow-heart') ? 'RESTORE THE GLOW HEART'
                : !world.puzzles.states.get('deep-echo-shell') ? 'Q: SONAR TO REVEAL THE HIDDEN ECHO SHELL  ·  E: AWAKEN IT'
                  : !world.puzzles.states.get('root-heart') ? 'RESTORE THE ROOT HEART  ·  THEN Q: EXPOSE THE WARDEN CORE'
                    : 'ALL FOUR REEF ECHOES ARE RESTORED  ·  Q: EXPOSE THE WARDEN CORE'
            : world.puzzles.config.id === 'forgotten-entrance'
              ? 'E: ROTATE EACH MIRROR  ·  GUIDE EVERY BEAM TO A PRISM'
              : world.puzzles.config.id === 'flooded-archives'
                ? ['reservoir-gate', 'west-current-gate', 'east-waterwheel-gate'].every(id => world.puzzles.states.get(id))
                  ? 'PUSH THE STONE INTO THE EAST CURRENT  ·  GUIDE IT TO THE CRADLE'
                  : 'OPEN THE THREE SLUICES  ·  THEN PUSH THE STONE INTO THE EAST FLOW'
                : world.puzzles.config.id === 'colossus-sanctuary'
                  ? world.puzzles.states.get('colossus-pressure-plate') && world.puzzles.states.get('colossus-prism')
                    ? 'OPEN BOTH PRESSURE VALVES  ·  Q: SONAR AFTER THE SANCTUARY AWAKENS'
                    : 'SEAT THE WEIGHT  ·  ALIGN THE MIRROR  ·  LIGHT THE PRISM'
                  : world.puzzles.config.id === 'tangled-forest'
                    ? !world.puzzles.states.get('seedling-bud') ? 'E: WAKE THE SEEDLING  ·  THEN TURN THE KELP FAN'
                      : world.puzzles.states.get('kelp-fan') !== 1 ? 'TURN THE KELP FAN TO OPEN THE ROOT CURRENT'
                        : !world.puzzles.states.get('side-root-switch') ? 'FOLLOW THE ROOT CURRENT  ·  ACTIVATE THE SIDE SWITCH'
                          : 'FOLLOW THE ROOT PATH TO THE HEART ROOT GATE'
                    : world.puzzles.config.id === 'spore-gardens'
                      ? !world.puzzles.states.get('amber-spore-bell') ? 'FOLLOW GLOWFISH TO THE AMBER SPORE BELL'
                        : !world.puzzles.states.get('teal-spore-bell') ? 'FOLLOW GLOWFISH TO THE TEAL SPORE BELL'
                          : world.puzzles.states.get('crosswind-fan') !== 1 ? 'ALIGN THE CROSSWIND FAN  ·  FOLLOW THE SCHOOL'
                            : !world.puzzles.states.get('violet-spore-bell') ? 'FOLLOW THE GLOWFISH TO THE VIOLET SPORE BELL'
                              : !world.puzzles.states.get('mooncap-frond') ? 'FOLD BACK THE MOONCAP FROND'
                                : 'FOLLOW THE GLOWFISH TO THE CENTRAL BLOOM'
                      : world.puzzles.config.id === 'kelp-cathedral'
                        ? !world.puzzles.states.get('tide-valve') ? 'OPEN THE TIDE VALVE TO START THE CURRENT'
                          : !world.puzzles.states.get('tide-receiver') ? 'ALIGN THE TIDE DEFLECTOR  ·  LIGHT THE RECEIVER'
                            : !world.puzzles.states.get('spore-pillar-a') ? 'ACTIVATE ROOT PILLARS IN ORDER 1 → 2 → 3'
                              : !world.puzzles.states.get('spore-pillar-c') ? 'CONTINUE THE ROOT PILLAR SEQUENCE'
                                : 'PUSH THE SEED STONE INTO THE ROOT CRADLE  ·  Q: SONAR'
                        : world.puzzles.config.id === 'frozen-labyrinth'
                          ? !world.puzzles.states.get('shore-prism') ? 'ALIGN THE SHORE MIRROR UNTIL THE FIRST PRISM LIGHTS'
                            : !world.puzzles.states.get('frost-prism') ? 'TURN THE BLUE CAVERN MIRROR UNTIL THE FROST PRISM LIGHTS'
                              : !world.puzzles.states.get('hidden-frost-receiver') ? 'Q: REVEAL THE FROST RECEIVER  ·  E: ACTIVATE IT'
                                : !world.puzzles.states.get('aurora-prism') ? 'ALIGN THE AURORA MIRROR TO LIGHT THE FINAL PRISM'
                                  : 'ALL THREE ICE PRISMS ARE LIT'
                          : world.puzzles.config.id === 'drifting-ice-fields'
                            ? world.puzzles.states.get('west-floe') !== 1 ? 'PUSH THE WESTERN FLOE INTO ITS MOORING'
                              : !world.puzzles.states.get('west-current-valve') ? 'MOOR THE WEST FLOE  ·  OPEN ITS CROSSING VALVE'
                                : world.puzzles.states.get('middle-floe') !== 1 ? 'PUSH THE MIDDLE FLOE INTO ITS MOORING'
                                  : !world.puzzles.states.get('middle-current-valve') ? 'MOOR THE MIDDLE FLOE  ·  OPEN ITS CROSSING VALVE'
                                    : world.puzzles.states.get('east-floe') !== 1 ? 'PUSH THE EASTERN FLOE INTO ITS MOORING'
                                      : !world.puzzles.states.get('east-current-valve') ? 'MOOR THE EAST FLOE  ·  OPEN THE FINAL CROSSING'
                                        : 'THREE FLOES MOORED  ·  FOLLOW THE OPEN CURRENT TO THE EXIT'
                            : world.puzzles.config.id === 'pressure-stations'
                              ? !world.puzzles.states.get('north-station-valve') ? 'OPEN THE NORTH STATION VALVE'
                                : world.puzzles.states.get('north-deflector') !== 2 ? 'ALIGN THE NORTH PRESSURE DEFLECTOR TO START THE FLOW'
                                  : !world.puzzles.states.get('hidden-sponge-receiver') ? 'Q: SONAR TO FIND THE SPONGE RELAY  ·  E: WAKE IT'
                                    : !world.puzzles.states.get('lower-lock-valve') ? 'OPEN THE LOWER TRANSIT LOCK'
                                      : 'SET THE TRANSIT RELIEF WHEEL TO 1'
                              : world.puzzles.config.id === 'black-smoker-fields'
                                ? !world.puzzles.states.get('hidden-smoker-receiver') ? 'Q: SONAR NEAR THE WESTERN SMOKER  ·  E: WAKE THE RECEIVER'
                                  : world.puzzles.states.get('west-basalt-baffle') !== 2 ? 'ALIGN THE WESTERN BASALT BAFFLE'
                                    : !world.puzzles.states.get('smoker-cradle') ? 'GUIDE THE BASALT CORE INTO THE CRADLE DURING A SURGE'
                                      : world.puzzles.states.get('east-basalt-baffle') !== 3 ? 'TURN THE EASTERN BASALT BAFFLE'
                                        : 'STABILIZE THE SMOKER REGULATOR'
                                : world.puzzles.config.id === 'abyssal-engine'
                                  ? !world.puzzles.states.get('intake-valve') ? 'OPEN THE ENGINE INTAKE VALVE'
                                    : !world.puzzles.states.get('intake-prism') ? 'ALIGN THE INTAKE DEFLECTOR TO LIGHT ITS PRISM'
                                      : !world.puzzles.states.get('hidden-echo-receiver') ? 'Q: SONAR TO FIND THE HIDDEN ECHO COIL  ·  E: WAKE IT'
                                        : !world.puzzles.states.get('pressure-coil') ? 'OPEN THE PRESSURE COIL'
                                          : !world.puzzles.states.get('engine-prism') ? 'FOCUS THE ENGINE LIGHT COIL TO LIGHT THE FINAL PRISM'
                                            : 'RESTART THE ENGINE HEART  ·  Q: SONAR AFTERWARD'
                              : world.puzzles.config.id === 'rune-fjords'
                                ? !world.puzzles.states.get('shore-rune') ? 'RESTORE THE SHORE RUNE'
                                  : !world.puzzles.states.get('tide-rune') ? 'FOLLOW THE CURRENT TO THE TIDE RUNE'
                                    : !world.puzzles.states.get('sky-rune') ? 'Q: SONAR TO REVEAL THE HIDDEN SKY RUNE'
                                      : world.puzzles.states.get('fjord-gate') !== 1 ? 'ALIGN THE FJORD GATE TO LIGHT THE PRISM'
                                        : 'THE THREE FJORD RUNES ARE RESTORED'
                              : world.puzzles.config.id === 'roots-of-yggdrasil'
                                ? !world.puzzles.states.get('west-root-plate') ? 'GUIDE THE WESTERN ROOT WEIGHT INTO ITS CRADLE'
                                  : !world.puzzles.states.get('root-current-valve') ? 'OPEN THE WORLD TREE CURRENT'
                                    : !world.puzzles.states.get('hidden-root-rune-a') ? 'Q: SONAR TO FIND THE FIRST ROOT RUNE'
                                      : !world.puzzles.states.get('hidden-root-rune-b') ? 'FOLLOW THE ROOT PATH  ·  Q: FIND THE SECOND RUNE'
                                        : !world.puzzles.states.get('east-root-plate') ? 'GUIDE THE EASTERN ROOT WEIGHT INTO ITS CRADLE'
                                          : world.puzzles.states.get('world-tree-mirror') !== 2 ? 'ALIGN THE WORLD TREE MIRROR TO LIGHT THE PRISM'
                                            : 'BOTH WORLD ROOTS ARE RECONNECTED'
                              : world.puzzles.config.id === 'ragnarok-sanctum'
                                ? !world.puzzles.states.get('fjord-rune-a') ? 'ACTIVATE THE FIRST FJORD RUNE'
                                  : !world.puzzles.states.get('fjord-rune-b') ? 'ACTIVATE THE SECOND FJORD RUNE'
                                    : !world.puzzles.states.get('fjord-rune-c') ? 'Q: SONAR TO REVEAL THE HIDDEN SKY RUNE'
                                      : !world.puzzles.states.get('root-valve') ? 'OPEN THE WORLD ROOT CURRENT'
                                        : !world.puzzles.states.get('root-cradle') ? 'GUIDE THE FINAL ROOT ANCHOR INTO ITS CRADLE'
                                          : !world.puzzles.states.get('sanctum-prism') ? 'ALIGN THE RAGNAROK WHEEL TO LIGHT THE SANCTUM PRISM'
                                            : !world.puzzles.states.get('hidden-aurora-receiver') ? 'Q: SONAR NEAR THE AURORA SEAL  ·  E: ACTIVATE IT'
                                              : 'RAGNAROK SANCTUM RESTORED  ·  Q: SONAR TO EXPOSE THE BOSS CORE'
                              : world.puzzles.config.id === 'aurora-vault'
                              ? !world.puzzles.states.get('low-beacon') ? 'ACTIVATE THE LOW AURORA BEACON FIRST'
                                : !world.puzzles.states.get('vault-beacon') ? 'FOLLOW THE BEACON SEQUENCE TO THE VAULT'
                                  : !world.puzzles.states.get('crown-beacon') ? 'RESTORE THE CROWN BEACON TO COMPLETE THE SEQUENCE'
                                    : world.puzzles.states.get('prism-wheel') !== 2 ? 'ALIGN THE PRISM WHEEL TO LIGHT THE AURORA PRISM'
                                      : !world.puzzles.states.get('hidden-archive-receiver') ? 'Q: SONAR NEAR THE PRISM  ·  E: WAKE THE HIDDEN ARCHIVE'
                                        : 'AURORA VAULT RESTORED  ·  Q: SONAR TO EXPOSE THE LEVIATHAN CORE'
                              : hasSonar ? 'E / NUM 0: INTERACT   ·   Q / NUM .: SONAR'
                    : hasPushable ? 'E / NUM 0: INTERACT   ·   SWIM TO PUSH'
                      : 'E / NUM 0: INTERACT');
      const bossHint = world.puzzles.config.bossWeakness && world.puzzles.isComplete() ? 'Q / NUM .: SONAR TO EXPOSE BOSS CORE' : null;
      ctx.fillText(bossHint ?? puzzleHint, 28, top + 49);
      if (shadeHint) {
        ctx.fillStyle = '#d7c8ff';
        ctx.font = 'bold 10px system-ui, sans-serif';
        ctx.fillText(world.coopActive ? 'P1 R: RECORD / T: PLAY  ·  P2 NUM /: RECORD / NUM 5: PLAY' : 'R: RECORD / STOP SHADE  ·  T: PLAY SHADE', 28, top + 65);
      }
      if (surfHint) {
        ctx.fillStyle = '#9cecff';
        ctx.font = 'bold 10px system-ui, sans-serif';
        ctx.fillText(surfHint, 28, top + (shadeHint ? 82 : 66));
      }
      if (hasBossHint) {
        ctx.fillStyle = world.puzzles.isBossVulnerable() ? '#9cf5ca' : '#ffc879';
        ctx.font = 'bold 11px system-ui, sans-serif';
        const bossY = top + (shadeHint ? (surfHint ? 102 : 84) : (surfHint ? 86 : 68));
        ctx.fillText(world.puzzles.isBossVulnerable() ? 'BOSS CORE EXPOSED — FIRE!' : 'BOSS SHIELDED — SONAR PULSE', 28, bossY);
      }
      ctx.restore();
    }
    // Directional arrows remain visible after a revealed target leaves the camera view.
    drawSonarEdgeIndicators(world, ctx);
  }

  #drawDecoration(ctx, item, theme) {
    const scale = item.scale ?? 1;
    ctx.save();
    ctx.translate(item.x, item.y);
    ctx.scale(scale, scale);
    ctx.fillStyle = theme.accent;
    ctx.strokeStyle = theme.detail;
    ctx.lineWidth = 3;
    if (['coral','kelp','flower','fan','root-tree','reef-fan','coral-tower','kelp-arch','leaf-canopy','forest-flower','ice-crystal','glow-sponge'].includes(item.type)) {
      const height = item.type.includes('tower') || item.type.includes('arch') ? 92 : 64;
      for (let i=-2;i<=2;i++) {
        const sway = i * 18;
        ctx.beginPath(); ctx.moveTo(sway,0);
        ctx.quadraticCurveTo(sway*1.3,-height*.45,sway*.6,-height);
        ctx.stroke();
        ctx.beginPath();ctx.arc(sway*.6,-height,7,0,Math.PI*2);ctx.fill();
      }
      if(item.type==='kelp-arch'||item.type==='root-tree'){ctx.lineWidth=7;ctx.beginPath();ctx.moveTo(-44,0);ctx.quadraticCurveTo(-55,-100,0,-118);ctx.quadraticCurveTo(55,-100,44,0);ctx.stroke();}
      if(item.type==='forest-flower'||item.type==='flower'){ctx.fillStyle=theme.detail;for(let i=0;i<6;i++){ctx.beginPath();ctx.arc(Math.cos(i*Math.PI/3)*10,-58+Math.sin(i*Math.PI/3)*10,6,0,Math.PI*2);ctx.fill();}}
    } else if (['arch','coral-arch','ruin-arch','ice-arch','rune-arch','fjord-bridge'].includes(item.type)) {
      ctx.lineWidth=10;ctx.strokeStyle=theme.trim;ctx.beginPath();ctx.moveTo(-52,0);ctx.lineTo(-45,-65);ctx.quadraticCurveTo(0,-118,45,-65);ctx.lineTo(52,0);ctx.stroke();
      ctx.lineWidth=4;ctx.strokeStyle=theme.detail;ctx.beginPath();ctx.arc(0,-65,38,Math.PI,0);ctx.stroke();
      for(const side of [-1,1]){ctx.fillStyle=theme.accent;ctx.beginPath();ctx.arc(side*48,-10,8,0,Math.PI*2);ctx.fill();}
    } else if (['pillar','statue','broken-column','root-pillar','rune-stones','biolume-pillar','vent-stack','hadal-chimney','trench-rock','glacier-spire'].includes(item.type)) {
      ctx.fillStyle=theme.terrain;ctx.beginPath();ctx.moveTo(-25,0);ctx.lineTo(-20,-72);ctx.lineTo(-12,-92);ctx.lineTo(0,-80);ctx.lineTo(15,-98);ctx.lineTo(22,-70);ctx.lineTo(25,0);ctx.closePath();ctx.fill();ctx.stroke();
      ctx.fillStyle=theme.trim;ctx.fillRect(-28,-8,56,8);ctx.fillRect(-22,-55,44,5);
      if(item.type.includes('rune')){ctx.strokeStyle=theme.detail;ctx.lineWidth=3;ctx.beginPath();ctx.moveTo(0,-60);ctx.lineTo(0,-24);ctx.moveTo(-10,-50);ctx.lineTo(10,-40);ctx.stroke();}
    } else if (['crystal','iceberg','abyss-crystal','ice-crystal'].includes(item.type)) {
      ctx.beginPath();ctx.moveTo(-30,0);ctx.lineTo(-14,-58);ctx.lineTo(0,-95);ctx.lineTo(20,-45);ctx.lineTo(32,0);ctx.closePath();ctx.fill();ctx.stroke();
      ctx.fillStyle=theme.detail;ctx.beginPath();ctx.moveTo(0,-95);ctx.lineTo(4,-35);ctx.lineTo(18,-45);ctx.closePath();ctx.fill();
    } else if (['mosaic','shell-bed','glow-sponge'].includes(item.type)) {
      for(let i=0;i<7;i++){ctx.beginPath();ctx.ellipse((i-3)*11,-8-(i%3)*6,9,5,i*.25,0,Math.PI*2);ctx.fill();ctx.stroke();}
    } else if (['bubble-column','pressure-rift','rift-portal','frozen-cave','sunken-vault','aurora-ribbon','angler-lantern'].includes(item.type)) {
      ctx.globalAlpha=.72;ctx.strokeStyle=theme.accent;ctx.lineWidth=6;
      ctx.beginPath();ctx.ellipse(0,-40,32,55,0,0,Math.PI*2);ctx.stroke();
      ctx.globalAlpha=.25;ctx.fillStyle=theme.detail;ctx.beginPath();ctx.ellipse(0,-40,24,44,0,0,Math.PI*2);ctx.fill();
      ctx.globalAlpha=1;ctx.fillStyle=theme.detail;for(let i=0;i<5;i++){ctx.beginPath();ctx.arc((i-2)*9,-70-i%2*10,3+i%2,0,Math.PI*2);ctx.fill();}
    } else if (['wreck','vine-wall','rift-spire'].includes(item.type)) {
      ctx.beginPath();ctx.moveTo(-38,0);ctx.lineTo(-28,-42);ctx.lineTo(-8,-28);ctx.lineTo(8,-72);ctx.lineTo(28,-45);ctx.lineTo(40,0);ctx.closePath();ctx.fill();ctx.stroke();
      ctx.strokeStyle=theme.detail;ctx.beginPath();ctx.moveTo(-25,-20);ctx.lineTo(24,-20);ctx.moveTo(-10,-42);ctx.lineTo(18,-55);ctx.stroke();
    } else if (['coral','kelp','flower','fan','root-tree'].includes(item.type)) {
      for (let i = -1; i <= 1; i++) {
        ctx.beginPath();
        ctx.moveTo(0, 0);
        ctx.quadraticCurveTo(i * 20, -22, i * 15, -62 - Math.abs(i) * 8);
        ctx.stroke();
      }
      if (item.type === 'flower') { ctx.fillStyle = theme.detail; ctx.beginPath(); ctx.arc(0,-60,9,0,Math.PI*2); ctx.fill(); }
    } else if (['crystal','iceberg','pillar','statue'].includes(item.type)) {
      ctx.beginPath(); ctx.moveTo(-24,0); ctx.lineTo(-12,-48); ctx.lineTo(0,-68); ctx.lineTo(16,-38); ctx.lineTo(26,0); ctx.closePath(); ctx.fill(); ctx.stroke();
    } else if (item.type === 'snowflake') {
      for (let i=0;i<6;i++) { ctx.rotate(Math.PI/3); ctx.beginPath(); ctx.moveTo(0,-30); ctx.lineTo(0,30); ctx.stroke(); }
    } else if (item.type === 'angler' || item.type === 'seal') {
      ctx.beginPath(); ctx.ellipse(0,-12,26,14,0,0,Math.PI*2); ctx.fill(); ctx.stroke();
      ctx.fillStyle = theme.detail; ctx.beginPath(); ctx.arc(12,-17,3,0,Math.PI*2); ctx.fill();
    } else {
      ctx.beginPath(); ctx.ellipse(0,-12,18,12,0,0,Math.PI*2); ctx.fill(); ctx.stroke();
    }
    ctx.restore();
  }

  #drawHazard(ctx, hazard, theme) {
    ctx.save();
    if (hazard.type === 'spikes') {
      ctx.fillStyle = '#e85d75';
      const count = Math.max(2, Math.floor(hazard.w / 18));
      for (let i=0;i<count;i++) {
        const x = hazard.x + i * hazard.w / count;
        ctx.beginPath(); ctx.moveTo(x,hazard.y+hazard.h); ctx.lineTo(x+hazard.w/count/2,hazard.y); ctx.lineTo(x+hazard.w/count,hazard.y+hazard.h); ctx.closePath(); ctx.fill();
      }
    } else {
      ctx.fillStyle = 'rgba(255,120,90,0.25)';
      ctx.fillRect(hazard.x,hazard.y,hazard.w,hazard.h);
      ctx.strokeStyle = '#ffb36b'; ctx.lineWidth = 3;
      ctx.beginPath(); ctx.moveTo(hazard.x,hazard.y+hazard.h); ctx.quadraticCurveTo(hazard.x+hazard.w/2,hazard.y-12,hazard.x+hazard.w,hazard.y+hazard.h); ctx.stroke();
    }
    ctx.restore();
  }

  #drawCollectible(ctx, item, collected = false) {
    if (collected) return;
    ctx.save();
    ctx.translate(item.x + 15, item.y + 15);
    if (item.type === 'badge') {
      const palettes=[['#ffb06e','#713b45'],['#62e3cf','#12546a'],['#b5a2ff','#3e3977'],['#9fe7d2','#245e57'],['#d4f1ff','#315f86'],['#6be8df','#123f60'],['#d9f4ff','#456d91']];
      const [accent,shadow]=palettes[Math.floor((item.badgeId-1)/3)]??palettes[0];
      ctx.shadowColor=accent;ctx.shadowBlur=10;
      ctx.fillStyle=shadow;ctx.strokeStyle='#fff2c8';ctx.lineWidth=2;
      ctx.beginPath();ctx.moveTo(0,-14);ctx.lineTo(12,-9);ctx.lineTo(14,3);ctx.lineTo(8,13);ctx.lineTo(0,17);ctx.lineTo(-8,13);ctx.lineTo(-14,3);ctx.lineTo(-12,-9);ctx.closePath();ctx.fill();ctx.stroke();
      ctx.shadowBlur=0;ctx.fillStyle=accent;ctx.beginPath();ctx.moveTo(0,-10);ctx.lineTo(9,-6);ctx.lineTo(10,3);ctx.lineTo(0,12);ctx.lineTo(-10,3);ctx.lineTo(-9,-6);ctx.closePath();ctx.fill();
      ctx.strokeStyle='#fff8dc';ctx.lineWidth=1.8;ctx.lineCap='round';ctx.lineJoin='round';
      const motif=(item.badgeId-1)%7;
      ctx.beginPath();
      if(motif===0){ctx.moveTo(-5,0);ctx.quadraticCurveTo(0,-7,5,0);ctx.moveTo(-5,4);ctx.quadraticCurveTo(0,-3,5,4);}
      else if(motif===1){ctx.moveTo(0,7);ctx.lineTo(0,-7);ctx.moveTo(0,-1);ctx.lineTo(-5,-6);ctx.moveTo(0,-3);ctx.lineTo(5,-8);}
      else if(motif===2){ctx.moveTo(0,7);ctx.lineTo(0,-8);ctx.moveTo(-6,-4);ctx.lineTo(0,1);ctx.lineTo(6,-4);}
      else if(motif===3){ctx.moveTo(0,-8);ctx.lineTo(7,0);ctx.lineTo(0,8);ctx.lineTo(-7,0);ctx.closePath();}
      else if(motif===4){ctx.ellipse(0,0,7,4,0,0,Math.PI*2);ctx.moveTo(0,-4);ctx.lineTo(4,0);ctx.lineTo(0,4);}
      else if(motif===5){ctx.arc(0,0,7,-1.2,2.4);ctx.arc(0,1,3,-1,2);}
      else{ctx.rect(-6,-6,12,12);ctx.moveTo(-4,1);ctx.lineTo(0,5);ctx.lineTo(4,1);}
      ctx.stroke();
      ctx.fillStyle='#fff';ctx.beginPath();ctx.arc(-7,-8,2,0,Math.PI*2);ctx.fill();
    } else if (item.type === 'powerup' && item.powerUp === 'sea-berry') {
      ctx.fillStyle = '#f04e86'; ctx.strokeStyle = '#ffd4e3'; ctx.lineWidth = 2;
      ctx.beginPath(); ctx.ellipse(0, 2, 10, 12, -0.25, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
      ctx.fillStyle = '#65d77c'; ctx.beginPath(); ctx.ellipse(2, -11, 5, 3, -0.5, 0, Math.PI * 2); ctx.fill();
      ctx.fillStyle = '#fff'; ctx.beginPath(); ctx.arc(-3, -1, 2, 0, Math.PI * 2); ctx.fill();
    } else if (item.type === 'powerup' && item.powerUp === 'golden-krill') {
      ctx.fillStyle = '#ffc83d'; ctx.strokeStyle = '#fff0a8'; ctx.lineWidth = 2;
      ctx.beginPath(); ctx.moveTo(-10, 0); ctx.lineTo(-5, -7); ctx.lineTo(0, -4);
      ctx.lineTo(5, -7); ctx.lineTo(10, 0); ctx.lineTo(5, 7); ctx.lineTo(0, 4);
      ctx.lineTo(-5, 7); ctx.closePath(); ctx.fill(); ctx.stroke();
      ctx.fillStyle = '#fff'; ctx.fillRect(-3, -2, 2, 2); ctx.fillRect(3, -2, 2, 2);
    } else if (item.type === 'powerup' && item.powerUp === 'bubble-shell') {
      ctx.fillStyle = '#55dcff'; ctx.strokeStyle = '#e2fbff'; ctx.lineWidth = 2;
      ctx.beginPath(); ctx.arc(0, 0, 11, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
      ctx.strokeStyle = '#087baf'; ctx.lineWidth = 2;
      for (let k = -2; k <= 2; k++) { ctx.beginPath(); ctx.arc(k * 4, 0, 7, 0.15 * Math.PI, 0.85 * Math.PI); ctx.stroke(); }
      ctx.fillStyle = '#fff'; ctx.beginPath(); ctx.arc(-4, -5, 3, 0, Math.PI * 2); ctx.fill();
    } else if (item.type === 'powerup' && item.powerUp === 'double-shot') {
      ctx.shadowColor = '#54eaff'; ctx.shadowBlur = 12;
      ctx.fillStyle = '#123e67'; ctx.strokeStyle = '#a8f7ff'; ctx.lineWidth = 2;
      ctx.beginPath(); ctx.arc(0, 0, 12, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
      ctx.shadowBlur = 0; ctx.fillStyle = '#e8ffff';
      ctx.beginPath(); ctx.ellipse(-3, -3, 5, 2.5, 0, 0, Math.PI * 2); ctx.fill();
      ctx.beginPath(); ctx.ellipse(3, 4, 5, 2.5, 0, 0, Math.PI * 2); ctx.fill();
      ctx.strokeStyle = '#54eaff'; ctx.lineWidth = 1.5;
      ctx.beginPath(); ctx.moveTo(-8, -8); ctx.lineTo(-4, -5); ctx.moveTo(8, 8); ctx.lineTo(4, 5); ctx.stroke();
    } else if (item.type === 'life') {
      ctx.fillStyle = '#ffe36b'; ctx.strokeStyle = '#fff5bc'; ctx.lineWidth = 2;
      ctx.beginPath(); ctx.moveTo(0, -12); ctx.lineTo(11, 0); ctx.lineTo(0, 12);
      ctx.lineTo(-11, 0); ctx.closePath(); ctx.fill(); ctx.stroke();
      ctx.fillStyle = '#fff'; ctx.font = 'bold 14px sans-serif';
      ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText('+', 0, 0);
    } else {
      ctx.fillStyle = '#fff'; ctx.strokeStyle = '#75f4d2'; ctx.lineWidth = 3;
      ctx.beginPath(); ctx.arc(0, 0, 10, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
      ctx.fillStyle = '#087baf'; ctx.fillRect(-3, -7, 6, 14);
    }
    ctx.restore();
  }
}

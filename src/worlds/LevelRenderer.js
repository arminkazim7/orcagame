import { GAME_CONFIG } from '../game-config.js';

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
      ctx.fillStyle = theme.terrain;
      ctx.fillRect(platform.x, platform.y, platform.w, platform.h);
      ctx.fillStyle = theme.trim;
      ctx.fillRect(platform.x, platform.y, platform.w, platform.id.includes('floor') || platform.id.includes('bank') || platform.id.includes('shore') ? 8 : 5);
      if (platform.oneWay) {
        ctx.fillStyle = theme.accent;
        ctx.fillRect(platform.x + 5, platform.y + 6, Math.max(0, platform.w - 10), 3);
      }
    }
    for (const decoration of level.decorations ?? []) this.#drawDecoration(ctx, decoration, theme);
    for (const hazard of level.hazards ?? []) this.#drawHazard(ctx, hazard, theme);
    ctx.fillStyle = theme.detail;
    ctx.fillRect(level.exit.x, level.exit.y, level.exit.w, level.exit.h);
    ctx.fillStyle = '#174f61';
    ctx.fillRect(level.exit.x + 10, level.exit.y + 10, level.exit.w - 20, level.exit.h - 10);
    for (const item of level.collectibles) this.#drawCollectible(ctx, item, world.collectibleState.has(item.id));
    world.player.render(ctx);
    world.encounters.renderEnemies(ctx, { x: world.cameraX, y: world.cameraY });
    ctx.restore();
  }

  #drawDecoration(ctx, item, theme) {
    const scale = item.scale ?? 1;
    ctx.save();
    ctx.translate(item.x, item.y);
    ctx.scale(scale, scale);
    ctx.fillStyle = theme.accent;
    ctx.strokeStyle = theme.detail;
    ctx.lineWidth = 3;
    if (['coral','kelp','flower','fan','root-tree'].includes(item.type)) {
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

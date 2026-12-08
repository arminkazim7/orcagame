import { GAME_CONFIG } from '../game-config.js';

const MAX_ANCHORS = 12;
const MAX_LAUNCH_SPEED = 380;
const MAX_HOLD_MS = 5000;
const clamp = (value, min, max) => Math.max(min, Math.min(max, value));
const isInteractHeld = input => input?.isDown?.('interact') === true || input?.interact === true;

/** Optional, transient hold-and-release movement for authored Kelp Forest stalks. */
export class AnchorSlingshotSystem {
  constructor() {
    this.states = new WeakMap();
  }

  validate(anchors = []) {
    if (!Array.isArray(anchors) || anchors.length > MAX_ANCHORS) {
      throw new TypeError('Invalid anchor point definition');
    }
    const ids = new Set();
    for (const anchor of anchors) {
      if (!anchor || typeof anchor.id !== 'string' || !anchor.id || ids.has(anchor.id) ||
          ![anchor.x, anchor.y, anchor.radius, anchor.flowX, anchor.flowY,
            anchor.launchSpeed ?? 300, anchor.maxHoldMs ?? 2600].every(Number.isFinite) ||
          anchor.radius < 24 || anchor.radius > 120 ||
          Math.hypot(anchor.flowX, anchor.flowY) < 1 || Math.hypot(anchor.flowX, anchor.flowY) > 320 ||
          (anchor.launchSpeed ?? 300) < 120 || (anchor.launchSpeed ?? 300) > MAX_LAUNCH_SPEED ||
          (anchor.maxHoldMs ?? 2600) < 250 || (anchor.maxHoldMs ?? 2600) > MAX_HOLD_MS) {
        throw new TypeError('Invalid anchor point definition');
      }
      ids.add(anchor.id);
    }
    return true;
  }

  update(dt, slots = [], anchors = []) {
    this.validate(anchors);
    const results = [];
    const frameMs = Number.isFinite(dt) ? clamp(dt, 0, 0.05) * 1000 : 0;
    for (const slot of slots) {
      const player = slot?.player;
      if (!player) continue;
      let state = this.states.get(player);
      if (!player.alive) {
        this.#clearPlayer(player);
        this.states.delete(player);
        continue;
      }
      if (state?.attached) {
        const anchor = anchors.find(item => item.id === state.anchorId);
        if (!anchor) {
          this.#clearPlayer(player);
          this.states.delete(player);
          continue;
        }
        state.elapsedMs += frameMs;
        if (!isInteractHeld(slot.input) || state.elapsedMs >= (anchor.maxHoldMs ?? 2600)) {
          const liveFlowX = Number.isFinite(player.currentVectorX) ? player.currentVectorX
            : (Number.isFinite(player.currentFlowX) ? player.currentFlowX : 0);
          const liveFlowY = Number.isFinite(player.currentVectorY) ? player.currentVectorY
            : (Number.isFinite(player.currentFlowY) ? player.currentFlowY : 0);
          const flowX = Math.hypot(liveFlowX, liveFlowY) >= 1 ? liveFlowX : anchor.flowX;
          const flowY = Math.hypot(liveFlowX, liveFlowY) >= 1 ? liveFlowY : anchor.flowY;
          const length = Math.hypot(flowX, flowY) || 1;
          const speed = clamp(anchor.launchSpeed ?? 300, 120, MAX_LAUNCH_SPEED);
          player.vx = clamp(flowX / length * speed, -MAX_LAUNCH_SPEED, MAX_LAUNCH_SPEED);
          player.vy = clamp(flowY / length * speed, -MAX_LAUNCH_SPEED, MAX_LAUNCH_SPEED);
          player.isAnchored = false;
          player.isSlingshotting = true;
          state.attached = false;
          state.launchMs = 420;
          results.push({ type: 'released', playerIndex: slot.index ?? 0, anchorId: anchor.id });
        } else {
          player.x = anchor.x - player.width / 2;
          player.y = anchor.y - player.height / 2;
          player.vx = 0;
          player.vy = 0;
          player.isAnchored = true;
        }
        continue;
      }

      if (state?.launchMs > 0) {
        state.launchMs = Math.max(0, state.launchMs - frameMs);
        player.isSlingshotting = state.launchMs > 0;
      } else {
        player.isSlingshotting = false;
      }

      if (!isInteractHeld(slot.input)) continue;
      const centerX = player.x + player.width / 2;
      const centerY = player.y + player.height / 2;
      const anchor = anchors.find(item =>
        Math.hypot(centerX - item.x, centerY - item.y) <= item.radius
      );
      if (!anchor) continue;
      state = { anchorId: anchor.id, attached: true, elapsedMs: 0, launchMs: 0 };
      this.states.set(player, state);
      player.x = anchor.x - player.width / 2;
      player.y = anchor.y - player.height / 2;
      player.vx = 0;
      player.vy = 0;
      player.isAnchored = true;
      player.isSlingshotting = false;
      results.push({ type: 'attached', playerIndex: slot.index ?? 0, anchorId: anchor.id });
    }
    return results;
  }

  render(ctx, anchors = [], cameraX = 0, cameraY = 0, players = []) {
    if (!Array.isArray(anchors) || !anchors.length) return;
    ctx.save();
    for (const anchor of anchors) {
      const x = anchor.x - cameraX, y = anchor.y - cameraY;
      ctx.strokeStyle = '#9be7a5';
      ctx.fillStyle = 'rgba(27,92,67,.42)';
      ctx.lineWidth = 2;
      ctx.beginPath();
      ctx.arc(x, y, 13, 0, Math.PI * 2);
      ctx.fill();
      ctx.stroke();
      ctx.beginPath();
      ctx.moveTo(x, y - 10);
      ctx.quadraticCurveTo(x - 15, y - 28, x - 5, y - 38);
      ctx.moveTo(x, y - 10);
      ctx.quadraticCurveTo(x + 15, y - 28, x + 5, y - 38);
      ctx.stroke();
      ctx.font = 'bold 9px system-ui, sans-serif';
      ctx.textAlign = 'center';
      ctx.fillStyle = '#eaffd8';
      ctx.fillText('HOLD INTERACT', x, y - 44);
    }
    const attached = players.some(player => player.isAnchored);
    const launched = players.some(player => player.isSlingshotting);
    if (attached || launched) {
      ctx.font = 'bold 11px system-ui, sans-serif';
      ctx.textAlign = 'center';
      ctx.fillStyle = '#eaffd8';
      ctx.fillText(attached ? 'ANCHORED · RELEASE INTERACT TO SLINGSHOT' : 'SLINGSHOT · STEER WITH THE FLOW',
        GAME_CONFIG.canvas.width / 2, GAME_CONFIG.canvas.height - 24);
    }
    ctx.restore();
  }

  clearPlayer(player) {
    if (!player) return;
    this.#clearPlayer(player);
    this.states.delete(player);
  }

  clear(players = []) {
    for (const player of players) this.#clearPlayer(player);
    this.states = new WeakMap();
  }

  #clearPlayer(player) {
    player.isAnchored = false;
    player.isSlingshotting = false;
  }
}

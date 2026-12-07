/** Small, self-contained projectile collection. Coordinates are world-space. */
export class Projectiles {
  constructor(options = {}) {
    this.items = [];
    this.speed = options.speed ?? 560;
    this.radius = options.radius ?? 5;
    this.cooldown = options.cooldown ?? 220;
    this.elapsed = this.cooldown;
  }

  shoot(orca) {
    if (this.elapsed < this.cooldown) return null;
    this.elapsed = 0;
    const scale = orca.sizeScale ?? 1;
    const x = orca.facing > 0 ? orca.x + orca.width + 2 : orca.x - 10;
    const y = orca.y + orca.height * 0.48;
    const createProjectile = (verticalVelocity = 0, verticalOffset = 0) => ({
      x, y: y + verticalOffset, prevX: x, prevY: y + verticalOffset,
      vx: this.speed * orca.facing, vy: verticalVelocity, kind: 'seedshot',
      radius: this.radius * Math.max(1, scale * 0.8), damage: 1, alive: true
    });
    if (orca.doubleShot) {
      const upper = createProjectile(-65, -3);
      const lower = createProjectile(65, 3);
      this.items.push(upper, lower);
      return upper;
    }
    const projectile = createProjectile();
    this.items.push(projectile);
    return projectile;
  }

  update(deltaTime, bounds = null) {
    const dt = Math.min(Math.max(deltaTime, 0), 1 / 30);
    this.elapsed += dt * 1000;
    for (const p of this.items) {
      p.prevX = p.x;
      p.prevY = p.y;
      p.x += p.vx * dt;
      p.y += (p.vy ?? 0) * dt;
      if (bounds && (p.x < bounds.left || p.x > bounds.right)) p.alive = false;
    }
    this.items = this.items.filter(p => p.alive && !p.consumed);
  }

  render(ctx) {
    for (const p of this.items) {
      if (p.consumed) continue;
      const x = p.x;
      ctx.save();
      ctx.shadowColor = '#8ff7ff';
      ctx.shadowBlur = 12;
      ctx.fillStyle = '#d9fbff';
      ctx.beginPath();
      ctx.ellipse(x, p.y, p.radius * 1.35, p.radius * 0.82, 0, 0, Math.PI * 2);
      ctx.fill();
      ctx.strokeStyle = '#8ce8c8';
      ctx.lineWidth = 1.5;
      ctx.beginPath();
      ctx.moveTo(x - p.radius * 0.8, p.y);
      ctx.quadraticCurveTo(x - p.radius * 2.2, p.y - p.radius * 1.2, x - p.radius * 2.5, p.y - p.radius * 0.35);
      ctx.moveTo(x - p.radius * 0.8, p.y);
      ctx.quadraticCurveTo(x - p.radius * 2.2, p.y + p.radius * 1.2, x - p.radius * 2.5, p.y + p.radius * 0.35);
      ctx.stroke();
      ctx.restore();
    }
  }

  clear() { this.items.length = 0; }
}

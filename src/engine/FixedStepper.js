/**
 * Fixed-timestep accumulator shared by the engine and the campaign runtime.
 *
 * Real frame time is fed in; the simulation advances in constant `step` slices so physics
 * and combat behave identically at 30, 60 or 144 fps. Frame time is clamped (`maxFrameTime`,
 * e.g. after a tab was suspended) and at most `maxSubSteps` slices run per frame; leftover
 * time beyond that is dropped instead of spiralling into ever longer frames.
 *
 * `step <= 0` selects variable-step mode: one update per frame with the clamped frame time.
 */
// Absorbs floating-point drift so a frame of exactly N steps runs N slices, not N-1.
const EPSILON = 1e-9;

export class FixedStepper {
  constructor({ step = 1 / 60, maxFrameTime = 0.25, maxSubSteps = 5 } = {}) {
    this.step = step;
    this.maxFrameTime = maxFrameTime;
    this.maxSubSteps = maxSubSteps;
    this.accumulator = 0;
  }

  /** Forget accumulated time (call when resuming, restarting or starting the loop). */
  reset() {
    this.accumulator = 0;
  }

  /**
   * @param {number} frameDt Real seconds since the previous frame.
   * @param {(dt:number)=>void} update Called once per simulation slice.
   * @param {()=>boolean} [canContinue] Checked before every slice (e.g. the loop was paused).
   * @returns {{steps:number, alpha:number}} Slices run and the interpolation factor in [0,1).
   */
  advance(frameDt, update, canContinue = () => true) {
    const dt = frameDt > 0 ? Math.min(frameDt, this.maxFrameTime) : 0;
    if (!(this.step > 0)) {
      if (dt > 0 && canContinue()) { update(dt); return { steps: 1, alpha: 1 }; }
      return { steps: 0, alpha: 1 };
    }
    this.accumulator += dt;
    let steps = 0;
    while (this.accumulator + EPSILON >= this.step && steps < this.maxSubSteps && canContinue()) {
      update(this.step);
      this.accumulator -= this.step;
      steps++;
    }
    if (steps === this.maxSubSteps && this.accumulator + EPSILON >= this.step) this.accumulator = 0; // drop, don't spiral
    return { steps, alpha: Math.max(0, this.accumulator) / this.step };
  }
}

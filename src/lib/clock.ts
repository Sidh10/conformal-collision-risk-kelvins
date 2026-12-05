/**
 * Simulation clock shared by the whole scene. Advanced once per frame from the
 * single GSAP ticker (see FrameDriver), so Earth rotation, satellite motion and
 * the sun direction all agree.
 */
export const TIME_SCALE = 60 // one simulated minute per real second

export const clock = {
  /** simulated UTC time, ms since Unix epoch */
  simMs: Date.now(),
  /** real seconds since start */
  elapsed: 0,
  /** last real frame delta, seconds */
  delta: 0,
}

export function tickClock(deltaSeconds: number) {
  const d = Math.min(deltaSeconds, 0.1) // never jump after a stalled tab
  clock.delta = d
  clock.elapsed += d
  clock.simMs += d * 1000 * TIME_SCALE
}

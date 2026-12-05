import { Vector3 } from 'three'
import { sunDirection } from './astro'
import { clock } from './clock'

/**
 * Camera poses and the story crossing point are authored in a "sun frame"
 * (Sun along +x, y up) and rotated into the inertial scene once at load, so a
 * chapter that should look at the night side does so whatever the real date.
 * The Sun barely moves in inertial space during a session, so this stays valid.
 */
const sun0 = sunDirection(new Date(clock.simMs), new Vector3())
export const SUN_AZIMUTH = Math.atan2(-sun0.z, sun0.x)

const AXIS = new Vector3(0, 1, 0)
export function sunFrameToWorld(v: [number, number, number] | Vector3, out = new Vector3()) {
  if (Array.isArray(v)) out.set(v[0], v[1], v[2])
  else out.copy(v)
  return out.applyAxisAngle(AXIS, SUN_AZIMUTH)
}

import { gstime, jday, sunPos } from 'satellite.js'
import { Vector3 } from 'three'

/** Scene units: 1 = Earth's mean radius. */
export const EARTH_RADIUS_KM = 6371

/** ECI (x, y, z), z = north pole  ->  three.js (x, z, -y), y = up. */
export function eciToScene(x: number, y: number, z: number, out: Vector3, scale = 1 / EARTH_RADIUS_KM) {
  return out.set(x * scale, z * scale, -y * scale)
}

/** Greenwich sidereal angle; Earth mesh rotation.y equals this (texture lon 0 at +x). */
export function earthRotation(date: Date) {
  return gstime(date)
}

/** Unit vector toward the Sun, scene axes. */
export function sunDirection(date: Date, out: Vector3) {
  const { rsun } = sunPos(jday(date))
  return eciToScene(rsun.x, rsun.y, rsun.z, out, 1).normalize()
}

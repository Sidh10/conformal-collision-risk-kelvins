import { useFrame } from '@react-three/fiber'
import gsap from 'gsap'
import { useEffect, useMemo, useRef } from 'react'
import { AdditiveBlending, BufferAttribute, BufferGeometry, Color, Line, LineBasicMaterial, Mesh, MeshBasicMaterial, Quaternion, Vector3 } from 'three'
import { clock } from '../lib/clock'
import { sunFrameToWorld } from '../lib/frame'
import { store } from '../lib/store'

/**
 * Two highlighted "story" satellites on converging orbits.
 * A SCRIPTED ILLUSTRATION, not real objects: two circular orbits whose planes
 * share one crossing point; both reach it at nearly the same moment every
 * period, passing with a small radial offset.
 */
// authored in the sun frame: on the night side near the dawn terminator, facing the chapter-2 camera
export const CROSSING = sunFrameToWorld(new Vector3(-0.42, 0.5, 0.76).normalize())
const PERIOD = 36 // real seconds per scripted orbit
const TRAIL_DEG = 38
const TRAIL_N = 64

const COOL = new Color(0.78, 0.9, 1.0).multiplyScalar(2.2)
const WARM = new Color(1.0, 0.42, 0.2).multiplyScalar(3.2) // danger colour, only near closest approach

/**
 * Shared, mutable story state (read by the camera rig and the CDM counter
 * without React re-renders). phase in [0, 1): 0.5 = scripted closest approach.
 */
export const storyState = {
  phase: 0.1,
  scripted: false,
  a: new Vector3(),
  b: new Vector3(),
  mid: new Vector3(),
  sep: 1,
  danger: 0,
}
/** Phase window the CDM counter maps onto: first message -> closest approach. */
export const APPROACH = { start: 0.38, end: 0.5 }

type Orbit = { radius: number; normal: Vector3; phase: number }

function orbitPoint(o: Orbit, angle: number, out: Vector3) {
  // rotate the crossing point about the orbit normal
  const q = new Quaternion().setFromAxisAngle(o.normal, angle)
  return out.copy(CROSSING).applyQuaternion(q).multiplyScalar(o.radius)
}

function makeTrail() {
  const g = new BufferGeometry()
  g.setAttribute('position', new BufferAttribute(new Float32Array(TRAIL_N * 3), 3))
  g.setAttribute('color', new BufferAttribute(new Float32Array(TRAIL_N * 3), 3))
  const m = new LineBasicMaterial({ vertexColors: true, blending: AdditiveBlending, transparent: true, depthWrite: false, toneMapped: false })
  return new Line(g, m)
}

export function StorySatellites() {
  const orbits = useMemo<Orbit[]>(() => {
    // two planes through the crossing point, ~46 degrees apart
    const up = new Vector3(0, 1, 0)
    const a = new Vector3().crossVectors(CROSSING, up).normalize()
    const b = a.clone().applyAxisAngle(CROSSING, (46 * Math.PI) / 180)
    return [
      { radius: 1.112, normal: a, phase: 0 },
      { radius: 1.114, normal: b, phase: 0.006 },
    ]
  }, [])

  const parts = useMemo(
    () =>
      orbits.map(() => {
        const dot = new Mesh(
          undefined,
          new MeshBasicMaterial({ color: COOL.clone(), toneMapped: false }),
        )
        return { dot, trail: makeTrail() }
      }),
    [orbits],
  )
  const tmp = useRef(new Vector3())
  const pos = useRef([storyState.a, storyState.b])

  // Chapter 2 ("Close approach"): replay the approach slowly from the first message
  useEffect(() => {
    let last = store.get().chapter
    let tween: gsap.core.Tween | null = null
    const unsub = store.subscribe(() => {
      const ch = store.get().chapter
      if (ch === last) return
      last = ch
      tween?.kill()
      if (ch === 1) {
        storyState.scripted = true
        tween = gsap.fromTo(
          storyState,
          { phase: APPROACH.start - 0.015 },
          { phase: APPROACH.end + 0.004, duration: 12, ease: 'sine.inOut', onComplete: () => void (storyState.scripted = false) },
        )
      } else {
        storyState.scripted = false
      }
    })
    return () => {
      unsub()
      tween?.kill()
    }
  }, [])

  useFrame(({ camera }) => {
    if (!storyState.scripted) storyState.phase = (storyState.phase + clock.delta / PERIOD) % 1
    // angle measured from the crossing point; 0 at the scripted closest approach
    const base = (storyState.phase - 0.5) * Math.PI * 2
    orbits.forEach((o, i) => orbitPoint(o, base + o.phase * Math.PI * 2, pos.current[i]))
    const sep = pos.current[0].distanceTo(pos.current[1])
    // danger glow ramps in only inside a small separation
    const danger = 1 - Math.min(Math.max((sep - 0.02) / 0.22, 0), 1)
    storyState.sep = sep
    storyState.danger = danger
    storyState.mid.addVectors(storyState.a, storyState.b).multiplyScalar(0.5)

    orbits.forEach((o, i) => {
      const { dot, trail } = parts[i]
      dot.position.copy(pos.current[i])
      // keep the marker a similar size on screen whatever the camera distance
      dot.scale.setScalar(Math.min(Math.max(camera.position.distanceTo(dot.position) / 2.6, 0.22), 1.4))
      const mat = dot.material as MeshBasicMaterial
      mat.color.copy(COOL).lerp(WARM, danger)
      const p = trail.geometry.getAttribute('position') as BufferAttribute
      const c = trail.geometry.getAttribute('color') as BufferAttribute
      for (let k = 0; k < TRAIL_N; k++) {
        const f = k / (TRAIL_N - 1) // 0 = head
        const ang = base + o.phase * Math.PI * 2 - f * (TRAIL_DEG * Math.PI) / 180
        orbitPoint(o, ang, tmp.current)
        p.setXYZ(k, tmp.current.x, tmp.current.y, tmp.current.z)
        const fade = Math.pow(1 - f, 2.2) * 0.9
        c.setXYZ(k, mat.color.r * fade * 0.45, mat.color.g * fade * 0.45, mat.color.b * fade * 0.45)
      }
      p.needsUpdate = c.needsUpdate = true
    })
  })

  return (
    <group>
      {parts.map(({ dot, trail }, i) => (
        <group key={i}>
          <primitive object={dot}>
            <sphereGeometry args={[0.0085, 12, 8]} />
          </primitive>
          <primitive object={trail} />
        </group>
      ))}
    </group>
  )
}

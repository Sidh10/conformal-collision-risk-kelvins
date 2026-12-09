import { useFrame, useThree } from '@react-three/fiber'
import gsap from 'gsap'
import { useEffect, useRef } from 'react'
import { PerspectiveCamera, Vector3 } from 'three'
import { sunFrameToWorld } from '../lib/frame'
import { CHAPTERS } from '../lib/chapters'
import { clock } from '../lib/clock'
import { useStore } from '../lib/store'
import { storyState } from './StorySatellites'

/** Moves the camera between per-chapter poses with a GSAP tween; slow idle drift on top. */
export function CameraRig() {
  const camera = useThree((s) => s.camera) as PerspectiveCamera
  const size = useThree((s) => s.size)
  const chapter = useStore((s) => s.chapter)
  const worldPose = (i: number) => {
    const p = CHAPTERS[i].pose
    const a = sunFrameToWorld(p.position)
    const b = sunFrameToWorld(p.target)
    return { px: a.x, py: a.y, pz: a.z, tx: b.x, ty: b.y, tz: b.z, fov: p.fov, offset: p.offset }
  }
  const pose = useRef(worldPose(0))
  const tmp = useRef(new Vector3())
  const pointer = useRef({ x: 0, y: 0 })
  // chapter 2 follows the story pair: w blends the static pose into a chase pose
  const follow = useRef({ w: 0, pos: new Vector3(), target: new Vector3(), primed: false, tmpA: new Vector3(), tmpB: new Vector3() })

  useEffect(() => {
    const tween = gsap.to(pose.current, {
      ...worldPose(chapter),
      duration: 2.4,
      ease: 'power3.inOut',
      overwrite: 'auto',
    })
    const ftween = gsap.to(follow.current, { w: chapter === 1 ? 1 : 0, duration: 2.4, ease: 'power3.inOut', overwrite: 'auto' })
    return () => {
      tween.kill()
      ftween.kill()
    }
  }, [chapter])

  useEffect(() => {
    const onMove = (e: PointerEvent) => {
      pointer.current.x = (e.clientX / window.innerWidth) * 2 - 1
      pointer.current.y = (e.clientY / window.innerHeight) * 2 - 1
    }
    window.addEventListener('pointermove', onMove, { passive: true })
    return () => window.removeEventListener('pointermove', onMove)
  }, [])

  const smooth = useRef({ x: 0, y: 0 })
  useFrame(() => {
    const q = pose.current
    const s = smooth.current
    s.x += (pointer.current.x - s.x) * 0.03
    s.y += (pointer.current.y - s.y) * 0.03
    const t = clock.elapsed
    // narrow screens: pull back so the globe still fits
    const narrow = size.width / size.height < 1
    const aspectPull = narrow ? 1.6 : 1
    // drift and pointer parallax, applied in the camera's own right/up directions
    const v = tmp.current.set(q.px - q.tx, q.py - q.ty, q.pz - q.tz)
    let tx = q.tx, ty = q.ty, tz = q.tz
    camera.position.set(q.tx + v.x * aspectPull, q.ty + v.y * aspectPull, q.tz + v.z * aspectPull)

    // chase pose: above and beside the pair, looking slightly down onto them
    const f = follow.current
    if (f.w > 1e-3) {
      const dir = f.tmpA.copy(storyState.mid).normalize()
      const side = f.tmpB.crossVectors(dir, camera.up).normalize()
      const wantPos = tmp.current.copy(storyState.mid).addScaledVector(dir, 0.24 * aspectPull).addScaledVector(side, -0.85 * aspectPull)
      const k = f.primed ? 1 - Math.exp(-clock.delta * 2.5) : 1
      f.pos.lerp(wantPos, k)
      f.target.lerp(dir.multiplyScalar(storyState.mid.length() * 0.93), k)
      f.primed = true
      camera.position.lerp(f.pos, f.w)
      tx += (f.target.x - tx) * f.w
      ty += (f.target.y - ty) * f.w
      tz += (f.target.z - tz) * f.w
    } else {
      f.primed = false
    }

    camera.lookAt(tx, ty, tz)
    camera.translateX(Math.sin(t * 0.07) * 0.05 * (1 - f.w) + s.x * 0.07)
    camera.translateY(Math.sin(t * 0.05) * 0.035 * (1 - f.w) - s.y * 0.05)
    camera.lookAt(tx, ty, tz)
    const offset = narrow ? 0 : q.offset + (-6.5 - q.offset) * follow.current.w
    if (Math.abs(camera.fov - q.fov) > 1e-3 || Math.abs(camera.filmOffset - offset) > 1e-3) {
      camera.fov = q.fov
      camera.filmOffset = offset
      camera.updateProjectionMatrix()
    }
  })
  return null
}

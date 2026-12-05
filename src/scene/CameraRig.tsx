import { useFrame, useThree } from '@react-three/fiber'
import gsap from 'gsap'
import { useEffect, useRef } from 'react'
import { PerspectiveCamera, Vector3 } from 'three'
import { sunFrameToWorld } from '../lib/frame'
import { CHAPTERS } from '../lib/chapters'
import { clock } from '../lib/clock'
import { useStore } from '../lib/store'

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

  useEffect(() => {
    const tween = gsap.to(pose.current, {
      ...worldPose(chapter),
      duration: 2.4,
      ease: 'power3.inOut',
      overwrite: 'auto',
    })
    return () => {
      tween.kill()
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
    camera.position.set(q.tx + v.x * aspectPull, q.ty + v.y * aspectPull, q.tz + v.z * aspectPull)
    camera.lookAt(q.tx, q.ty, q.tz)
    camera.translateX(Math.sin(t * 0.07) * 0.05 + s.x * 0.07)
    camera.translateY(Math.sin(t * 0.05) * 0.035 - s.y * 0.05)
    camera.lookAt(q.tx, q.ty, q.tz)
    const offset = narrow ? 0 : q.offset
    if (Math.abs(camera.fov - q.fov) > 1e-3 || Math.abs(camera.filmOffset - offset) > 1e-3) {
      camera.fov = q.fov
      camera.filmOffset = offset
      camera.updateProjectionMatrix()
    }
  })
  return null
}

import { useFrame, useThree } from '@react-three/fiber'
import { useEffect, useMemo, useRef } from 'react'
import { AdditiveBlending, BufferAttribute, BufferGeometry, ShaderMaterial } from 'three'
import { TIME_SCALE, clock } from '../lib/clock'
import { store } from '../lib/store'
import { sunDir } from './Earth'

const base = import.meta.env.BASE_URL
const STEP_MS = TIME_SCALE * 1000 // one SGP4 snapshot per real second

const vert = /* glsl */ `
  attribute vec3 positionNext;
  uniform float uMix;
  uniform float uSize;
  uniform float uPixelRatio;
  uniform vec3 sunDir;
  varying float vLight;
  void main() {
    vec3 p = mix(position, positionNext, uMix);
    // cylindrical Earth shadow: satellites behind the Earth relative to the Sun are dim
    float along = dot(p, sunDir);
    float off = length(p - along * sunDir);
    float shadow = (along < 0.0 && off < 1.0) ? 1.0 : 0.0;
    vLight = mix(1.0, 0.22, shadow);
    // parked (failed) entries sit at the origin: make them vanish
    float alive = step(0.5, length(p));
    vec4 mv = modelViewMatrix * vec4(p, 1.0);
    gl_Position = projectionMatrix * mv;
    gl_PointSize = alive * uSize * uPixelRatio * clamp(4.0 / -mv.z, 0.35, 2.2);
  }
`

const frag = /* glsl */ `
  uniform vec3 uColor;
  varying float vLight;
  void main() {
    float d = length(gl_PointCoord - 0.5);
    float core = smoothstep(0.5, 0.0, d);
    float a = core * core;
    gl_FragColor = vec4(uColor * a * vLight, 1.0);
  }
`

export function Satellites({ lowPower }: { lowPower: boolean }) {
  const dpr = useThree((s) => s.viewport.dpr)
  const geomRef = useRef<BufferGeometry>(null)
  const st = useRef({
    count: 0,
    tA: 0,
    tB: 0,
    next: null as null | { t: number; buf: Float32Array },
    pending: false,
    seq: 0,
  })

  const material = useMemo(
    () =>
      new ShaderMaterial({
        vertexShader: vert,
        fragmentShader: frag,
        uniforms: {
          uMix: { value: 0 },
          uSize: { value: 2.4 },
          uPixelRatio: { value: 1 },
          uColor: { value: [0.62, 0.8, 1.0] },
          sunDir: { value: sunDir },
        },
        blending: AdditiveBlending,
        depthWrite: false,
        transparent: true,
      }),
    [],
  )

  const workerRef = useRef<Worker | null>(null)

  useEffect(() => {
    // created here (not in useMemo) so StrictMode's double effect gets a live worker
    const worker = new Worker(new URL('./satWorker.ts', import.meta.url), { type: 'module' })
    workerRef.current = worker
    const s = st.current
    s.count = 0
    s.next = null
    const request = (t: number) => {
      s.pending = true
      worker.postMessage({ type: 'step', t, seq: ++s.seq })
    }
    let initialised = 0
    worker.onmessage = (e: MessageEvent) => {
      const m = e.data
      const g = geomRef.current
      if (!g) return
      if (m.type === 'ready') {
        s.count = m.count
        g.setAttribute('position', new BufferAttribute(new Float32Array(m.count * 3), 3))
        g.setAttribute('positionNext', new BufferAttribute(new Float32Array(m.count * 3), 3))
        store.set({ satCount: m.count })
        const t0 = Math.floor(clock.simMs / STEP_MS) * STEP_MS
        s.tA = t0
        s.tB = t0 + STEP_MS
        initialised = 0
        request(t0)
        return
      }
      if (m.type === 'pos') {
        s.pending = false
        if (initialised === 0) {
          ;(g.getAttribute('position') as BufferAttribute).set(m.buf)
          g.getAttribute('position').needsUpdate = true
          initialised = 1
          request(s.tB)
          return
        }
        if (initialised === 1) {
          ;(g.getAttribute('positionNext') as BufferAttribute).set(m.buf)
          g.getAttribute('positionNext').needsUpdate = true
          initialised = 2
          request(s.tB + STEP_MS)
          return
        }
        s.next = { t: m.t, buf: m.buf }
      }
    }
    fetch(`${base}data/tle_sample_5000.tle`)
      .then((r) => r.text())
      .then((text) => worker.postMessage({ type: 'init', text }))
    return () => {
      worker.terminate()
      workerRef.current = null
    }
  }, [])

  useFrame(() => {
    const s = st.current
    const g = geomRef.current
    if (!g || s.count === 0) return
    // shift the window when the sim clock passes the newer snapshot
    if (clock.simMs >= s.tB && s.next) {
      const a = g.getAttribute('position') as BufferAttribute
      const b = g.getAttribute('positionNext') as BufferAttribute
      a.set(b.array as Float32Array)
      b.set(s.next.buf)
      a.needsUpdate = b.needsUpdate = true
      s.tA = s.tB
      s.tB = s.next.t
      s.next = null
      if (!s.pending && workerRef.current) {
        s.pending = true
        workerRef.current.postMessage({ type: 'step', t: s.tB + STEP_MS, seq: ++s.seq })
      }
    }
    const mix = (clock.simMs - s.tA) / (s.tB - s.tA)
    material.uniforms.uMix.value = Math.min(Math.max(mix, 0), 1)
    material.uniforms.uPixelRatio.value = dpr
    g.setDrawRange(0, lowPower ? Math.floor(s.count / 2) : s.count)
  })

  return (
    <points frustumCulled={false} material={material}>
      <bufferGeometry ref={geomRef} />
    </points>
  )
}

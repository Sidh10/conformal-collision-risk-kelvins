import { useMemo } from 'react'
import { AdditiveBlending, BufferAttribute, BufferGeometry, ShaderMaterial } from 'three'

/** Deterministic star field: points on a far sphere, varied size and colour temperature. */
export function Stars({ count = 7000 }: { count?: number }) {
  const geometry = useMemo(() => {
    let seed = 1234567
    const rnd = () => ((seed = (seed * 16807) % 2147483647) - 1) / 2147483646
    const pos = new Float32Array(count * 3)
    const col = new Float32Array(count * 3)
    const size = new Float32Array(count)
    for (let i = 0; i < count; i++) {
      const u = rnd() * 2 - 1
      const t = rnd() * Math.PI * 2
      const s = Math.sqrt(1 - u * u)
      const r = 90
      pos.set([r * s * Math.cos(t), r * u, r * s * Math.sin(t)], i * 3)
      // magnitude-like distribution: many faint, few bright
      const m = Math.pow(rnd(), 6)
      size[i] = 0.6 + m * 3.2
      const temp = rnd()
      const c = temp < 0.15 ? [1.0, 0.82, 0.68] : temp < 0.4 ? [0.78, 0.86, 1.0] : [0.93, 0.93, 0.96]
      const b = 0.25 + 0.75 * m
      col.set([c[0] * b, c[1] * b, c[2] * b], i * 3)
    }
    const g = new BufferGeometry()
    g.setAttribute('position', new BufferAttribute(pos, 3))
    g.setAttribute('color', new BufferAttribute(col, 3))
    g.setAttribute('size', new BufferAttribute(size, 1))
    return g
  }, [count])

  const material = useMemo(
    () =>
      new ShaderMaterial({
        vertexShader: /* glsl */ `
          attribute float size;
          attribute vec3 color;
          varying vec3 vColor;
          void main() {
            vColor = color;
            vec4 mv = modelViewMatrix * vec4(position, 1.0);
            gl_Position = projectionMatrix * mv;
            gl_PointSize = size;
          }
        `,
        fragmentShader: /* glsl */ `
          varying vec3 vColor;
          void main() {
            float d = length(gl_PointCoord - 0.5);
            float a = smoothstep(0.5, 0.0, d);
            gl_FragColor = vec4(vColor * a, 1.0);
          }
        `,
        blending: AdditiveBlending,
        depthWrite: false,
        transparent: true,
      }),
    [],
  )

  return <points geometry={geometry} material={material} frustumCulled={false} renderOrder={-1} />
}

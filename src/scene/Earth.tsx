import { useTexture } from '@react-three/drei'
import { useFrame } from '@react-three/fiber'
import { useMemo, useRef } from 'react'
import { AdditiveBlending, BackSide, Group, LinearSRGBColorSpace, SRGBColorSpace, ShaderMaterial, Vector3 } from 'three'
import { clock } from '../lib/clock'
import { earthRotation, sunDirection } from '../lib/astro'

const base = import.meta.env.BASE_URL

/** Sun direction shared with other scene parts (satellite shadowing). */
export const sunDir = new Vector3(1, 0, 0)

const earthVert = /* glsl */ `
  varying vec2 vUv;
  varying vec3 vNormalW;
  varying vec3 vPosW;
  void main() {
    vUv = uv;
    vNormalW = normalize(mat3(modelMatrix) * normal);
    vec4 w = modelMatrix * vec4(position, 1.0);
    vPosW = w.xyz;
    gl_Position = projectionMatrix * viewMatrix * w;
  }
`

const earthFrag = /* glsl */ `
  uniform sampler2D dayMap;
  uniform sampler2D nightMap;
  uniform sampler2D waterMap;
  uniform vec3 sunDir;
  uniform float nightGain;
  varying vec2 vUv;
  varying vec3 vNormalW;
  varying vec3 vPosW;

  void main() {
    vec3 N = normalize(vNormalW);
    vec3 V = normalize(cameraPosition - vPosW);
    float ndl = dot(N, sunDir);
    float dayAmt = smoothstep(-0.10, 0.28, ndl);

    vec3 day = texture2D(dayMap, vUv).rgb;
    vec3 lights = texture2D(nightMap, vUv).rgb;
    float water = texture2D(waterMap, vUv).r;

    // lit hemisphere: soft wrap lighting, darker oceans
    vec3 dayCol = day * (0.03 + 1.15 * max(ndl, 0.0));
    dayCol *= mix(1.0, 0.78, water);

    // sun glint on water only
    vec3 H = normalize(sunDir + V);
    // tight and faint: a broad glint blooms into a smudge on screen
    float spec = pow(max(dot(N, H), 0.0), 900.0) * water * dayAmt;
    dayCol += vec3(0.85, 0.92, 1.0) * spec * 0.07;

    // city lights: pale sodium white, only on the night side
    float l = max(max(lights.r, lights.g), lights.b);
    vec3 city = pow(lights, vec3(1.45)) * vec3(1.0, 0.86, 0.66) * nightGain;
    city *= smoothstep(0.06, 0.5, l);
    vec3 nightCol = city + day * 0.012;

    vec3 col = mix(nightCol, dayCol, dayAmt);

    // atmosphere seen through the limb (cool), stronger on the day side
    float fres = pow(1.0 - max(dot(N, V), 0.0), 3.2);
    col += vec3(0.26, 0.5, 1.0) * fres * (0.04 + 0.42 * smoothstep(-0.25, 0.5, ndl));

    gl_FragColor = vec4(col, 1.0);
    #include <tonemapping_fragment>
    #include <colorspace_fragment>
  }
`

const atmoVert = /* glsl */ `
  varying vec3 vNormalW;
  varying vec3 vPosW;
  void main() {
    vNormalW = normalize(mat3(modelMatrix) * normal);
    vec4 w = modelMatrix * vec4(position, 1.0);
    vPosW = w.xyz;
    gl_Position = projectionMatrix * viewMatrix * w;
  }
`

const atmoFrag = /* glsl */ `
  uniform vec3 sunDir;
  varying vec3 vNormalW;
  varying vec3 vPosW;
  void main() {
    vec3 N = normalize(vNormalW);
    vec3 V = normalize(cameraPosition - vPosW);
    // back faces: N points away from the viewer at the limb
    float rim = clamp(dot(N, V) + 0.42, 0.0, 1.0);
    float glow = pow(rim, 5.0) * 3.0;
    float lit = smoothstep(-0.35, 0.45, dot(N, sunDir));
    vec3 c = vec3(0.32, 0.58, 1.0) * glow * (0.12 + 0.95 * lit);
    gl_FragColor = vec4(c, 1.0);
  }
`

export function Earth({ lowPower }: { lowPower: boolean }) {
  const group = useRef<Group>(null)
  const [day, night, water] = useTexture([
    `${base}textures/earth_day_4096.jpg`,
    `${base}textures/earth_night_4096.jpg`,
    `${base}textures/earth_water_2048.png`,
  ])
  day.colorSpace = SRGBColorSpace
  night.colorSpace = SRGBColorSpace
  water.colorSpace = LinearSRGBColorSpace
  day.anisotropy = night.anisotropy = 8

  const earthMat = useMemo(
    () =>
      new ShaderMaterial({
        vertexShader: earthVert,
        fragmentShader: earthFrag,
        uniforms: {
          dayMap: { value: day },
          nightMap: { value: night },
          waterMap: { value: water },
          sunDir: { value: sunDir },
          nightGain: { value: 1.3 },
        },
      }),
    [day, night, water],
  )

  const atmoMat = useMemo(
    () =>
      new ShaderMaterial({
        vertexShader: atmoVert,
        fragmentShader: atmoFrag,
        uniforms: { sunDir: { value: sunDir } },
        side: BackSide,
        blending: AdditiveBlending,
        transparent: true,
        depthWrite: false,
      }),
    [],
  )

  useFrame(() => {
    const date = new Date(clock.simMs)
    sunDirection(date, sunDir)
    if (group.current) group.current.rotation.y = earthRotation(date)
  })

  const seg = lowPower ? 96 : 160
  return (
    <>
      <group ref={group}>
        <mesh material={earthMat}>
          <sphereGeometry args={[1, seg, seg / 2]} />
        </mesh>
      </group>
      <mesh material={atmoMat} scale={1.055}>
        <sphereGeometry args={[1, 96, 48]} />
      </mesh>
    </>
  )
}

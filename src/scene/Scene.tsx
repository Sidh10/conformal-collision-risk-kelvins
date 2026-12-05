import { Canvas } from '@react-three/fiber'
import { Bloom, EffectComposer, ToneMapping } from '@react-three/postprocessing'
import { ToneMappingMode } from 'postprocessing'
import { Suspense } from 'react'
import { useStore } from '../lib/store'
import { CameraRig } from './CameraRig'
import { Earth } from './Earth'
import { FrameDriver } from './FrameDriver'
import { Satellites } from './Satellites'
import { Stars } from './Stars'
import { StorySatellites } from './StorySatellites'

// diagnostics: ?off=earth,sats,story,stars,post turns parts of the scene off
const PARAMS = new URLSearchParams(window.location.search)
const OFF = new Set((PARAMS.get('off') ?? '').split(','))
// MSAA samples for the post-processing buffer (diagnostic override: ?ms=4)
const MSAA = Number(PARAMS.get('ms') ?? 0)

export function Scene() {
  const lowPower = useStore((s) => s.lowPower)
  return (
    <Canvas
      className="scene"
      frameloop="never"
      dpr={lowPower ? 1 : [1, 1.75]}
      gl={{ antialias: false, powerPreference: 'high-performance', alpha: false }}
      camera={{ fov: 38, near: 0.01, far: 400, position: [0.6, 0.9, 4.6] }}
    >
      <color attach="background" args={['#030407']} />
      <FrameDriver />
      <CameraRig />
      {!OFF.has('stars') && <Stars count={lowPower ? 3500 : 7000} />}
      {!OFF.has('earth') && (
        <Suspense fallback={null}>
          <Earth lowPower={lowPower} />
        </Suspense>
      )}
      {!OFF.has('sats') && <Satellites lowPower={lowPower} />}
      {!OFF.has('story') && <StorySatellites />}
      {!OFF.has('post') && (
      <EffectComposer multisampling={lowPower ? 0 : MSAA} enableNormalPass={false}>
        {lowPower ? (
          <ToneMapping mode={ToneMappingMode.ACES_FILMIC} />
        ) : (
          <>
            <Bloom mipmapBlur levels={5} resolutionScale={0.5} luminanceThreshold={0.62} luminanceSmoothing={0.2} intensity={0.85} radius={0.72} />
            <ToneMapping mode={ToneMappingMode.ACES_FILMIC} />
          </>
        )}
      </EffectComposer>
      )}
    </Canvas>
  )
}

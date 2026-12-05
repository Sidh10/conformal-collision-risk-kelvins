import { useThree } from '@react-three/fiber'
import gsap from 'gsap'
import { useEffect } from 'react'
import { clock, tickClock } from '../lib/clock'
import { store } from '../lib/store'

/**
 * The one frame loop. The Canvas runs with frameloop="never"; GSAP's ticker
 * (which also drives Lenis, added with priority in SmoothScroll) advances the
 * simulation clock and then renders the R3F frame. Also measures fps and
 * switches on low-power mode when the rate stays under 40.
 */
// ?noauto disables the automatic low-power switch (for measurements or a known-good machine)
const AUTO_LOW_POWER = !new URLSearchParams(window.location.search).has('noauto')

export function FrameDriver() {
  const advance = useThree((s) => s.advance)
  const gl = useThree((s) => s.gl)

  // diagnostics hook: lets a test harness time full frames (render + post) without vsync
  useEffect(() => {
    ;(window as unknown as { __showcase?: unknown }).__showcase = { advance, gl, store, gsap, clock }
  }, [advance, gl])

  useEffect(() => {
    let frames = 0
    let windowStart = performance.now()
    let slowWindows = 0
    const startedAt = performance.now()

    const onTick = (time: number, deltaMs: number) => {
      tickClock(deltaMs / 1000)
      advance(time * 1000)

      frames++
      const now = performance.now()
      if (now - windowStart >= 1000) {
        const fps = (frames * 1000) / (now - windowStart)
        frames = 0
        windowStart = now
        store.set({ fps: Math.round(fps) })
        // auto low-power: 3 slow seconds in a row, after a 5 s warm-up, only when the tab is visible
        const s = store.get()
        if (AUTO_LOW_POWER && !s.lowPower && document.visibilityState === 'visible' && now - startedAt > 5000) {
          slowWindows = fps < 40 ? slowWindows + 1 : 0
          if (slowWindows >= 3) store.set({ lowPower: true, lowPowerReason: 'auto' })
        } else {
          slowWindows = 0
        }
      }
    }
    gsap.ticker.add(onTick)
    return () => gsap.ticker.remove(onTick)
  }, [advance])

  return null
}

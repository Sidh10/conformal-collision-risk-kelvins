import { useLenis } from 'lenis/react'
import { useEffect } from 'react'
import { store } from '../lib/store'

/**
 * Presenter mode. Right / PageDown = next step, Left / PageUp = previous,
 * 1-6 jump to a chapter, L toggles low-power mode. The camera move follows the
 * chapter change (CameraRig); the page scrolls there at a fixed pace.
 */
export function usePresenterKeys() {
  const lenis = useLenis()

  useEffect(() => {
    if (!lenis) return
    let releaseTimer = 0
    const sections = () => Array.from(document.querySelectorAll<HTMLElement>('.chapter'))

    const goToStep = (i: number) => {
      const all = sections()
      const idx = Math.max(0, Math.min(all.length - 1, i))
      const el = all[idx]
      if (!el) return
      window.clearTimeout(releaseTimer)
      store.set({ presenting: true, step: idx, chapter: Number(el.dataset.chapter) })
      lenis.scrollTo(el, {
        duration: 2.2,
        easing: (t) => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2),
        lock: true,
        force: true,
        onComplete: () => {
          releaseTimer = window.setTimeout(() => store.set({ presenting: false }), 60)
        },
      })
    }
    const goToChapter = (c: number) => {
      const idx = sections().findIndex((s) => Number(s.dataset.chapter) === c)
      if (idx >= 0) goToStep(idx)
    }

    const onKey = (e: KeyboardEvent) => {
      if (e.metaKey || e.ctrlKey || e.altKey) return
      const t = e.target as HTMLElement | null
      if (t && (t.tagName === 'INPUT' || t.tagName === 'TEXTAREA' || t.isContentEditable)) {
        // range sliders keep their own arrow keys; Page keys still navigate
        if (!(e.key === 'PageDown' || e.key === 'PageUp')) return
      }
      const cur = store.get().step
      switch (e.key) {
        case 'ArrowRight':
        case 'PageDown':
          e.preventDefault()
          goToStep(cur + 1)
          return
        case 'ArrowLeft':
        case 'PageUp':
          e.preventDefault()
          goToStep(cur - 1)
          return
        case 'l':
        case 'L': {
          const lp = !store.get().lowPower
          store.set({ lowPower: lp, lowPowerReason: lp ? 'manual' : null })
          return
        }
      }
      const n = Number(e.key)
      if (Number.isInteger(n) && n >= 1 && n <= 6) {
        e.preventDefault()
        goToChapter(n - 1)
      }
    }
    window.addEventListener('keydown', onKey)
    ;(window as unknown as { __goToChapter?: (i: number) => void }).__goToChapter = goToChapter
    return () => {
      window.removeEventListener('keydown', onKey)
      window.clearTimeout(releaseTimer)
    }
  }, [lenis])
}

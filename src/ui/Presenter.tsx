import { useLenis } from 'lenis/react'
import { useEffect } from 'react'
import { CHAPTERS } from '../lib/chapters'
import { store } from '../lib/store'

/**
 * Presenter mode. Right / PageDown = next chapter, Left / PageUp = previous,
 * 1-6 jump, L toggles low-power mode. The camera move is triggered by the
 * chapter change (CameraRig); the page scrolls there at a fixed pace.
 */
export function usePresenterKeys() {
  const lenis = useLenis()

  useEffect(() => {
    if (!lenis) return
    let releaseTimer = 0

    const goTo = (i: number) => {
      const idx = Math.max(0, Math.min(CHAPTERS.length - 1, i))
      const el = document.getElementById(CHAPTERS[idx].id)
      if (!el) return
      window.clearTimeout(releaseTimer)
      store.set({ presenting: true, chapter: idx })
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

    const onKey = (e: KeyboardEvent) => {
      if (e.metaKey || e.ctrlKey || e.altKey) return
      const t = e.target as HTMLElement | null
      if (t && (t.tagName === 'INPUT' || t.tagName === 'TEXTAREA' || t.isContentEditable)) return
      const cur = store.get().chapter
      switch (e.key) {
        case 'ArrowRight':
        case 'PageDown':
          e.preventDefault()
          goTo(cur + 1)
          return
        case 'ArrowLeft':
        case 'PageUp':
          e.preventDefault()
          goTo(cur - 1)
          return
        case 'l':
        case 'L': {
          const lp = !store.get().lowPower
          store.set({ lowPower: lp, lowPowerReason: lp ? 'manual' : null })
          return
        }
      }
      const n = Number(e.key)
      if (Number.isInteger(n) && n >= 1 && n <= CHAPTERS.length) {
        e.preventDefault()
        goTo(n - 1)
      }
    }
    window.addEventListener('keydown', onKey)
    ;(window as unknown as { __goToChapter?: (i: number) => void }).__goToChapter = goTo
    return () => {
      window.removeEventListener('keydown', onKey)
      window.clearTimeout(releaseTimer)
    }
  }, [lenis])
}

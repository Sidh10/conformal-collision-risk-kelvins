import { useSyncExternalStore } from 'react'

/** Tiny global store (no extra dependency). Mutate only through `set`. */
export type AppState = {
  chapter: number // 0-based active chapter (camera pose)
  step: number // 0-based active section (presenter step)
  lowPower: boolean
  lowPowerReason: 'manual' | 'auto' | 'device' | null
  fps: number
  satCount: number
  presenting: boolean // true while a presenter-mode jump is animating
}

const isTouchPhone =
  typeof window !== 'undefined' && window.matchMedia?.('(pointer: coarse)').matches && Math.min(window.innerWidth, window.innerHeight) < 700

let state: AppState = {
  chapter: 0,
  step: 0,
  lowPower: !!isTouchPhone,
  lowPowerReason: isTouchPhone ? 'device' : null,
  fps: 0,
  satCount: 0,
  presenting: false,
}
const listeners = new Set<() => void>()

export const store = {
  get: () => state,
  set(patch: Partial<AppState>) {
    let changed = false
    for (const k in patch) {
      const key = k as keyof AppState
      if (state[key] !== patch[key]) changed = true
    }
    if (!changed) return
    state = { ...state, ...patch }
    listeners.forEach((l) => l())
  },
  subscribe(l: () => void) {
    listeners.add(l)
    return () => listeners.delete(l)
  },
}

export function useStore<T>(selector: (s: AppState) => T): T {
  return useSyncExternalStore(store.subscribe, () => selector(state), () => selector(state))
}

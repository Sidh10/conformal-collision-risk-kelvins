import type { ReactNode } from 'react'

/** File name only, for the tooltip. */
export function shortSource(src: string) {
  const s = src.replace(/\s*\(.*\)$/, '')
  return s.split('/').pop() ?? s
}

/**
 * A number on screen. It always carries its source file: shown as a small
 * tooltip on hover or keyboard focus. `children` is the formatted text.
 */
export function Num({ source, children, className = '' }: { source: string | null | undefined; children: ReactNode; className?: string }) {
  if (!source) return <span className={`num num-missing ${className}`}>n/a</span>
  return (
    <span className={`num ${className}`} tabIndex={0} data-src={shortSource(source)} aria-description={`source: ${shortSource(source)}`}>
      {children}
    </span>
  )
}

// ---------------------------------------------------------------- formatters
export const fmt = {
  int: (v: number) => Math.round(v).toLocaleString('en-US'),
  pct: (v: number, d = 1) => `${(v * 100).toFixed(d)}%`,
  dec: (v: number, d = 2) => v.toFixed(d),
  log: (v: number, d = 1) => (v < 0 ? `−${Math.abs(v).toFixed(d)}` : v.toFixed(d)),
  /** p-values like 5.6e-45 as 5.6 × 10^-45 */
  sci: (v: number) => {
    if (v === 0) return '0'
    const e = Math.floor(Math.log10(Math.abs(v)))
    const m = v / Math.pow(10, e)
    return `${m.toFixed(1)} × 10${toSup(e)}`
  },
}

const SUP: Record<string, string> = { '-': '⁻', '0': '⁰', '1': '¹', '2': '²', '3': '³', '4': '⁴', '5': '⁵', '6': '⁶', '7': '⁷', '8': '⁸', '9': '⁹' }
function toSup(n: number) {
  return String(n)
    .split('')
    .map((c) => SUP[c] ?? c)
    .join('')
}

/** log10 probability -> "1 in 20 million" style, for plain-English captions. */
export function oneIn(log10p: number) {
  const n = Math.pow(10, -log10p)
  const units: [number, string][] = [
    [1e12, 'trillion'],
    [1e9, 'billion'],
    [1e6, 'million'],
    [1e3, 'thousand'],
  ]
  for (const [u, w] of units) {
    if (n >= u) {
      const x = n / u
      const r = x >= 10 ? Math.round(x) : Math.round(x * 10) / 10
      return `1 in ${r} ${w}`
    }
  }
  return `1 in ${Math.round(n)}`
}

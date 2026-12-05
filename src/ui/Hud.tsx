import { useEffect, useState } from 'react'
import { CHAPTERS } from '../lib/chapters'
import { TIME_SCALE, clock } from '../lib/clock'
import { useStore } from '../lib/store'

const base = import.meta.env.BASE_URL

type TleProvenance = { downloaded_utc: string; satellites_in_snapshot: number }

function fmtUtc(ms: number) {
  const d = new Date(ms)
  const p = (n: number) => String(n).padStart(2, '0')
  return `${d.getUTCFullYear()}-${p(d.getUTCMonth() + 1)}-${p(d.getUTCDate())} ${p(d.getUTCHours())}:${p(d.getUTCMinutes())}:${p(d.getUTCSeconds())}`
}

/** Fixed instrument readouts. Flat, sharp, mono; no glow outside the 3D scene. */
export function Hud() {
  const chapter = useStore((s) => s.chapter)
  const fps = useStore((s) => s.fps)
  const lowPower = useStore((s) => s.lowPower)
  const reason = useStore((s) => s.lowPowerReason)
  const satCount = useStore((s) => s.satCount)
  const [simText, setSimText] = useState(fmtUtc(clock.simMs))
  const [tle, setTle] = useState<TleProvenance | null>(null)

  useEffect(() => {
    const id = window.setInterval(() => setSimText(fmtUtc(clock.simMs)), 250)
    fetch(`${base}data/tle_provenance.json`)
      .then((r) => r.json())
      .then(setTle)
      .catch(() => setTle(null))
    return () => window.clearInterval(id)
  }, [])

  const shown = lowPower ? Math.floor(satCount / 2) : satCount
  const goTo = (i: number) => (window as unknown as { __goToChapter?: (i: number) => void }).__goToChapter?.(i)

  return (
    <div className="hud" aria-hidden={false}>
      <div className="hud-tl">
        <span className="hud-mark">EDI-1</span>
        <span className="hud-dim">conjunction risk, with honest intervals</span>
      </div>

      <nav className="hud-nav" aria-label="Chapters">
        <ol>
          {CHAPTERS.map((c, i) => (
            <li key={c.id}>
              <button className={i === chapter ? 'is-active' : ''} onClick={() => goTo(i)} aria-current={i === chapter ? 'step' : undefined}>
                <span className="num">{String(i + 1).padStart(2, '0')}</span>
                <span className="label">{c.title}</span>
              </button>
            </li>
          ))}
        </ol>
      </nav>

      <div className="hud-bl">
        <div>
          <span className="hud-dim">SIM UTC</span> <span className="mono">{simText}</span>{' '}
          <span className="hud-dim">×{TIME_SCALE}</span>
        </div>
        <div>
          <span className="hud-dim">ORBITS</span>{' '}
          <span className="mono">{shown.toLocaleString('en-US')}</span>
          {tle && (
            <>
              <span className="hud-dim"> of </span>
              <span className="mono">{tle.satellites_in_snapshot.toLocaleString('en-US')}</span>
              <span className="hud-dim"> active objects, CelesTrak TLE {tle.downloaded_utc.slice(0, 10)}, SGP4</span>
            </>
          )}
        </div>
        <div className="hud-dim">Highlighted pair: scripted illustration, not real objects</div>
      </div>

      <div className="hud-br">
        <div className="hud-dim">
          <kbd>→</kbd> next <kbd>←</kbd> back <kbd>1</kbd>–<kbd>6</kbd> chapter <kbd>L</kbd> low power
        </div>
        <div>
          <span className="mono">{fps || '--'}</span> <span className="hud-dim">fps</span>
          {lowPower && <span className="hud-flag"> low power{reason === 'auto' ? ' (auto)' : reason === 'device' ? ' (phone)' : ''}</span>}
        </div>
      </div>
    </div>
  )
}

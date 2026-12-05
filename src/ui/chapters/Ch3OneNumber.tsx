import { useGSAP } from '@gsap/react'
import gsap from 'gsap'
import { useMemo, useRef } from 'react'
import { coverageRow, rowsOf, sc, type ShowcaseData } from '../../lib/data'
import { Num, fmt, oneIn } from '../Num'

type EventRow = { i: number; risk_last: number; cqr_width: number; split_width: number; is_high_risk: boolean }

const W = 560
const H = 150
const PAD_L = 8
const PAD_R = 8

/**
 * One real test event. The point forecast is persistence (the last reported
 * risk, which is persistence's prediction by definition). Its 90% interval is
 * persistence + weighted conformal; split-conformal intervals with absolute
 * residual scores are symmetric about the point, drawn at the saved median width.
 */
export function Ch3OneNumber({ d, active }: { d: ShowcaseData; active: boolean }) {
  const root = useRef<SVGSVGElement>(null)
  const thr = sc(d.definitions.high_risk_threshold_log10)
  const floor = sc(d.definitions.floor_sentinel_log10)
  const evSrc = d.per_event.interval_width_sample?.source
  // deterministic pick: a high-risk event whose last risk sits below the line, closest to 1.5 log-units under it
  const ev = useMemo(() => {
    const rows = rowsOf<EventRow>(d.per_event.interval_width_sample)
    if (!thr) return null
    const cands = rows.filter((r) => r.is_high_risk && r.risk_last < thr.value - 0.5 && r.risk_last > thr.value - 6)
    cands.sort((a, b) => Math.abs(a.risk_last - (thr.value - 1.5)) - Math.abs(b.risk_last - (thr.value - 1.5)) || a.i - b.i)
    return cands[0] ?? null
  }, [d, thr])
  const width = coverageRow(d, 'persistence', 'E11_weighted_rule', 0.9)

  const lo = floor?.value ?? -30
  const hi = 0
  const x = (v: number) => PAD_L + ((Math.min(Math.max(v, lo), hi) - lo) / (hi - lo)) * (W - PAD_L - PAD_R)

  useGSAP(
    () => {
      if (!active || !ev) return
      const tl = gsap.timeline({ defaults: { ease: 'expo.out' } })
      tl.fromTo('.ev-point', { scale: 0, transformOrigin: '50% 50%' }, { scale: 1, duration: 0.6 }, 0.3)
        .fromTo('.ev-point-label', { autoAlpha: 0, y: 6 }, { autoAlpha: 1, y: 0, duration: 0.6 }, 0.5)
        .fromTo('.ev-band', { scaleX: 0, transformOrigin: `${x(ev.risk_last)}px 50%` }, { scaleX: 1, duration: 1.6, ease: 'expo.inOut' }, 1.6)
        .fromTo('.ev-band-label', { autoAlpha: 0 }, { autoAlpha: 1, duration: 0.6 }, 2.6)
        .fromTo('.ev-outcome', { autoAlpha: 0 }, { autoAlpha: 1, duration: 0.8 }, 3.4)
      return () => tl.kill()
    },
    { scope: root, dependencies: [active, ev], revertOnUpdate: true },
  )

  if (!ev || !thr || !width?.median_width) return <p className="lede">Event data unavailable.</p>
  const half = width.median_width / 2
  const bandLo = ev.risk_last - half
  const bandHi = ev.risk_last + half
  const covSrc = d.coverage.source
  const ticks = [lo, -20, -10, thr.value, hi]

  return (
    <>
      <p className="lede">
        For this test event the forecast is{' '}
        <Num source={evSrc}>{fmt.log(ev.risk_last)}</Num> on a log scale, about {oneIn(ev.risk_last)}, below the alert line at{' '}
        <Num source={thr.source}>{fmt.log(thr.value, 0)}</Num>. A typical 90% interval centred on it stretches well past that line, and the event did turn out high-risk.
      </p>

      <figure className="instrument">
        <svg ref={root} viewBox={`0 0 ${W} ${H}`} className="chart" role="img" aria-label="Point forecast and a typical 90% interval width centred on it, on a log10 risk axis">
          {/* outcome region: at or above the alert line */}
          <g className="ev-outcome">
            <rect x={x(thr.value)} y={34} width={x(hi) - x(thr.value)} height={52} className="fill-warm-faint" />
            <text x={x(hi) - 2} y={28} textAnchor="end" className="t-warm">
              outcome: high-risk
            </text>
          </g>
          {/* interval band */}
          <rect className="ev-band fill-cool-band" x={x(bandLo)} y={52} width={x(bandHi) - x(bandLo)} height={16} />
          {bandHi > hi && <text className="ev-band-label t-dim" x={x(hi) - 2} y={80} textAnchor="end">axis ends at probability 1 →</text>}
          <text className="ev-band-label t-cool" x={x(bandLo) + 2} y={46}>
            typical 90% interval width
          </text>
          {/* alert line */}
          <line x1={x(thr.value)} x2={x(thr.value)} y1={20} y2={96} className="stroke-warm" />
          {/* point */}
          <circle className="ev-point" cx={x(ev.risk_last)} cy={60} r={5} />
          <text className="ev-point-label t-ink" x={x(ev.risk_last)} y={112} textAnchor="middle">
            forecast
          </text>
          {/* axis */}
          <line x1={PAD_L} x2={W - PAD_R} y1={124} y2={124} className="axis" />
          {ticks.map((t) => (
            <g key={t}>
              <line x1={x(t)} x2={x(t)} y1={124} y2={129} className="axis" />
              <text x={x(t)} y={142} textAnchor="middle" className="t-dim">
                {fmt.log(t, 0)}
              </text>
            </g>
          ))}
        </svg>
        <figcaption>
          Typical 90% interval width (median across test events), centred on this forecast:{' '}
          <Num source={covSrc}>{fmt.dec(width.median_width, 1)}</Num> log units, weighted conformal. This event's own interval was not saved. Forecast: persistence
          (the last reported risk). Axis: log₁₀ collision probability.
        </figcaption>
      </figure>
    </>
  )
}

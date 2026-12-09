import { useMemo, useState } from 'react'
import { LEARNERS, rowsOf, sc, type ShowcaseData } from '../../lib/data'
import { Num, fmt } from '../Num'

type Curve = { method: string; learner: string; K: number; missed_high_risk: number; unnecessary_maneuvers: number }
type Matched = { method: string; learner: string; K: number; missed_high_risk: number; lo: number; hi: number }
type Sweep = { arm: string; population: string; method: string; learner: string; nominal: number; scale: number; coverage: number }

const K_MAX = 600
const STYLE: Record<string, string> = { persistence: 'ln-1', GBM: 'ln-2', GRU: 'ln-3', 'MC-dropout': 'ln-4' }

export function Ch6Decide({ d }: { d: ShowcaseData }) {
  const curves = useMemo(() => rowsOf<Curve>(d.decision_cost.tradeoff_curves).filter((r) => r.method === 'point' && r.K <= K_MAX), [d])
  const ks = useMemo(() => [...new Set(curves.map((c) => c.K))].sort((a, b) => a - b), [curves])
  const matched = rowsOf<Matched>(d.decision_cost.matched_budget_k150).filter((r) => r.method === 'point')
  const K150 = matched[0]?.K ?? null
  const [ki, setKi] = useState(() => Math.max(0, ks.indexOf(K150 ?? ks[0])))
  const K = ks[ki] ?? 0
  const nHr = sc(d.dataset.test.high_risk_events)

  // chart geometry
  const W = 560, H = 230, L = 34, R = 104, T = 12, B = 28
  const yMax = nHr?.value ?? 150
  const x = (k: number) => L + (k / K_MAX) * (W - L - R)
  const y = (m: number) => T + (1 - m / yMax) * (H - T - B)
  const paths = LEARNERS.map((l) => {
    const pts = curves.filter((c) => c.learner === l).sort((a, b) => a.K - b.K)
    const last = pts[pts.length - 1]
    return { l, d: pts.map((p, i) => `${i ? 'L' : 'M'}${x(p.K).toFixed(1)},${y(p.missed_high_risk).toFixed(1)}`).join(''), last, ly: last ? y(last.missed_high_risk) : 0 }
  })
  // end labels: at least GAP apart so near-equal curves stay readable, and never below the x axis
  const GAP = 17
  const sorted = [...paths].sort((a, b) => a.ly - b.ly)
  sorted.forEach((p, i, arr) => {
    if (i > 0 && p.ly - arr[i - 1].ly < GAP) p.ly = arr[i - 1].ly + GAP
  })
  for (let i = sorted.length - 1; i >= 0; i--) {
    const limit = i === sorted.length - 1 ? H - B - 6 : sorted[i + 1].ly - GAP
    if (sorted[i].ly > limit) sorted[i].ly = limit
  }
  const at = (l: string) => curves.find((c) => c.learner === l && c.K === K)
  const src = d.decision_cost.tradeoff_curves.source
  const mSrc = d.decision_cost.matched_budget_k150.source
  const mPers = matched.find((m) => m.learner === 'persistence')
  const mGbm = matched.find((m) => m.learner === 'GBM')

  return (
    <>
      <p className="lede">
        With a fixed number of alerts, what gets missed depends only on how events are ranked, and conformal intervals keep the model's ranking. At{' '}
        {K150 != null ? <Num source={mSrc}>{fmt.int(K150)}</Num> : 'n/a'} alerts, persistence misses{' '}
        {mPers ? <Num source={mSrc}>{fmt.int(mPers.missed_high_risk)}</Num> : 'n/a'} of the {nHr ? <Num source={nHr.source}>{fmt.int(nHr.value)}</Num> : 'n/a'} high-risk
        events and GBM misses {mGbm ? <Num source={mSrc}>{fmt.int(mGbm.missed_high_risk)}</Num> : 'n/a'}.
      </p>
      <div className="instrument">
        <p className="inst-title">High-risk events missed, as the alert budget grows</p>
        <svg viewBox={`0 0 ${W} ${H}`} className="chart" role="img" aria-label="Missed high-risk events against number of alerts, per model">
          {[0, 50, 100, 150].filter((v) => v <= yMax).map((v) => (
            <g key={v}>
              <line x1={L} x2={W - R} y1={y(v)} y2={y(v)} className="grid" />
              <text x={L - 6} y={y(v) + 4} textAnchor="end" className="t-dim">
                {v}
              </text>
            </g>
          ))}
          {K150 != null && (
            <g>
              <line x1={x(K150)} x2={x(K150)} y1={T} y2={H - B} className="stroke-warm" />
              <text x={x(K150) + 4} y={T + 10} className="t-warm">
                matched budget
              </text>
            </g>
          )}
          {paths.map((p) => (
            <g key={p.l} className={STYLE[p.l]}>
              <path d={p.d} className="ln" />
              {p.last && (
                <text x={x(p.last.K) + 6} y={p.ly + 4} className="ln-label">
                  {p.l}
                </text>
              )}
            </g>
          ))}
          <line x1={x(K)} x2={x(K)} y1={T} y2={H - B} className="cursor" />
          {LEARNERS.map((l) => {
            const a = at(l)
            return a ? <circle key={l} cx={x(K)} cy={y(a.missed_high_risk)} r={3.5} className={`cursor-dot ${STYLE[l]}`} /> : null
          })}
          <line x1={L} x2={W - R} y1={H - B} y2={H - B} className="axis" />
          {[0, 100, 200, 300, 400, 500, 600].map((k) => (
            <text key={k} x={x(k)} y={H - 8} textAnchor="middle" className="t-dim">
              {k}
            </text>
          ))}
        </svg>
        <label className="kslider">
          <span className="stops-label">alerts</span>
          <input type="range" min={0} max={ks.length - 1} step={1} value={ki} onChange={(e) => setKi(Number(e.target.value))} aria-valuetext={`${K} alerts`} />
          <span className="mono kval">
            <Num source={src}>{fmt.int(K)}</Num>
          </span>
        </label>
        <table className="ktable">
          <thead>
            <tr>
              <th />
              <th>missed high-risk</th>
              <th>unneeded manoeuvres</th>
            </tr>
          </thead>
          <tbody>
            {LEARNERS.map((l) => {
              const a = at(l)
              return (
                <tr key={l}>
                  <th className={STYLE[l]}>{l}</th>
                  <td className="mono">{a ? <Num source={src}>{fmt.dec(a.missed_high_risk, a.missed_high_risk % 1 ? 1 : 0)}</Num> : 'n/a'}</td>
                  <td className="mono">{a ? <Num source={src}>{fmt.dec(a.unnecessary_maneuvers, a.unnecessary_maneuvers % 1 ? 1 : 0)}</Num> : 'n/a'}</td>
                </tr>
              )
            })}
          </tbody>
        </table>
        <p className="inst-note">Point forecasts; plain and weighted conformal upper bounds give the same alerts. Means over 3 seeds.</p>
      </div>
    </>
  )
}

/** Covariance-scale sweep, small: does coverage survive mis-sized covariances behind the labels? */
export function CovarianceSweep({ d }: { d: ShowcaseData }) {
  const rows = rowsOf<Sweep>(d.label_noise_sweep).filter(
    (r) => r.arm === 'direct' && r.population === 'm7_all' && r.method === 'E11_weighted_rule' && Math.abs(r.nominal - 0.9) < 1e-9,
  )
  const learners = ['persistence', 'GBM'].filter((l) => rows.some((r) => r.learner === l))
  if (!rows.length) return null
  const W = 340, H = 150, L = 38, R = 86, T = 10, B = 26
  const sMin = Math.min(...rows.map((r) => r.scale)), sMax = Math.max(...rows.map((r) => r.scale))
  const cs = rows.map((r) => r.coverage)
  const cMin = Math.floor((Math.min(...cs, 0.9) - 0.01) * 50) / 50, cMax = Math.ceil((Math.max(...cs, 0.9) + 0.01) * 50) / 50
  const x = (s: number) => L + ((s - sMin) / (sMax - sMin)) * (W - L - R)
  const y = (c: number) => T + (1 - (c - cMin) / (cMax - cMin)) * (H - T - B)
  const src = d.label_noise_sweep.source
  return (
    <figure className="instrument sweep">
      <p className="inst-title">If the covariances behind the labels were off by a factor</p>
      <svg viewBox={`0 0 ${W} ${H}`} className="chart" role="img" aria-label="Coverage against covariance scale factor">
        <line x1={L} x2={W - R} y1={y(0.9)} y2={y(0.9)} className="stroke-ink-dash" />
        <text x={L - 6} y={y(0.9) + 4} textAnchor="end" className="t-dim">90%</text>
        <text x={L - 6} y={y(cMin) + 4} textAnchor="end" className="t-dim">{Math.round(cMin * 100)}%</text>
        {learners.map((l) => {
          const pts = rows.filter((r) => r.learner === l).sort((a, b) => a.scale - b.scale)
          const last = pts[pts.length - 1]
          return (
            <g key={l} className={l === 'persistence' ? 'ln-1' : 'ln-2'}>
              <path className="ln" d={pts.map((p, i) => `${i ? 'L' : 'M'}${x(p.scale).toFixed(1)},${y(p.coverage).toFixed(1)}`).join('')} />
              <text x={x(last.scale) + 6} y={y(last.coverage) + 4} className="ln-label">
                {l}
              </text>
            </g>
          )
        })}
        <line x1={L} x2={W - R} y1={H - B} y2={H - B} className="axis" />
        {rows
          .filter((r) => r.learner === learners[0])
          .map((r) => (
            <text key={r.scale} x={x(r.scale)} y={H - 8} textAnchor="middle" className="t-dim">
              ×{r.scale.toFixed(1)}
            </text>
          ))}
      </svg>
      <figcaption>
        Weighted conformal at a 90% target, all test events. At ×{rows.length ? fmt.dec(sMax, 1) : ''}:{' '}
        {learners.map((l, i) => {
          const r = rows.find((x) => x.learner === l && x.scale === sMax)
          return (
            <span key={l}>
              {i ? ', ' : ''}
              {l} <Num source={src}>{r ? fmt.pct(r.coverage, 1) : 'n/a'}</Num>
            </span>
          )
        })}
        .
      </figcaption>
    </figure>
  )
}

/** Plain-language limits. Numbers in it come from the JSON like everywhere else. */
export function Limits({ d }: { d: ShowcaseData }) {
  const hr = rowsOf<{ arm: string; method: string; learner: string; coverage: number; n: number }>(d.high_risk_conditional_coverage).find(
    (r) => r.arm === 'direct' && r.method === 'E11_weighted_rule' && r.learner === 'GBM',
  )
  const src = d.high_risk_conditional_coverage.source
  return (
    <ul className="limits">
      <li>The events are historical and anonymised, from the ESA Kelvins collision-avoidance challenge. No live messages were used.</li>
      <li>
        The 90% promise holds on average across events, not for every kind of event: on the{' '}
        {hr ? <Num source={src}>{fmt.int(hr.n)}</Num> : 'n/a'} high-risk events, GBM's weighted intervals cover{' '}
        {hr ? <Num source={src}>{fmt.pct(hr.coverage, 0)}</Num> : 'n/a'}.
      </li>
      <li>A per-mission analysis (planned as experiment E13) was dropped: too few high-risk events per mission to measure it reliably.</li>
      <li>Weighting fixes two-sided intervals only. One-sided upper bounds and quantile-regression intervals stay below target.</li>
      <li>The orbits on screen and the two highlighted satellites are illustrations, not the events in the data.</li>
    </ul>
  )
}

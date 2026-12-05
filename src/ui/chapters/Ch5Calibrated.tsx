import { useGSAP } from '@gsap/react'
import gsap from 'gsap'
import { useMemo, useRef, useState } from 'react'
import { LEARNERS, LEVELS, coverageRow, rowsOf, type ShowcaseData } from '../../lib/data'
import { Num, fmt } from '../Num'

const W = 560
const ROW_H = 46
const X0 = 132
const X1 = W - 16
const DOM: [number, number] = [0.4, 1.0]
const x = (v: number) => X0 + ((Math.min(Math.max(v, DOM[0]), DOM[1]) - DOM[0]) / (DOM[1] - DOM[0])) * (X1 - X0)

type HrRow = { arm: string; method: string; learner: string; coverage: number; boot_lo: number; boot_hi: number; n: number }
type Verdict = { learner: string; nominal: number; verdict: string }

/** Interactive: learner x coverage level; plain vs weighted conformal vs the target. */
export function Ch5Calibrated({ d }: { d: ShowcaseData }) {
  const [learner, setLearner] = useState<string>('GBM')
  const [li, setLi] = useState(1) // index into LEVELS
  const level = LEVELS[li]
  const svg = useRef<SVGSVGElement>(null)

  const plain = coverageRow(d, learner, 'E10_naive_official', level)
  const weighted = coverageRow(d, learner, 'E11_weighted_rule', level)
  const verdict = rowsOf<Verdict>(d.coverage.gate2_verdicts).find((v) => v.learner === learner && Math.abs(v.nominal - level) < 1e-9)
  const hr = useMemo(
    () => rowsOf<HrRow>(d.high_risk_conditional_coverage).find((r) => r.arm === 'direct' && r.method === 'E11_weighted_rule' && r.learner === learner),
    [d, learner],
  )
  const hrShown = hr && Math.abs(level - 0.9) < 1e-9 // the high-risk table is measured at 90% only
  const mc = d.coverage.primary_contrast
  const mcShown = mc && mc.fields.learner === learner && Math.abs(Number(mc.fields.nominal) - level) < 1e-9

  const rows = [
    { key: 'plain', label: 'plain', r: plain && { c: plain.coverage, lo: plain.cp_lo, hi: plain.cp_hi }, cls: 'is-plain', src: d.coverage.source },
    { key: 'weighted', label: 'weighted', r: weighted && { c: weighted.coverage, lo: weighted.cp_lo, hi: weighted.cp_hi }, cls: 'is-cool', src: d.coverage.source },
    {
      key: 'hr',
      label: 'high-risk only',
      r: hrShown && hr ? { c: hr.coverage, lo: hr.boot_lo, hi: hr.boot_hi } : null,
      cls: 'is-warm',
      src: d.high_risk_conditional_coverage.source,
    },
  ]
  const H = 40 + rows.length * ROW_H + 30

  // marks are positioned only by GSAP (JSX keeps constant start values so React never fights the tween)
  useGSAP(
    () => {
      rows.forEach((row) => {
        if (!row.r) return
        const g = `.mark-${row.key}`
        gsap.to(`${g} .m-dot`, { attr: { cx: x(row.r.c) }, duration: 0.9, ease: 'expo.out' })
        gsap.to(`${g} .m-ci`, { attr: { x1: x(row.r.lo), x2: x(row.r.hi) }, duration: 0.9, ease: 'expo.out' })
      })
      gsap.to('.target-line', { attr: { x1: x(level), x2: x(level) }, duration: 0.9, ease: 'expo.out' })
      gsap.to('.target-label', { attr: { x: x(level) }, duration: 0.9, ease: 'expo.out' })
    },
    { scope: svg, dependencies: [learner, level, plain, weighted, hrShown] },
  )

  const ticks = [0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0]
  return (
    <>
      <p className="lede">
        Weighting the calibration events to look like the test set brings coverage back up to the target. Pick a model and a coverage level.
      </p>
      <div className="instrument">
        <div className="controls">
          <div className="seg" role="radiogroup" aria-label="Base model">
            {LEARNERS.map((l) => (
              <button key={l} role="radio" aria-checked={learner === l} className={learner === l ? 'is-on' : ''} onClick={() => setLearner(l)}>
                {l}
              </button>
            ))}
          </div>
          <label className="stops">
            <span className="stops-label">target</span>
            <input type="range" min={0} max={LEVELS.length - 1} step={1} value={li} onChange={(e) => setLi(Number(e.target.value))} aria-valuetext={`${level * 100}%`} />
            <span className="stops-ticks mono" aria-hidden="true">
              {LEVELS.map((v, i) => (
                <span key={v} className={i === li ? 'is-on' : ''}>
                  {Math.round(v * 100)}%
                </span>
              ))}
            </span>
          </label>
        </div>

        <svg ref={svg} viewBox={`0 0 ${W} ${H}`} className="chart" role="img" aria-label={`Coverage for ${learner} at a ${level * 100}% target`}>
          <line className="target-line stroke-ink-dash" x1={x(0.9)} x2={x(0.9)} y1={16} y2={H - 30} />
          <text className="target-label t-ink" x={x(0.9)} y={11} textAnchor="middle">
            target
          </text>
          {rows.map((row, i) => {
            const y = 40 + i * ROW_H + ROW_H / 2
            return (
              <g key={row.key} className={`mark mark-${row.key} ${row.cls}`}>
                <text x={0} y={y + 4} className="t-dim">
                  {row.label}
                </text>
                {row.r ? (
                  <>
                    <line className="m-ci" x1={X0} x2={X0} y1={y} y2={y} />
                    <circle className="m-dot" cx={X0} cy={y} r={5} />
                  </>
                ) : (
                  <text x={X0} y={y + 4} className="t-faint">
                    measured at 90%, GBM and persistence
                  </text>
                )}
              </g>
            )
          })}
          <line x1={X0} x2={X1} y1={H - 24} y2={H - 24} className="axis" />
          {ticks.map((t) => (
            <g key={t}>
              <line x1={x(t)} x2={x(t)} y1={H - 24} y2={H - 19} className="axis" />
              <text x={x(t)} y={H - 6} textAnchor="middle" className="t-dim">
                {Math.round(t * 100)}%
              </text>
            </g>
          ))}
        </svg>

        <dl className="readout">
          <div>
            <dt>plain</dt>
            <dd>{plain ? <Num source={d.coverage.source}>{fmt.pct(plain.coverage, 1)}</Num> : 'n/a'}</dd>
          </div>
          <div>
            <dt>weighted</dt>
            <dd className="c-cool">{weighted ? <Num source={d.coverage.source}>{fmt.pct(weighted.coverage, 1)}</Num> : 'n/a'}</dd>
          </div>
          <div>
            <dt>high-risk</dt>
            <dd className="c-warm">{hrShown && hr ? <Num source={d.high_risk_conditional_coverage.source}>{fmt.pct(hr.coverage, 1)}</Num> : '—'}</dd>
          </div>
        </dl>
        <p className="inst-note">
          {verdict && (
            <>
              Pre-registered check (Gate 2): <Num source={d.coverage.gate2_verdicts.source}>{verdict.verdict === 'RESTORED' ? 'restored' : 'not restored'}</Num>.{' '}
            </>
          )}
          {mcShown && mc && (
            <>
              Event by event, weighting newly covers <Num source={mc.source}>{fmt.int(Number(mc.fields.weighted_only))}</Num> and loses{' '}
              <Num source={mc.source}>{fmt.int(Number(mc.fields.naive_only))}</Num> (McNemar p = <Num source={mc.source}>{fmt.sci(Number(mc.fields.mcnemar_p))}</Num>).{' '}
            </>
          )}
          Bars: 95% intervals over the test set (n ={' '}
          {plain ? <Num source={d.coverage.source}>{fmt.int(plain.n)}</Num> : 'n/a'}
          {hrShown && hr ? (
            <>
              ; high-risk n = <Num source={d.high_risk_conditional_coverage.source}>{fmt.int(hr.n)}</Num>
            </>
          ) : null}
          ).
        </p>
      </div>
    </>
  )
}

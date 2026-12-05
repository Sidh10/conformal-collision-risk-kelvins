import { useGSAP } from '@gsap/react'
import gsap from 'gsap'
import { useRef } from 'react'
import { sc, type ShowcaseData } from '../../lib/data'
import { Num, fmt } from '../Num'

/** Two measured differences between the training pool and the official test set. */
export function Ch4Biased({ d, active }: { d: ShowcaseData; active: boolean }) {
  const root = useRef<HTMLDivElement>(null)
  const ds = d.dataset
  const enrich = sc(ds.test.enrichment_vs_train)
  const prevTr = sc(ds.train.high_risk_prevalence)
  const prevTe = sc(ds.test.high_risk_prevalence)
  const recTr = sc(ds.latest_cdm_within_1d_of_tca.train)
  const recTe = sc(ds.latest_cdm_within_1d_of_tca.test)
  const hrTr = sc(ds.train.high_risk_events)
  const hrTe = sc(ds.test.high_risk_events)
  const nTr = sc(ds.train.events)
  const nTe = sc(ds.test.events)

  const prevMax = Math.max(ds.train.prevalence_ci95[1], ds.test.prevalence_ci95[1]) * 1.15

  useGSAP(
    () => {
      if (!active) return
      gsap.fromTo('.bar-fill', { scaleX: 0 }, { scaleX: 1, duration: 1.4, ease: 'expo.out', stagger: 0.18, transformOrigin: '0 50%', delay: 0.4 })
      gsap.fromTo('.bar-ci', { autoAlpha: 0 }, { autoAlpha: 1, duration: 0.6, delay: 1.6 })
    },
    { scope: root, dependencies: [active], revertOnUpdate: true },
  )

  if (!enrich || !prevTr || !prevTe || !recTr || !recTe) return <p className="lede">Data unavailable.</p>

  const Bar = ({ label, frac, max, warm, ci, value, n }: { label: string; frac: number; max: number; warm?: boolean; ci?: [number, number]; value: React.ReactNode; n?: React.ReactNode }) => (
    <div className="bar-row">
      <span className="bar-label">{label}</span>
      <span className="bar-track">
        <span className={`bar-fill ${warm ? 'is-warm' : ''}`} style={{ width: `${(frac / max) * 100}%` }} />
        {ci && <span className="bar-ci" style={{ left: `${(ci[0] / max) * 100}%`, width: `${((ci[1] - ci[0]) / max) * 100}%` }} />}
      </span>
      <span className="bar-value mono">{value}</span>
      {n && <span className="bar-n">{n}</span>}
    </div>
  )

  return (
    <>
      <p className="lede">
        The official test set has <Num source={enrich.source}>{fmt.dec(enrich.value, 2)}×</Num> the share of high-risk events found in the training data, and it
        keeps only events whose last message arrived within a day of closest approach. A model calibrated on the training data is calibrated for the wrong population.
      </p>
      <div className="instrument bars" ref={root}>
        <p className="inst-title">High-risk events, share of all events</p>
        <Bar
          label="training"
          frac={prevTr.value}
          max={prevMax}
          ci={ds.train.prevalence_ci95}
          value={<Num source={prevTr.source}>{fmt.pct(prevTr.value, 2)}</Num>}
          n={hrTr && nTr && (<><Num source={hrTr.source}>{fmt.int(hrTr.value)}</Num> of <Num source={nTr.source}>{fmt.int(nTr.value)}</Num></>)}
        />
        <Bar
          label="test"
          warm
          frac={prevTe.value}
          max={prevMax}
          ci={ds.test.prevalence_ci95}
          value={<Num source={prevTe.source}>{fmt.pct(prevTe.value, 2)}</Num>}
          n={hrTe && nTe && (<><Num source={hrTe.source}>{fmt.int(hrTe.value)}</Num> of <Num source={nTe.source}>{fmt.int(nTe.value)}</Num></>)}
        />
        <p className="inst-title">Last message within 1 day of closest approach</p>
        <Bar label="training" frac={recTr.value} max={1} value={<Num source={recTr.source}>{fmt.pct(recTr.value, 1)}</Num>} />
        <Bar label="test" frac={recTe.value} max={1} value={<Num source={recTe.source}>{fmt.pct(recTe.value, 0)}</Num>} />
        <p className="inst-note">Thin marks on the first pair: 95% confidence intervals.</p>
      </div>
    </>
  )
}

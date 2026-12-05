import gsap from 'gsap'
import { useEffect, useRef } from 'react'
import { sc, type ShowcaseData } from '../../lib/data'
import { APPROACH, storyState } from '../../scene/StorySatellites'
import { Num, fmt } from '../Num'

/**
 * CDM counter tied to the scripted approach: the message count runs from 1 to
 * the median number of CDMs per test event as the story pair closes in.
 * Updated straight from the GSAP ticker (no React re-render per frame).
 */
export function Ch2CloseApproach({ d }: { d: ShowcaseData }) {
  const median = sc(d.dataset.cdms_per_event.test.median)
  const cutoff = sc(d.definitions.test_input_min_time_to_tca_days)
  const lastCdm = sc(d.definitions.latest_cdm_time_to_tca_median_days.test)
  const countRef = useRef<HTMLSpanElement>(null)
  const tickRef = useRef<HTMLDivElement>(null)
  const stateRef = useRef<HTMLSpanElement>(null)

  useEffect(() => {
    if (!median) return
    const N = median.value
    let lastShown = -1
    let lastState = ''
    const update = () => {
      const p = Math.min(Math.max((storyState.phase - APPROACH.start) / (APPROACH.end - APPROACH.start), 0), 1)
      const before = storyState.phase < APPROACH.start - 0.002
      const k = before ? 0 : Math.max(1, Math.ceil(p * N))
      if (k !== lastShown && countRef.current) {
        countRef.current.textContent = String(k).padStart(2, '0')
        lastShown = k
      }
      if (tickRef.current) tickRef.current.style.transform = `translateX(${(before ? 0 : p) * 100}%)`
      const st = before ? 'waiting for first message' : p >= 1 ? 'closest approach' : storyState.danger > 0.4 ? 'separation shrinking' : 'tracking'
      if (st !== lastState && stateRef.current) {
        stateRef.current.textContent = st
        stateRef.current.dataset.danger = String(p >= 1 || storyState.danger > 0.4)
        lastState = st
      }
    }
    gsap.ticker.add(update)
    return () => gsap.ticker.remove(update)
  }, [median])

  return (
    <>
      <p className="lede">
        Before a near miss, operators receive a stream of warnings called conjunction data messages, a median of{' '}
        {median ? <Num source={median.source}>{fmt.int(median.value)}</Num> : 'n/a'} per event in the test set. The risk forecast has to be made{' '}
        {cutoff ? <Num source={cutoff.source}>{fmt.dec(cutoff.value, 1)}</Num> : 'n/a'} days before closest approach.
      </p>

      <figure className="instrument cdm" aria-label="Conjunction message counter">
        <div className="cdm-head">
          <span className="cdm-label">Message</span>
          <span className="cdm-count mono" ref={countRef}>
            00
          </span>
          <span className="cdm-of mono">/ {median ? <Num source={median.source}>{fmt.int(median.value)}</Num> : 'n/a'}</span>
          <span className="cdm-state" ref={stateRef} />
        </div>
        <div className="cdm-track">
          <div className="cdm-rail" />
          <div className="cdm-tick-wrap">
            <div className="cdm-tick" ref={tickRef} />
          </div>
          {cutoff && (
            <div className="cdm-mark" style={{ left: '50%' }}>
              <span className="mono">
                T−<Num source={cutoff.source}>{fmt.dec(cutoff.value, 1)}</Num> d
              </span>
              <span className="cdm-desc">forecast deadline</span>
            </div>
          )}
          {lastCdm && (
            <div className="cdm-mark cdm-mark-end" style={{ left: '94%' }}>
              <span className="mono">
                T−<Num source={lastCdm.source}>{fmt.dec(lastCdm.value, 2)}</Num> d
              </span>
              <span className="cdm-desc">median last message</span>
            </div>
          )}
          <div className="cdm-tca mono">TCA</div>
        </div>
        <figcaption>Orbits and timeline spacing are illustrative; the message count and deadlines come from the test set.</figcaption>
      </figure>
    </>
  )
}

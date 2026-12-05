import { useGSAP } from '@gsap/react'
import gsap from 'gsap'
import { ScrollTrigger } from 'gsap/ScrollTrigger'
import { SplitText } from 'gsap/SplitText'
import { useRef, type ReactNode } from 'react'
import { CHAPTERS } from '../lib/chapters'
import { useShowcaseData, type ShowcaseData, type TleProvenance } from '../lib/data'
import { store, useStore } from '../lib/store'
import { Ch1CrowdedSky } from './chapters/Ch1CrowdedSky'
import { Ch2CloseApproach } from './chapters/Ch2CloseApproach'
import { Ch3OneNumber } from './chapters/Ch3OneNumber'
import { Ch4Biased } from './chapters/Ch4Biased'
import { Ch5Calibrated } from './chapters/Ch5Calibrated'
import { Ch6Decide, CovarianceSweep, Limits } from './chapters/Ch6Decide'
import { Closing } from './chapters/Closing'

gsap.registerPlugin(useGSAP, ScrollTrigger, SplitText)

type Ctx = { d: ShowcaseData; tle: TleProvenance; active: boolean }

/**
 * Presenter steps, in page order. Each step is one full-screen section; several
 * steps can share a chapter (camera pose). Keys 1-6 jump to a chapter's first step.
 */
export const STEPS: { id: string; chapter: number; title?: string; wide?: boolean; body: (c: Ctx) => ReactNode }[] = [
  { id: 'crowded-sky', chapter: 0, body: (c) => <Ch1CrowdedSky d={c.d} tle={c.tle} /> },
  { id: 'close-approach', chapter: 1, body: (c) => <Ch2CloseApproach d={c.d} /> },
  { id: 'one-number', chapter: 2, body: (c) => <Ch3OneNumber d={c.d} active={c.active} /> },
  { id: 'biased-test-set', chapter: 3, body: (c) => <Ch4Biased d={c.d} active={c.active} /> },
  { id: 'calibrated-intervals', chapter: 4, body: (c) => <Ch5Calibrated d={c.d} /> },
  { id: 'decide-and-be-honest', chapter: 5, body: (c) => <Ch6Decide d={c.d} /> },
  {
    id: 'limits',
    chapter: 5,
    title: 'What this does not show',
    body: (c) => (
      <>
        <CovarianceSweep d={c.d} />
        <Limits d={c.d} />
      </>
    ),
  },
  { id: 'closing', chapter: 6, body: () => <Closing /> },
]

function Section({ step, index, data }: { step: (typeof STEPS)[number]; index: number; data: { data: ShowcaseData; tle: TleProvenance } | null }) {
  const active = useStore((s) => s.step === index)
  const ch = CHAPTERS[step.chapter]
  const title = step.title ?? ch.title
  return (
    <section id={step.id} className={`chapter chapter-${step.id}`} data-step={index} data-chapter={step.chapter} aria-labelledby={`${step.id}-title`}>
      <div className="chapter-copy">
        <h2 id={`${step.id}-title`} className="chapter-title">
          {title}
        </h2>
        <div className="chapter-body">{data ? step.body({ d: data.data, tle: data.tle, active }) : <p className="lede">Loading results…</p>}</div>
      </div>
    </section>
  )
}

/** Full-screen sections. Scroll position decides the active step and chapter. */
export function Chapters() {
  const root = useRef<HTMLElement>(null)
  const data = useShowcaseData()

  useGSAP(
    () => {
      const sections = gsap.utils.toArray<HTMLElement>('.chapter')
      sections.forEach((el) => {
        const step = Number(el.dataset.step)
        const chapter = Number(el.dataset.chapter)
        ScrollTrigger.create({
          trigger: el,
          start: 'top 55%',
          end: 'bottom 55%',
          onToggle: (self) => {
            // during a presenter jump the target is already set; ignore pass-through sections
            if (self.isActive && !store.get().presenting) store.set({ chapter, step })
          },
        })

        // headline: lines rise out of a mask; the copy itself never fades in on its own
        const title = el.querySelector<HTMLElement>('.chapter-title')
        if (title) {
          SplitText.create(title, {
            type: 'lines',
            mask: 'lines',
            autoSplit: true,
            onSplit(self) {
              return gsap.from(self.lines, {
                yPercent: 105,
                duration: 1.1,
                ease: 'expo.out',
                stagger: 0.08,
                scrollTrigger: { trigger: el, start: 'top 70%', toggleActions: 'play none none reverse' },
              })
            },
          })
        }
      })
      ScrollTrigger.refresh()
    },
    { scope: root, dependencies: [!!data] },
  )

  return (
    <main ref={root} className="chapters">
      {STEPS.map((s, i) => (
        <Section key={s.id} step={s} index={i} data={data} />
      ))}
    </main>
  )
}

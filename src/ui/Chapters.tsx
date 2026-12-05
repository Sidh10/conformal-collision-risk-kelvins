import { useGSAP } from '@gsap/react'
import gsap from 'gsap'
import { ScrollTrigger } from 'gsap/ScrollTrigger'
import { SplitText } from 'gsap/SplitText'
import { useRef } from 'react'
import { CHAPTERS } from '../lib/chapters'
import { store } from '../lib/store'

gsap.registerPlugin(useGSAP, ScrollTrigger, SplitText)

/** Six full-screen chapter sections. Scroll position decides the active chapter. */
export function Chapters() {
  const root = useRef<HTMLElement>(null)

  useGSAP(
    () => {
      const sections = gsap.utils.toArray<HTMLElement>('.chapter')
      sections.forEach((el, i) => {
        ScrollTrigger.create({
          trigger: el,
          start: 'top 55%',
          end: 'bottom 55%',
          onToggle: (self) => {
            // during a presenter jump the target chapter is already set; ignore pass-through sections
            if (self.isActive && !store.get().presenting) store.set({ chapter: i })
          },
        })

        // headline: lines rise out of a mask once per entry, the text never fades on its own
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
    },
    { scope: root },
  )

  return (
    <main ref={root} className="chapters">
      {CHAPTERS.map((c, i) => (
        <section key={c.id} id={c.id} className="chapter" data-index={i} aria-labelledby={`${c.id}-title`}>
          <div className="chapter-copy">
            <p className="chapter-index">
              <span>{String(i + 1).padStart(2, '0')}</span>
              <span className="sep">/</span>
              <span>{String(CHAPTERS.length).padStart(2, '0')}</span>
            </p>
            <h2 id={`${c.id}-title`} className="chapter-title">
              {c.title}
            </h2>
            <p className="chapter-body">{c.placeholder}</p>
          </div>
        </section>
      ))}
    </main>
  )
}

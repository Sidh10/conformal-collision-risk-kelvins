import type { ShowcaseData, TleProvenance } from '../../lib/data'
import { useStore } from '../../lib/store'
import { Num, fmt } from '../Num'

export function Ch1CrowdedSky({ tle }: { d: ShowcaseData; tle: TleProvenance }) {
  const satCount = useStore((s) => s.satCount)
  const lowPower = useStore((s) => s.lowPower)
  const shown = lowPower ? Math.floor(satCount / 2) : satCount
  const date = new Date(tle.downloaded_utc).toLocaleDateString('en-GB', { day: 'numeric', month: 'long', year: 'numeric', timeZone: 'UTC' })
  return (
    <>
      <p className="lede">
        On <Num source="public/data/tle_provenance.json">{date}</Num>,{' '}
        <Num source="public/data/tle_provenance.json">{fmt.int(tle.satellites_in_snapshot)}</Num> active satellites were being tracked. The{' '}
        <Num source={`public/data/${tle.sample_file}`}>{shown ? fmt.int(shown) : '…'}</Num> drawn here move on their real orbits, and when two of them come
        close, someone has to decide whether to move one.
      </p>
      <button className="begin" onClick={() => (window as unknown as { __goToChapter?: (i: number) => void }).__goToChapter?.(1)}>
        Follow one close approach <kbd>→</kbd>
      </button>
    </>
  )
}

import { Scene } from './scene/Scene'
import { Chapters } from './ui/Chapters'
import { Hud } from './ui/Hud'
import { usePresenterKeys } from './ui/Presenter'
import { SmoothScroll } from './ui/SmoothScroll'

// ?og renders the link-preview card (used once to make public/og-image.png)
const OG = new URLSearchParams(window.location.search).has('og')
if (OG) document.documentElement.classList.add('og-mode')

function Page() {
  usePresenterKeys()
  return (
    <>
      {OG && (
        <div className="og-card">
          <p className="og-kicker">EDI-1</p>
          <h1>How far can a collision warning be trusted?</h1>
          <p>Calibrated risk intervals for satellite close approaches</p>
        </div>
      )}
      <div className="scene-wrap" aria-hidden="true">
        <Scene />
      </div>
      <Hud />
      <Chapters />
      <div className="blackout" aria-hidden="true" onClick={() => document.documentElement.classList.remove('is-blackout')} />
    </>
  )
}

export default function App() {
  return (
    <SmoothScroll>
      <Page />
    </SmoothScroll>
  )
}

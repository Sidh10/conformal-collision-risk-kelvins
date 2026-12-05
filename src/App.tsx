import { Scene } from './scene/Scene'
import { Chapters } from './ui/Chapters'
import { Hud } from './ui/Hud'
import { usePresenterKeys } from './ui/Presenter'
import { SmoothScroll } from './ui/SmoothScroll'

function Page() {
  usePresenterKeys()
  return (
    <>
      <div className="scene-wrap" aria-hidden="true">
        <Scene />
      </div>
      <Hud />
      <Chapters />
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

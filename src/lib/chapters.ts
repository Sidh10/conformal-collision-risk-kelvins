/**
 * The six chapters (titles from the build plan). Body text is placeholder for
 * milestone 1; chapter content arrives in later milestones. No result numbers
 * are written here: those come only from public/data/showcase-data.json.
 */
/** Poses are in the sun frame (Sun along +x, y up); see lib/frame.ts. */
export type CameraPose = {
  position: [number, number, number]
  target: [number, number, number]
  fov: number
  /** horizontal film offset (mm, 35 mm gauge); negative moves the Earth right of centre */
  offset: number
}

export type Chapter = {
  id: string
  title: string
  placeholder: string
  pose: CameraPose
}

export const CHAPTERS: Chapter[] = [
  {
    id: 'crowded-sky',
    title: 'Crowded sky',
    placeholder: 'Placeholder. Thousands of active satellites share a thin shell around the Earth.',
    pose: { position: [-3.3, 1.25, 3.3], target: [0, 0, 0], fov: 36, offset: -5.5 },
  },
  {
    id: 'close-approach',
    title: 'Close approach',
    placeholder: 'Placeholder. Two satellites converge; conjunction messages count down to closest approach.',
    pose: { position: [-1.75, 1.45, 2.05], target: [-0.47, 0.55, 0.84], fov: 30, offset: -4 },
  },
  {
    id: 'one-number',
    title: 'One number is not enough',
    placeholder: 'Placeholder. A single risk value, then the spread a plain model hides.',
    pose: { position: [-2.2, 2.8, 3.0], target: [0, 0.1, 0], fov: 34, offset: -6 },
  },
  {
    id: 'biased-test-set',
    title: 'The test set is biased',
    placeholder: 'Placeholder. High-risk events are over-represented in the official test set.',
    pose: { position: [-0.6, 4.6, 1.2], target: [0, 0, 0], fov: 36, offset: -6 },
  },
  {
    id: 'calibrated-intervals',
    title: 'Calibrated intervals',
    placeholder: 'Placeholder. Coverage per base learner, plain versus weighted conformal.',
    pose: { position: [0.9, -1.2, 4.2], target: [0, 0, 0], fov: 34, offset: -6 },
  },
  {
    id: 'decide-and-be-honest',
    title: 'Decide and be honest',
    placeholder: 'Placeholder. What each method costs in manoeuvres and missed events, and where the limits are.',
    pose: { position: [-3.6, 0.8, 7.4], target: [0, 0, 0], fov: 30, offset: -7 },
  },
  {
    id: 'closing',
    title: 'What this project adds',
    placeholder: '',
    pose: { position: [-5.2, 2.2, 9.6], target: [0, 0, 0], fov: 28, offset: -6 },
  },
]

/** Numbered chapters shown in the nav and reachable with keys 1-6; the closing screen follows them. */
export const NUMBERED = 6

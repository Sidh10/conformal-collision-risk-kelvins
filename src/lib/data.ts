import { useEffect, useState } from 'react'

/**
 * The only route by which result numbers reach the page:
 * public/data/showcase-data.json, written by scripts/export_showcase_data.py.
 * Every accessor returns the value together with the file it came from, so the
 * UI can show the source next to the number.
 */
const base = import.meta.env.BASE_URL

export type Scalar = { value: number | null; source: string | null; where?: string; note?: string }
export type Table = { source: string; note?: string; columns: string[]; rows: unknown[][] }
export type Sourced<T = number> = { value: T; source: string }

export type ShowcaseData = {
  meta: Record<string, unknown>
  definitions: {
    high_risk_threshold_log10: Scalar
    floor_sentinel_log10: Scalar
    test_input_min_time_to_tca_days: Scalar
    test_final_cdm_max_time_to_tca_days: Scalar
    latest_cdm_time_to_tca_median_days: { train: Scalar; test: Scalar }
    fraction_events_at_floor: { train: Scalar; test: Scalar }
  }
  dataset: {
    train_events: Scalar
    test_events: Scalar
    features_per_cdm: Scalar
    train: SplitStats
    test: SplitStats
    cdms_per_event: { train: CdmStats; test: CdmStats }
    latest_cdm_within_1d_of_tca: { train: Scalar; test: Scalar }
    n_missions: Scalar
  }
  point_performance: Table
  coverage: Table & { gate2_verdicts: Table; primary_contrast: { source: string; fields: Record<string, number | string> } }
  high_risk_conditional_coverage: Table
  label_noise_sweep: Table & { trend: Table }
  decision_cost: { summary: Table; tradeoff_curves: Table; matched_budget_k150: Table }
  per_event: { interval_width_sample: Table }
}
type SplitStats = { events: Scalar; high_risk_events: Scalar; high_risk_prevalence: Scalar; prevalence_ci95: [number, number]; enrichment_vs_train: Scalar }
type CdmStats = { mean: Scalar; median: Scalar; max: Scalar }

export type TleProvenance = { source: string; downloaded_utc: string; satellites_in_snapshot: number; sample_file: string }

let cache: { data: ShowcaseData; tle: TleProvenance } | null = null
let pending: Promise<{ data: ShowcaseData; tle: TleProvenance }> | null = null

function load() {
  if (!pending) {
    pending = Promise.all([
      fetch(`${base}data/showcase-data.json`).then((r) => r.json() as Promise<ShowcaseData>),
      fetch(`${base}data/tle_provenance.json`).then((r) => r.json() as Promise<TleProvenance>),
    ]).then(([data, tle]) => (cache = { data, tle }))
  }
  return pending
}

export function useShowcaseData() {
  const [state, setState] = useState(cache)
  useEffect(() => {
    if (!state) load().then(setState)
  }, [state])
  return state
}

// ---------------------------------------------------------------- table helpers

/** Rows of a table as objects keyed by column name. */
export function rowsOf<T = Record<string, unknown>>(t: Table | null | undefined): T[] {
  if (!t) return []
  return t.rows.map((r) => Object.fromEntries(t.columns.map((c, i) => [c, r[i]])) as T)
}

export function sc(s: Scalar | undefined | null): Sourced | null {
  if (!s || s.value == null || !s.source) return null
  return { value: s.value, source: s.source }
}

export type CoverageRow = {
  learner: string
  method: string
  sided: string
  nominal: number
  coverage: number
  cp_lo: number
  cp_hi: number
  median_width: number | null
  gap_pp: number
  n: number
  n_seeds: number
}

export const LEARNERS = ['GBM', 'GRU', 'MC-dropout', 'persistence'] as const
export const LEVELS = [0.8, 0.9, 0.95] as const

export function coverageRow(d: ShowcaseData, learner: string, method: string, nominal: number, sided = 'two') {
  return rowsOf<CoverageRow>(d.coverage).find((r) => r.learner === learner && r.method === method && r.sided === sided && Math.abs(r.nominal - nominal) < 1e-9) ?? null
}

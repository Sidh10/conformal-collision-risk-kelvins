/// <reference lib="webworker" />
/**
 * SGP4 propagation off the main thread. The main thread asks for positions at a
 * simulated time; this worker answers with one Float32Array (x, y, z per
 * satellite, scene units, three.js axes). The main thread interpolates between
 * two consecutive answers on the GPU, so SGP4 runs about once per real second.
 */
import { propagate, twoline2satrec, type SatRec } from 'satellite.js'

const R = 6371
let sats: SatRec[] = []

type InMsg = { type: 'init'; text: string } | { type: 'step'; t: number; seq: number }

self.onmessage = (e: MessageEvent<InMsg>) => {
  const msg = e.data
  if (msg.type === 'init') {
    const lines = msg.text.split(/\r?\n/).filter((l) => l.trim().length > 0)
    const parsed: SatRec[] = []
    for (let i = 0; i + 2 < lines.length + 1; i += 3) {
      const l1 = lines[i + 1]
      const l2 = lines[i + 2]
      if (!l1?.startsWith('1 ') || !l2?.startsWith('2 ')) continue
      try {
        const rec = twoline2satrec(l1, l2)
        if (rec.error === 0) parsed.push(rec)
      } catch {
        /* skip malformed entry */
      }
    }
    // deterministic shuffle so any prefix (low-power mode draws half) is a fair sample
    let seed = 42
    const rnd = () => ((seed = (seed * 16807) % 2147483647) - 1) / 2147483646
    for (let i = parsed.length - 1; i > 0; i--) {
      const j = Math.floor(rnd() * (i + 1))
      ;[parsed[i], parsed[j]] = [parsed[j], parsed[i]]
    }
    sats = parsed
    self.postMessage({ type: 'ready', count: sats.length })
    return
  }
  if (msg.type === 'step') {
    const date = new Date(msg.t)
    const buf = new Float32Array(sats.length * 3)
    for (let i = 0; i < sats.length; i++) {
      const pv = propagate(sats[i], date)
      const p = pv?.position
      if (!p || !Number.isFinite(p.x)) {
        // decayed or failed: park at the centre, hidden inside the Earth
        buf[i * 3] = buf[i * 3 + 1] = buf[i * 3 + 2] = 0
        continue
      }
      // ECI (z north) -> three.js (y up)
      buf[i * 3] = p.x / R
      buf[i * 3 + 1] = p.z / R
      buf[i * 3 + 2] = -p.y / R
    }
    self.postMessage({ type: 'pos', seq: msg.seq, t: msg.t, buf }, [buf.buffer])
  }
}

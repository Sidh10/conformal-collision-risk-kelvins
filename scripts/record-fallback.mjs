#!/usr/bin/env node
/**
 * Records the fallback video: a 1920x1080 run through all 8 screens in
 * presenter mode, full mode (bloom on), at a steady 30 fps.
 *
 * The page runs on a virtual clock: requestAnimationFrame, performance.now and
 * Date.now are replaced so that each captured frame advances time by exactly
 * 1/30 s, however long the frame takes to render. The video therefore plays at
 * the real presenter pace even on a slow GPU.
 *
 *   npm run build
 *   node scripts/serve.mjs --port 4199        (in another terminal)
 *   node scripts/record-fallback.mjs [--url http://localhost:4199/] [--out docs/fallback.webm]
 *
 * Needs: playwright-core (dev dependency), a Chromium/Chrome/Edge binary, and an
 * ffmpeg with mjpeg decode + VP9 encode (Playwright's own ffmpeg build works).
 * Output is WebM (VP9): Playwright's ffmpeg has no H.264 encoder, so no MP4.
 */
import { spawn } from 'node:child_process'
import { existsSync, readdirSync } from 'node:fs'
import { join, resolve } from 'node:path'
import { chromium } from 'playwright-core'

const args = process.argv.slice(2)
const arg = (n, f) => {
  const i = args.indexOf(`--${n}`)
  return i >= 0 ? args[i + 1] : f
}
const URL_ = arg('url', 'http://localhost:4199/')
const OUT = resolve(arg('out', 'docs/fallback.webm'))
const FPS = 30
const W = 1920
const H = 1080

const pw = join(process.env.LOCALAPPDATA ?? '', 'ms-playwright')
const pick = (prefix, rel) => {
  if (!existsSync(pw)) return null
  const d = readdirSync(pw).filter((x) => x.startsWith(prefix)).sort().pop()
  return d ? join(pw, d, rel) : null
}
const installed = [
  join(process.env.ProgramFiles ?? 'C:/Program Files', 'Google/Chrome/Application/chrome.exe'),
  join(process.env['ProgramFiles(x86)'] ?? 'C:/Program Files (x86)', 'Microsoft/Edge/Application/msedge.exe'),
].find((p) => existsSync(p))
const chrome = arg('chrome', installed ?? pick('chromium-', 'chrome-win64/chrome.exe'))
const ffmpeg = arg('ffmpeg', pick('ffmpeg-', 'ffmpeg-win64.exe'))
if (!chrome || !existsSync(chrome)) throw new Error('No Chromium found; pass --chrome <path>')
if (!ffmpeg || !existsSync(ffmpeg)) throw new Error('No ffmpeg found; pass --ffmpeg <path>')

// [action, seconds held on that screen]; actions run at the start of the hold
const SCRIPT = [
  ['start', 5],
  ['next', 14], // close approach: the scripted approach takes 12 s and ends at closest approach
  ['next', 8], // one number: point, then the interval opens
  ['next', 6.5],
  ['next', 4],
  ['click:persistence', 4.5], // chapter 5 is interactive: switch model on camera
  ['next', 6.5],
  ['next', 6.5],
  ['next', 6],
]

const VIRTUAL_CLOCK = `(() => {
  const realPerf = performance.now.bind(performance)
  const perf0 = realPerf()
  const date0 = Date.now()
  const vt = { t: 0 }
  window.__vt = vt
  performance.now = () => perf0 + vt.t
  const RealDate = Date
  Date.now = () => date0 + vt.t
  let q = []
  window.requestAnimationFrame = (cb) => { q.push(cb); return q.length }
  window.cancelAnimationFrame = () => {}
  window.__advance = (ms) => {
    vt.t += ms
    const cbs = q; q = []
    const now = perf0 + vt.t
    for (const cb of cbs) { try { cb(now) } catch (e) { console.error(e) } }
  }
  void RealDate
})()`

const browser = await chromium.launch({
  executablePath: chrome,
  headless: true,
  args: ['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist', '--enable-unsafe-swiftshader', '--force-high-performance-gpu'],
})
const page = await browser.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: 1 })
await page.addInitScript(VIRTUAL_CLOCK)
await page.goto(URL_ + (URL_.includes('?') ? '&' : '?') + 'noauto', { waitUntil: 'load' })
const gpu = await page.evaluate(() => {
  const c = document.createElement('canvas').getContext('webgl2')
  const d = c?.getExtension('WEBGL_debug_renderer_info')
  return d ? c.getParameter(d.UNMASKED_RENDERER_WEBGL) : 'unknown'
})
console.log('renderer:', gpu)

// warm up (textures, worker, fonts) on the virtual clock without recording
for (let i = 0; i < 90; i++) {
  await page.evaluate((ms) => window.__advance(ms), 1000 / FPS)
  await page.waitForTimeout(15)
}
await page.waitForFunction(() => document.querySelectorAll('.hud-bl .mono')[1]?.textContent?.includes(','), null, { timeout: 60000 })

const enc = spawn(ffmpeg, [
  '-loglevel', 'error',
  '-f', 'image2pipe', '-c:v', 'mjpeg', '-framerate', String(FPS), '-i', 'pipe:0',
  '-an', '-c:v', 'libvpx-vp9', '-b:v', '6M', '-minrate', '2M', '-maxrate', '10M', '-deadline', 'realtime', '-cpu-used', '6', '-row-mt', '1',
  '-pix_fmt', 'yuv420p', '-threads', '4', '-r', String(FPS), '-y', OUT,
], { stdio: ['pipe', 'inherit', 'inherit'] })

const cdp = await page.context().newCDPSession(page)
let frames = 0
const t0 = Date.now()
async function capture(seconds) {
  const n = Math.round(seconds * FPS)
  for (let i = 0; i < n; i++) {
    await page.evaluate((ms) => window.__advance(ms), 1000 / FPS)
    const { data } = await cdp.send('Page.captureScreenshot', { format: 'jpeg', quality: 92 })
    if (!enc.stdin.write(Buffer.from(data, 'base64'))) await new Promise((r) => enc.stdin.once('drain', r))
    frames++
    if (frames % 150 === 0) console.log(`${frames} frames (${((Date.now() - t0) / 1000).toFixed(0)} s)`)
  }
}

for (const [action, hold] of SCRIPT) {
  if (action === 'next') await page.keyboard.press('ArrowRight')
  else if (action.startsWith('click:')) await page.getByRole('radio', { name: action.slice(6) }).click()
  await capture(hold)
}

enc.stdin.end()
await new Promise((r) => enc.on('close', r))
await browser.close()
console.log(`wrote ${OUT}: ${frames} frames, ${(frames / FPS).toFixed(1)} s at ${FPS} fps, ${W}x${H}`)

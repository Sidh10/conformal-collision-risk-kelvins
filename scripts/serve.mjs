#!/usr/bin/env node
/**
 * Tiny offline static server for the built site (dist/). No dependencies, no
 * network access needed. Used by start-showcase.bat.
 *
 *   node scripts/serve.mjs [--port 4173] [--open] [--dir dist]
 *
 * --open launches Chrome (or Edge) full screen on the page once the server is up.
 */
import { spawn } from 'node:child_process'
import { existsSync, createReadStream, statSync } from 'node:fs'
import { createServer } from 'node:http'
import { extname, join, normalize, resolve, sep } from 'node:path'
import { fileURLToPath } from 'node:url'

const args = process.argv.slice(2)
const arg = (name, fallback) => {
  const i = args.indexOf(`--${name}`)
  return i >= 0 && args[i + 1] && !args[i + 1].startsWith('--') ? args[i + 1] : fallback
}
const here = fileURLToPath(new URL('.', import.meta.url))
const root = resolve(here, '..', arg('dir', 'dist'))
let port = Number(arg('port', 4173))
const open = args.includes('--open')

const TYPES = {
  '.html': 'text/html; charset=utf-8',
  '.js': 'text/javascript; charset=utf-8',
  '.mjs': 'text/javascript; charset=utf-8',
  '.css': 'text/css; charset=utf-8',
  '.json': 'application/json; charset=utf-8',
  '.svg': 'image/svg+xml',
  '.png': 'image/png',
  '.jpg': 'image/jpeg',
  '.jpeg': 'image/jpeg',
  '.webp': 'image/webp',
  '.woff': 'font/woff',
  '.woff2': 'font/woff2',
  '.tle': 'text/plain; charset=utf-8',
  '.txt': 'text/plain; charset=utf-8',
  '.mp4': 'video/mp4',
  '.webm': 'video/webm',
}

if (!existsSync(join(root, 'index.html'))) {
  console.error(`No build found in ${root}. Run "npm run build" first.`)
  process.exit(1)
}

const server = createServer((req, res) => {
  try {
    const url = new URL(req.url ?? '/', 'http://localhost')
    let rel = decodeURIComponent(url.pathname)
    if (rel.endsWith('/')) rel += 'index.html'
    const file = normalize(join(root, rel))
    if (!file.startsWith(root + sep) && file !== root) {
      res.writeHead(403).end('Forbidden')
      return
    }
    if (!existsSync(file) || !statSync(file).isFile()) {
      res.writeHead(404, { 'Content-Type': 'text/plain' }).end('Not found')
      return
    }
    res.writeHead(200, {
      'Content-Type': TYPES[extname(file).toLowerCase()] ?? 'application/octet-stream',
      'Cache-Control': 'no-cache',
    })
    createReadStream(file).pipe(res)
  } catch {
    res.writeHead(400).end('Bad request')
  }
})

function findBrowser() {
  const pf = process.env['ProgramFiles'] ?? 'C:\\Program Files'
  const pf86 = process.env['ProgramFiles(x86)'] ?? 'C:\\Program Files (x86)'
  const local = process.env['LOCALAPPDATA'] ?? ''
  const candidates = [
    join(pf, 'Google', 'Chrome', 'Application', 'chrome.exe'),
    join(pf86, 'Google', 'Chrome', 'Application', 'chrome.exe'),
    join(local, 'Google', 'Chrome', 'Application', 'chrome.exe'),
    join(pf86, 'Microsoft', 'Edge', 'Application', 'msedge.exe'),
    join(pf, 'Microsoft', 'Edge', 'Application', 'msedge.exe'),
  ]
  return candidates.find((p) => p && existsSync(p))
}

function launch(url) {
  const browser = findBrowser()
  if (!browser) {
    console.log(`Open ${url} in a browser and press F11 for full screen.`)
    return
  }
  // a separate profile so the window opens fresh, full screen, without extensions or restore prompts
  const profile = join(process.env['TEMP'] ?? root, 'edi1-showcase-profile')
  const flags = [
    `--user-data-dir=${profile}`,
    '--no-first-run',
    '--no-default-browser-check',
    '--disable-session-crashed-bubble',
    '--disable-features=Translate',
    // laptops with two GPUs: ask Windows for the discrete one (Chrome otherwise picks the integrated GPU)
    '--force-high-performance-gpu',
    '--start-fullscreen',
    '--new-window',
  ]
  spawn(browser, [...flags, url], { detached: true, stdio: 'ignore' }).unref()
  console.log(`Opened ${browser.split(sep).pop()} full screen. Press F11 to leave full screen.`)
}

server.on('error', (e) => {
  if (e.code === 'EADDRINUSE' && port < 4190) {
    port += 1
    server.listen(port, '127.0.0.1')
  } else {
    console.error(e.message)
    process.exit(1)
  }
})
server.listen(port, '127.0.0.1', () => {})
server.on('listening', () => {
  const url = `http://localhost:${port}/`
  console.log(`EDI-1 showcase running at ${url}  (serving ${root})`)
  console.log('Close this window or press Ctrl+C to stop.')
  if (open) launch(url)
})

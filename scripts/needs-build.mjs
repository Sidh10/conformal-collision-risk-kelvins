#!/usr/bin/env node
/**
 * Exit 0 when dist/ is up to date, 1 when it is missing or older than any
 * source file (src/, public/, index.html, vite.config.ts). Used by
 * start-showcase.bat so an edited site is rebuilt before it is shown.
 */
import { existsSync, readdirSync, statSync } from 'node:fs'
import { join, resolve } from 'node:path'
import { fileURLToPath } from 'node:url'

const root = resolve(fileURLToPath(new URL('.', import.meta.url)), '..')
const built = join(root, 'dist', 'index.html')
if (!existsSync(built)) process.exit(1)
const builtAt = statSync(built).mtimeMs

function newest(p) {
  if (!existsSync(p)) return 0
  const st = statSync(p)
  if (!st.isDirectory()) return st.mtimeMs
  return readdirSync(p).reduce((m, n) => Math.max(m, newest(join(p, n))), 0)
}
const src = Math.max(...['src', 'public', 'index.html', 'vite.config.ts'].map((p) => newest(join(root, p))))
process.exit(src > builtAt ? 1 : 0)

import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

// base './' so the built site opens from any folder or static server, offline.
export default defineConfig({
  base: './',
  plugins: [react()],
  worker: { format: 'es' },
  build: { chunkSizeWarningLimit: 1500 },
})

import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import { readFileSync } from 'node:fs'

// https://vite.dev/config/
export default defineConfig({
  plugins: [react(), {
    name: 'public-ui-assets-only',
    apply: 'build',
    generateBundle() {
      for (const fileName of ['favicon.png', 'icons.svg']) {
        this.emitFile({ type: 'asset', fileName, source: readFileSync(new URL(`./public/${fileName}`, import.meta.url)) });
      }
    },
  }],
  // Preserve old source assets on disk, but never ship a predefined model catalog in the APK.
  build: { copyPublicDir: false },
  server: {
    proxy: {
      '/api': {
        target: 'http://localhost:8000',
        changeOrigin: true,
      },
      '/generated_models': {
        target: 'http://localhost:8000',
        changeOrigin: true,
      }
    }
  }
})

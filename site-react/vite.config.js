import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// Static single-page build; every figure loads from public/data.json,
// emitted by src/build_showcase.py from the verified pipeline outputs.
export default defineConfig({
  plugins: [react()],
})

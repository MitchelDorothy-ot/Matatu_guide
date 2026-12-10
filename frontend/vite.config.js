import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// Anything starting with /api is forwarded to Django, so you avoid CORS problems.
export default defineConfig({
  plugins: [react()],
  server: { proxy: { '/api': 'http://127.0.0.1:8000' } },
})
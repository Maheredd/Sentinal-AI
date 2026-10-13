import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import tailwindcss from '@tailwindcss/vite'

export default defineConfig({
  plugins: [react(), tailwindcss()],
  server: {
    proxy: {
      '/login': 'http://127.0.0.1:8000',
      '/alerts': 'http://127.0.0.1:8000',
      '/stats': 'http://127.0.0.1:8000',
      '/healing': 'http://127.0.0.1:8000',
      '/events': 'http://127.0.0.1:8000',
      '/log': 'http://127.0.0.1:8000',
    }
  }
})

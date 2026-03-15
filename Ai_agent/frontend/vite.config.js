import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
  server: {
    port: 3000,
    proxy: {
      '/api': {
        target: 'http://localhost:8000',
        changeOrigin: true,
      },
      '/trading': {
        target: 'http://localhost:8000',
        changeOrigin: true,
      },
      '/market': {
        target: 'http://localhost:8000',
        changeOrigin: true,
      },
      '/analysis': {
        target: 'http://localhost:8000',
        changeOrigin: true,
      },
      '/recommendations': {
        target: 'http://localhost:8000',
        changeOrigin: true,
      },
      '/portfolio': {
        target: 'http://localhost:8000',
        changeOrigin: true,
      },
      '/screener': {
        target: 'http://localhost:8000',
        changeOrigin: true,
      },
      '/prediction': {
        target: 'http://localhost:8000',
        changeOrigin: true,
      },
      '/monitoring': {
        target: 'http://localhost:8000',
        changeOrigin: true,
      },
      '/ws': {
        target: 'ws://localhost:8000',
        ws: true,
      }
    }
  }
})

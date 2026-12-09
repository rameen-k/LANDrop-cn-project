/*
WHAT THIS FILE DOES:
Configures the Vite development server on port 5173 and forwards any request
starting with "/api" to our FastAPI backend running on http://127.0.0.1:8000.

HOW IT WORKS:
When our Vue pages call relative URLs like "/api/v1/auth/login", Vite intercepts
the request and proxies it to port 8000 so cookies work on the same origin.
*/

import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

export default defineConfig({
  plugins: [vue()],
  server: {
    port: 5173,
    proxy: {
      '/api': {
        target: 'http://127.0.0.1:8000',
        changeOrigin: true,
      },
    },
  },
})
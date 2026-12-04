import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  base: '/demograficky-pruvodce/', // adresa na GitHub Pages
  plugins: [react()],
})

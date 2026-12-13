import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

// https://vite.dev/config/
export default defineConfig({
  plugins: [react()],
  base: '/Nsct-test/',
  build: {
    rolldownOptions: {
      external: ['react-bootstrap/css/bootstrap.min.css'],
    },
  },
})
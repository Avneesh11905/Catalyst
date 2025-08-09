import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react-swc'
import path from "path"
import tailwindcss from "@tailwindcss/vite"


export default defineConfig({
  plugins: [
    react(), 
    tailwindcss({
      theme: {
        screens: {
          'mobile': '480px',
          'tablet': '640px',
          'laptop': '1024px',
        },
      },
    })
  ],
  resolve: {
    alias: {
      "@": path.resolve(__dirname, "./src"),
    },
  },
  server: {
    // host: '0.0.0.0',
    port: 3000, 
    allowedHosts: ['localhost'],//,
  },
})

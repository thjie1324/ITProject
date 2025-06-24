import { fileURLToPath, URL } from 'node:url'

import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import vueDevTools from 'vite-plugin-vue-devtools'

// https://vite.dev/config/
export default defineConfig({
  plugins: [
    vue(),
    vueDevTools(),
  ],
  server: {
    // 1. 외부 접속을 위한 호스트 설정
    host: true, 
    // 2. 가상머신 환경에서 파일 변경 감지를 위한 설정
    watch: {
      usePolling: true,
    },
    // 3. ngrok과 같은 외부 호스트의 접속을 허용하는 설정
    allowedHosts: ['*'],
    // 4. /api 요청을 백엔드로 전달하는 프록시 설정
    proxy: {
      '/api': {
        target: 'http://127.0.0.1:8000',
        changeOrigin: true,
      }
    }
  },
  resolve: {
    alias: {
      '@': fileURLToPath(new URL('./src', import.meta.url))
    }
  }
})
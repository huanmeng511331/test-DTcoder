import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

// 开发服务器 :5173；/api 反向代理到 FastAPI :8000，规避跨域（系分 2.2）
export default defineConfig({
  plugins: [vue()],
  server: {
    port: 5173,
    proxy: {
      '/api': {
        // 默认指向本机后端 :8000；端口调整时可用环境变量 VITE_API_TARGET 覆盖
        target: process.env.VITE_API_TARGET || 'http://localhost:8000',
        changeOrigin: true,
      },
    },
  },
})


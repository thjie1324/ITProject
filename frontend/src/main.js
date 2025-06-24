// src/main.js
import { createApp } from 'vue'
import App from './App.vue'
import router from './router' // 라우터 import

const app = createApp(App)

app.use(router) // 앱에 라우터 등록

app.mount('#app')

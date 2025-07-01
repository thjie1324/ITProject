// src/api.js
import axios from 'axios';
import { token } from './store.js'; // store에서 token을 가져옵니다

const apiClient = axios.create({
  baseURL: '/',
  headers: {
    'Content-Type': 'application/json'
  }
});

// 요청 인터셉터
apiClient.interceptors.request.use(config => {
  // --- ▼▼▼ 디버깅용 CCTV 코드 ▼▼▼ ---
  console.log(`[API Interceptor] 요청 보내기 전: ${config.url}`);
  console.log(` > 현재 스토어 토큰 값:`, token.value);
  // --- ▲▲▲▲▲▲▲▲▲▲▲▲▲▲ ---

  if (token.value) {
    config.headers.Authorization = `Bearer ${token.value}`;
    console.log(` > 헤더에 토큰 추가 완료!`);
  } else {
    console.log(` > 토큰이 없어서 헤더를 추가하지 않음.`);
  }
  return config;
}, error => {
  return Promise.reject(error);
});

export default apiClient;
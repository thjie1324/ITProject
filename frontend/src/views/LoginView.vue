<script setup>
import { ref } from 'vue';
import { useRouter } from 'vue-router';
import apiClient from '../api';
import { setToken } from '../store';

const username = ref('');
const password = ref('');
const error = ref(null);
const router = useRouter();

const handleLogin = async () => {
  error.value = null;
  try {
    const params = new URLSearchParams();
    params.append('username', username.value);
    params.append('password', password.value);

    const response = await apiClient.post('/api/token', params, {
      headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
    });
    
    setToken(response.data.access_token);
    router.push('/'); // 로그인 성공 시 대시보드로 이동
  } catch (e) {
    console.error('로그인 실패:', e);
    error.value = '아이디 또는 비밀번호가 올바르지 않습니다.';
  }
};
</script>

<template>
  <div class="login-container">
    <form @submit.prevent="handleLogin" class="login-form">
      <h1>로그인</h1>
      <div class="form-group">
        <label for="username">사용자 이름</label>
        <input type="text" id="username" v-model="username" required>
      </div>
      <div class="form-group">
        <label for="password">비밀번호</label>
        <input type="password" id="password" v-model="password" required>
      </div>
      <p v-if="error" class="error-message">{{ error }}</p>
      <button type="submit">로그인</button>
    </form>
  </div>
</template>

<style scoped>
.login-container { display: flex; align-items: center; justify-content: center; height: 100vh; background-color: #f4f6f9; }
.login-form { width: 350px; padding: 2rem; background: white; border-radius: 12px; box-shadow: 0 4px 20px rgba(0,0,0,0.1); }
h1 { text-align: center; margin-bottom: 1.5rem; }
.form-group { margin-bottom: 1rem; }
label { display: block; margin-bottom: 0.5rem; }
input { width: 100%; padding: 0.75rem; border: 1px solid #ccc; border-radius: 5px; box-sizing: border-box; }
button { width: 100%; padding: 0.75rem; background: #3498db; color: white; border: none; border-radius: 5px; cursor: pointer; font-size: 1rem; }
.error-message { color: #e74c3c; text-align: center; margin-top: 1rem; }
</style>
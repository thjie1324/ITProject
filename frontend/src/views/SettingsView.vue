<script setup>
import { ref, onMounted } from 'vue';
import apiClient from '../api';

const alertEmail = ref('');
const message = ref('');

const fetchSettings = async () => {
  try {
    const response = await apiClient.get('/api/settings/alert-email');
    alertEmail.value = response.data.value || '';
  } catch (error) {
    console.error("설정 로딩 실패:", error);
  }
};

const saveSettings = async () => {
  try {
    await apiClient.post('/api/settings/alert-email', { value: alertEmail.value });
    message.value = '성공적으로 저장되었습니다.';
    setTimeout(() => message.value = '', 3000); // 3초 후 메시지 사라짐
  } catch (error) {
    message.value = '저장에 실패했습니다.';
    console.error("설정 저장 실패:", error);
  }
};

onMounted(fetchSettings);
</script>

<template>
  <div class="settings-container">
    <h1>알림 설정</h1>
    <form @submit.prevent="saveSettings" class="settings-form">
      <div class="form-group">
        <label for="alert-email">위험 로그 알림 수신 이메일</label>
        <p>위험 로그 발생 시, 아래 주소로 알림 메일이 발송됩니다.</p>
        <input type="email" id="alert-email" v-model="alertEmail" placeholder="user@example.com">
      </div>
      <button type="submit">저장하기</button>
      <p v-if="message" class="success-message">{{ message }}</p>
    </form>
  </div>
</template>

<style scoped>
.settings-container { padding: 2rem; max-width: 700px; margin: 0 auto; }
h1 { margin-bottom: 2rem; }
.form-group { margin-bottom: 1.5rem; }
label { font-size: 1.2rem; font-weight: 600; display: block; margin-bottom: 0.5rem; }
p { color: #7f8c8d; margin-top: 0; }
input { width: 100%; padding: 0.75rem; font-size: 1rem; border: 1px solid #ccc; border-radius: 5px; }
button { padding: 0.75rem 1.5rem; background: #27ae60; color: white; border: none; border-radius: 5px; cursor: pointer; font-size: 1rem; }
.success-message { color: #27ae60; margin-top: 1rem; font-weight: bold; }
</style>
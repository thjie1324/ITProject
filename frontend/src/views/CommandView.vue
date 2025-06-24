<script setup>
import { ref } from 'vue';
import apiClient from '../api';

const command = ref('');
const history = ref([]); // { id, command, output, error } 객체를 저장할 배열
const isLoading = ref(false);

const executeCommand = async () => {
  if (!command.value.trim()) return;

  const submittedCommand = command.value;
  isLoading.value = true;
  
  try {
    const response = await apiClient.post('/api/command', { command: submittedCommand });
    history.value.unshift({
      id: Date.now(),
      command: submittedCommand,
      output: response.data.output,
      error: response.data.error,
    });
  } catch (e) {
    const errorMessage = e.response?.data?.detail || '명령 실행 중 알 수 없는 오류가 발생했습니다.';
    history.value.unshift({
      id: Date.now(),
      command: submittedCommand,
      output: '',
      error: errorMessage,
    });
  } finally {
    isLoading.value = false;
    command.value = '';
  }
};
</script>

<template>
  <div class="command-container">
    <h1>원격 명령어 실행</h1>
    <p class="description">서버에서 허용된 명령어를 실행하고 결과를 확인합니다. (예: ls -al, df -h)</p>

    <form @submit.prevent="executeCommand" class="command-form">
      <span class="prompt">$</span>
      <input 
        type="text" 
        v-model="command" 
        placeholder="명령어를 입력하세요..." 
        :disabled="isLoading"
      >
      <button type="submit" :disabled="isLoading">
        {{ isLoading ? '실행 중...' : '실행' }}
      </button>
    </form>

    <div class="history-container">
      <div v-for="item in history" :key="item.id" class="history-item">
        <div class="history-command">> {{ item.command }}</div>
        <pre v-if="item.output" class="history-output">{{ item.output }}</pre>
        <pre v-if="item.error" class="history-error">{{ item.error }}</pre>
      </div>
    </div>
  </div>
</template>

<style scoped>
.command-container { padding: 2rem; }
h1 { font-size: 2rem; margin-bottom: 0.5rem; }
.description { margin-bottom: 2rem; color: #7f8c8d; }

.command-form { display: flex; align-items: center; margin-bottom: 2rem; }
.prompt { font-size: 1.5rem; margin-right: 0.5rem; color: #7f8c8d; }
input { 
  flex-grow: 1;
  font-size: 1.2rem;
  padding: 0.75rem;
  border: 1px solid #ccc;
  border-radius: 5px 0 0 5px;
  font-family: 'Menlo', 'Monaco', 'Consolas', monospace;
}
button {
  padding: 0.75rem 1.5rem;
  font-size: 1.2rem;
  border: 1px solid #3498db;
  background: #3498db;
  color: white;
  border-radius: 0 5px 5px 0;
  cursor: pointer;
}
button:disabled { background: #bdc3c7; border-color: #bdc3c7; }

.history-container {
  background: #2c3e50;
  color: #ecf0f1;
  border-radius: 8px;
  padding: 1rem;
  height: 60vh;
  overflow-y: auto;
  font-family: 'Menlo', 'Monaco', 'Consolas', monospace;
}
.history-item { margin-bottom: 1rem; }
.history-command { color: #1abc9c; font-weight: bold; }
.history-output { white-space: pre-wrap; word-break: break-all; }
.history-error { color: #e74c3c; white-space: pre-wrap; word-break: break-all; }
</style>
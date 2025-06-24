<script setup>
import { ref, onMounted, onUnmounted } from 'vue';
import apiClient from '../api';

const logs = ref([]);
const error = ref(null);
let intervalId = null;

// --- ▼▼▼ 검색 기능 관련 상태 변수 추가 ▼▼▼ ---
const searchTerm = ref(''); // 검색어 입력창과 연결된 변수
const activeKeyword = ref(''); // 실제 API 요청에 사용될 검색어

// --- 데이터 호출 함수 수정 ---
const fetchLogs = async () => {
  try {
    let url = `/api/logs?limit=200`;
    // ▼▼▼ activeKeyword가 있을 경우에만 URL에 추가 ▼▼▼
    if (activeKeyword.value) {
      url += `&keyword=${activeKeyword.value}`;
    }
    const response = await apiClient.get(url);
    logs.value = response.data;
    error.value = null;
  } catch (e) {
    console.error('로그를 가져오는 데 실패했습니다:', e);
    error.value = '로그를 가져오는 데 실패했습니다.';
  }
};

// --- ▼▼▼ 검색 실행 함수 추가 ▼▼▼ ---
const handleSearch = () => {
  activeKeyword.value = searchTerm.value; // 입력된 검색어를 실제 검색 키워드로 확정
  fetchLogs(); // 확정된 키워드로 즉시 로그를 다시 불러옴
};

const formatTimestamp = (timestamp) => {
  return new Date(timestamp).toLocaleString();
};

onMounted(() => {
  fetchLogs();
  intervalId = setInterval(fetchLogs, 3000);
});

onUnmounted(() => {
  if (intervalId) clearInterval(intervalId);
});
</script>

<template>
  <div class="log-viewer-container">
    <h1>실시간 시스템 로그</h1>

    <form @submit.prevent="handleSearch" class="search-form">
      <input 
        type="text" 
        v-model="searchTerm"
        placeholder="로그 내용에서 검색..."
      >
      <button type="submit">검색</button>
    </form>
    
    <div v-if="error" class="error-box">{{ error }}</div>
    <div v-else class="log-list">
      <div v-if="logs.length === 0" class="no-results">
        표시할 로그가 없습니다. (검색 결과가 없거나, 아직 로그가 수집되지 않았습니다)
      </div>
      <div v-for="log in logs" :key="log.id" class="log-entry">
        <span class="timestamp">{{ formatTimestamp(log.timestamp) }}</span>
        <span class="hostname">{{ log.hostname }}</span>
        <span class="message" :class="{ alert: log.is_alert }">{{ log.message }}</span>
      </div>
    </div>
  </div>
</template>

<style scoped>
.log-viewer-container { padding: 2rem; }
h1 { font-size: 2rem; margin-bottom: 1.5rem; }

/* ▼▼▼ 검색 폼 스타일 추가 ▼▼▼ */
.search-form {
  display: flex;
  margin-bottom: 1.5rem;
}
.search-form input {
  flex-grow: 1;
  padding: 0.75rem;
  font-size: 1rem;
  border: 1px solid #ccc;
  border-radius: 5px 0 0 5px;
}
.search-form button {
  padding: 0.75rem 1.5rem;
  border: 1px solid #3498db;
  background: #3498db;
  color: white;
  border-radius: 0 5px 5px 0;
  cursor: pointer;
  font-size: 1rem;
}

.log-list { background: #2c3e50; color: #ecf0f1; font-family: 'Menlo', 'Monaco', 'Consolas', monospace; font-size: 0.9rem; border-radius: 8px; padding: 1rem; height: 68vh; overflow-y: scroll; }
.log-entry { display: flex; padding: 0.25rem 0.5rem; border-bottom: 1px solid #34495e; align-items: baseline; }
.log-entry:last-child { border-bottom: none; }
.timestamp { color: #95a5a6; margin-right: 1rem; white-space: nowrap; }
.hostname { color: #1abc9c; margin-right: 1rem; font-weight: 600; }
.message { color: #ecf0f1; white-space: pre-wrap; word-break: break-all; }
.message.alert { color: #e74c3c; font-weight: bold; } /* ▼▼▼ 위험 로그 스타일 추가 ▼▼▼ */
.no-results { text-align: center; padding: 3rem; color: #95a5a6; }
</style>
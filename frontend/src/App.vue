<script setup>
import { ref, onMounted, onUnmounted } from 'vue';
import { useRouter } from 'vue-router';
import { logout, isLoggedIn } from './store';
import apiClient from './api';

const router = useRouter();

// --- ▼▼▼ 1. 이모티콘(icon) 속성 제거 ▼▼▼ ---
const menuItems = [
  { name: '대시보드', to: '/' },
  { name: '로그', to: '/logs' },
  { name: '명령 실행', to: '/command' },
  { name: '설정', to: '/settings' },
];

// --- ▼▼▼ 2. 사이드바 상태 관리를 위한 변수와 함수 추가 ▼▼▼ ---
const isSidebarCollapsed = ref(false);

const toggleSidebar = () => {
  isSidebarCollapsed.value = !isSidebarCollapsed.value;
};

// --- 로그아웃 로직 ---
const handleLogout = () => {
  logout();
  router.push('/login');
};

// --- 알림 관련 로직 (기존과 동일) ---
const alerts = ref([]);
let alertIntervalId = null;
const fetchAlerts = async () => { /* ... */ };
const dismissAlert = async (logId) => { /* ... */ };
onMounted(() => { /* ... */ });
onUnmounted(() => { /* ... */ });
</script>

<template>
  <div id="app-layout" :class="{ 'sidebar-collapsed': isSidebarCollapsed }">
    <template v-if="isLoggedIn">
      <aside class="sidebar">
        <div class="sidebar-header">
          <h2> 모니터링 서버 </h2>
        </div>
        <nav class="sidebar-nav">
          <router-link v-for="item in menuItems" :key="item.name" :to="item.to">
            <span class="label">{{ item.name }}</span>
          </router-link>
        </nav>
        <div class="sidebar-footer">
          <button @click="handleLogout" class="logout-btn">
            <span class="icon">🚪</span>
            <span class="label">로그아웃</span>
          </button>
        </div>
      </aside>

      <div v-if="alerts.length > 0" class="alert-container">
        </div>
    </template>
    
    <main class="content-area">
      <button v-if="isLoggedIn" @click="toggleSidebar" class="sidebar-toggle-btn">
        {{ isSidebarCollapsed ? '›' : '‹' }}
      </button>
      <router-view />
    </main>
  </div>
</template>

<style scoped>
#app-layout {
  display: flex;
  height: 100vh;
  background-color: #f4f6f9;
  font-family: 'Pretendard', sans-serif;
  /* ▼▼▼ 2. 사이드바 너비 변화에 애니메이션 효과 추가 ▼▼▼ */
  transition: padding-left 0.3s ease;
}

/* 사이드바 스타일 */
.sidebar {
  width: 240px;
  background-color: #2c3e50;
  color: #ecf0f1;
  display: flex;
  flex-direction: column;
  flex-shrink: 0;
  /* ▼▼▼ 2. 사이드바 위치 및 애니메이션 효과 추가 ▼▼▼ */
  transition: margin-left 0.3s ease;
  position: fixed;
  left: 0;
  top: 0;
  height: 100%;
  z-index: 100;
}

.sidebar-nav {
  flex-grow: 1;
  padding: 1rem 0;
  /* ▼▼▼ 이 두 줄을 추가하면, 메뉴 아이템들이 세로로 정렬됩니다. ▼▼▼ */
  display: flex;
  flex-direction: column;
}

.sidebar-nav a {
  display: flex;
  align-items: center;
  padding: 0.9rem 2.5rem; /* 아이콘이 사라졌으니 텍스트 정렬을 위해 여백 조정 */
  color: #bdc3c7;
  text-decoration: none;
  font-size: 1.1rem;
  font-weight: 500; /* 600에서 500으로 변경하여 조금 더 부드럽게 */
  transition: background-color 0.2s, color 0.2s;
}

.sidebar-header {
  padding: 1.5rem;
  border-bottom: 1px solid #34495e;
  text-align: center; 
}

.sidebar-collapsed .sidebar {
  margin-left: -240px; 
}

/* 메인 콘텐츠 영역 스타일 */
.content-area {
  flex-grow: 1;
  overflow-y: auto;
  position: relative;
  margin-left: 240px; 
  transition: margin-left 0.3s ease;
  padding: 2rem;
}

.sidebar-collapsed .content-area {
  margin-left: 0;
}

.sidebar-toggle-btn {
  position: fixed;
  left: 240px;
  top: 50%;
  transform: translateY(-50%);
  width: 25px;
  height: 50px;
  background-color: #34495e;
  color: white;
  border: none;
  border-radius: 0 5px 5px 0;
  cursor: pointer;
  z-index: 99;
  font-size: 1.5rem;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: left 0.3s ease;
}
.sidebar-collapsed .sidebar-toggle-btn {
  left: 0; 
}

.alert-container {
  position: absolute; 
  top: 20px;
  right: 20px;
  z-index: 1000;
  width: 350px;
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.alert-item {
  background: rgba(231, 76, 60, 0.5); 
  backdrop-filter: blur(5px); 
  border: 1px solid rgba(231, 76, 60, 0.2); 
  color: white;
  padding: 1rem;
  border-radius: 8px;
  box-shadow: 0 4px 10px rgba(0,0,0,0.2);
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 1rem; /* 알림이 여러개일 때 간격 */
}

.alert-content {
  flex-grow: 1;
}

.alert-title {
  font-weight: 700;
  font-size: 1.1rem;
}

.alert-message {
  margin: 0.5rem 0 0 0;
  font-size: 0.9rem;
  word-break: break-all;
}

.dismiss-btn {
  background: none;
  border: none;
  color: white;
  font-size: 1.5rem;
  cursor: pointer;
  padding: 0 0 0 1rem;
  line-height: 1;
  opacity: 0.7;
}

.dismiss-btn:hover {
  opacity: 1;
}

/* Vue 트랜지션 효과 */
.alert-enter-active,
.alert-leave-active {
  transition: all 0.5s ease;
}

.alert-enter-from,
.alert-leave-to {
  opacity: 0;
  transform: translateX(30px);
}
</style>
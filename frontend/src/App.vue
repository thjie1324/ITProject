<script setup>
import { ref, onMounted, onUnmounted } from 'vue';
import { useRouter } from 'vue-router';
import { logout, isLoggedIn } from './store';
import apiClient from './api';

const router = useRouter();
const alerts = ref([]); // 활성화된 알림 목록을 저장할 변수
let alertIntervalId = null;

const handleLogout = () => {
  logout();
  router.push('/login');
};

// 백엔드에 새로운 '경고' 로그가 있는지 확인하는 함수
const fetchAlerts = async () => {
  if (!isLoggedIn.value) return; // 로그아웃 상태에서는 실행하지 않음

  try {
    const response = await apiClient.get('/api/alerts/latest?limit=5'); // 최근 5개 경고만 가져오기
    // 현재 화면에 없는 새로운 알림만 추가
    response.data.forEach(newAlert => {
      if (!alerts.value.some(existingAlert => existingAlert.id === newAlert.id)) {
        alerts.value.unshift(newAlert); // 새 알림을 목록 맨 앞에 추가
      }
    });
  } catch (e) {
    console.error('경고 데이터를 가져오는 데 실패했습니다:', e);
  }
};

// 알림창의 'X' 버튼을 누르면 해당 알림을 목록에서 제거
const dismissAlert = (alertId) => {
  alerts.value = alerts.value.filter(alert => alert.id !== alertId);
};

// 페이지가 로드되면 5초마다 새로운 경고가 있는지 확인 시작
onMounted(() => {
  alertIntervalId = setInterval(fetchAlerts, 5000);
});

// 페이지를 떠나면 확인 중지 (메모리 누수 방지)
onUnmounted(() => {
  if (alertIntervalId) clearInterval(alertIntervalId);
});
</script>

<template>
  <div id="app-layout">
    <header v-if="isLoggedIn" class="app-header">
      <nav>
        <router-link to="/">대시보드</router-link>
        <router-link to="/logs">로그</router-link>
        <router-link to="/command">명령 실행</router-link>
        <router-link to="/settings">설정</router-link> 
      </nav>
      <button @click="handleLogout" class="logout-btn">로그아웃</button>
    </header>
    
    <div class="alert-container">
      <transition-group name="alert">
        <div v-for="alert in alerts" :key="alert.id" class="alert-item">
          <div class="alert-content">
            <span class="alert-title">🚨 위험 로그 감지</span>
            <p class="alert-message">{{ alert.message }}</p>
          </div>
          <button @click="dismissAlert(alert.id)" class="dismiss-btn">×</button>
        </div>
      </transition-group>
    </div>

    <main class="app-content">
      <router-view />
    </main>
  </div>
</template>

<style scoped>
/* ... 기존 app-header, nav, logout-btn 등의 스타일은 그대로 ... */

/* ▼▼▼ 알림창 관련 스타일 전체 추가 ▼▼▼ */
.alert-container {
  position: fixed;
  top: 80px; /* 헤더 높이(60px) 아래에 위치 */
  right: 20px;
  z-index: 1000;
  width: 350px;
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.alert-item {
  background-color: #c0392b;
  color: white;
  padding: 1rem;
  border-radius: 8px;
  box-shadow: 0 4px 10px rgba(0,0,0,0.2);
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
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

#app-layout { display: flex; flex-direction: column; height: 100vh; font-family: 'Pretendard', sans-serif; }
.app-header { display: flex; justify-content: space-between; align-items: center; padding: 0 2rem; background-color: #ffffff; border-bottom: 1px solid #e0e0e0; box-shadow: 0 2px 4px rgba(0,0,0,0.05); height: 60px; }
nav { display: flex; gap: 1.5rem; }
nav a { text-decoration: none; color: #34495e; font-size: 1.1rem; font-weight: 600; padding: 20px 0; border-bottom: 2px solid transparent; }
nav a.router-link-exact-active { color: #3498db; border-bottom-color: #3498db; }
.logout-btn { padding: 0.5rem 1rem; background: #e74c3c; color: white; border: none; border-radius: 5px; cursor: pointer; font-weight: 600; }
.app-content { flex-grow: 1; background-color: #f4f6f9; overflow-y: auto; }
</style>
<script setup>
import { ref, onMounted, onUnmounted } from 'vue';
import UsageDoughnutChart from '../components/UsageDoughnutChart.vue';
import MetricEChart from '../components/MetricEChart.vue';
import apiClient from '../api';
// import { logout } from '../store';  transfer function to App.vue
// import router from '../router';

// --- Reactive State ---
const cpuUsage = ref(0.0);
const memoryInfo = ref({ percent: 0.0, used: 0, total: 0 });
const diskInfo = ref({ percent: 0.0, used: 0, total: 0, mountpoint: '/' }); // ▼▼▼ 디스크 정보 변수 추가 ▼▼▼
const lastUpdated = ref('N/A');
const error = ref(null);
let intervalId = null; // setInterval ID를 저장할 변수

// --- Helper Functions ---
const toGb = (bytes) => (bytes / (1024 ** 3)).toFixed(2);

// --- API Fetching ---
const fetchCpuUsage = () => apiClient.get('/api/metrics/cpu/latest');
const fetchMemoryUsage = () => apiClient.get('/api/metrics/memory/latest');
const fetchDiskUsage = () => apiClient.get('/api/metrics/disk/latest'); // ▼▼▼ 디스크 API 호출 함수 추가 ▼▼▼

const fetchAllMetrics = async () => {
  try {
    // 세 개의 API 호출을 동시에 실행
    const [cpuResponse, memoryResponse, diskResponse] = await Promise.all([
      fetchCpuUsage(),
      fetchMemoryUsage(),
      fetchDiskUsage() // ▼▼▼ 디스크 API 호출 추가 ▼▼▼
    ]);
    
    cpuUsage.value = cpuResponse.data.usage;
    memoryInfo.value = memoryResponse.data;
    diskInfo.value = diskResponse.data; // ▼▼▼ 디스크 데이터 업데이트 추가 ▼▼▼

    lastUpdated.value = new Date(cpuResponse.data.timestamp).toLocaleTimeString();
    error.value = null;
  } catch (e) {
    console.error('데이터를 가져오는 데 실패했습니다:', e);
    error.value = '데이터를 가져오거나 인증에 실패했습니다. 다시 로그인해주세요.';
    if (e.response && e.response.status === 401) {
      handleLogout();
    }
  }
};

// const handleLogout = () => {
//   logout();
//   router.push('/login');
// };

// --- Lifecycle Hooks ---
onMounted(() => {
  fetchAllMetrics();
  intervalId = setInterval(fetchAllMetrics, 2000);
});

// 컴포넌트가 언마운트(사라질 때) 인터벌을 정리하여 메모리 누수 방지
onUnmounted(() => {
  if (intervalId) {
    clearInterval(intervalId);
  }
});
</script>

<template>
  <main>
    <div v-if="error" class="error-box">{{ error }}</div>

    <div v-else class="metrics-container">
      <div class="metric-card">
        <h2>CPU</h2>
        <div class="metric-value cpu">{{ cpuUsage.toFixed(1) }}<span class="unit">%</span></div>
        <div class="chart-wrapper">
          <UsageDoughnutChart :percent="cpuUsage" chart-color="#27ae60" />
        </div>
      </div>

      <div class="metric-card">
        <h2>Memory</h2>
        <div class="metric-value memory">{{ memoryInfo.percent.toFixed(1) }}<span class="unit">%</span></div>
        <div class="metric-detail">{{ toGb(memoryInfo.used) }} GB / {{ toGb(memoryInfo.total) }} GB</div>
        <div class="chart-wrapper">
          <UsageDoughnutChart :percent="memoryInfo.percent" chart-color="#2980b9" />
        </div>
      </div>
      
      <div class="metric-card">
        <h2>Disk ({{ diskInfo.mountpoint }})</h2>
        <div class="metric-value disk">{{ diskInfo.percent.toFixed(1) }}<span class="unit">%</span></div>
        <div class="metric-detail">{{ toGb(diskInfo.used) }} GB / {{ toGb(diskInfo.total) }} GB</div>
        <div class="chart-wrapper">
          <UsageDoughnutChart :percent="diskInfo.percent" chart-color="#8e44ad" />
        </div>
      </div>
    </div>

    <div class="charts-container">
       <MetricEChart 
         title="CPU 사용량 추이 (최근 10분)"
         api-endpoint="/api/metrics/cpu/history?minutes_ago=10"
         metric-key="usage"
         unit="%"
       />
       <MetricEChart 
         title="메모리 사용량 추이 (최근 10분)"
         api-endpoint="/api/metrics/memory/history?minutes_ago=10"
         metric-key="percent"
         unit="%"
       />
    </div>

    <p class="timestamp">
      마지막 업데이트: {{ lastUpdated }}
    </p>
  </main>
</template>

<style scoped>
.logout-btn {
  position: absolute;
  top: 1rem;
  right: 1rem;
  padding: 0.5rem 1rem;
  background: #e74c3c;
  color: white;
  border: none;
  border-radius: 5px;
  cursor: pointer;
  font-weight: 600;
}

main {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 100vh;
  font-family: "Pretendard", sans-serif;
  color: #34495e;
  background-color: #f4f6f9;
  text-align: center;
}

h1 {
  font-size: 2.5rem;
  font-weight: 600;
  color: #2c3e50;
  margin-bottom: 3rem;
}

.metrics-container {
  display: flex;
  gap: 2rem; /* 카드 사이의 간격 */
}

.metric-card {
  /* background: white; */
  background: rgba(255, 255, 255, 0.25); 
  backdrop-filter: blur(10px); 
  border: 1px solid rgba(255, 255, 255, 0.18);

  padding: 2rem;
  border-radius: 12px;
  box-shadow: 0 8px 32px 0 rgba(31, 38, 135, 0.37);
  min-width: 250px;
}

.metric-card h2 {
  margin-top: 0;
  font-size: 1.5rem;
  color: #7f8c8d;
}

.metric-value {
  font-size: 5rem;
  font-weight: 700;
  line-height: 1;
}

.metric-value .unit {
  font-size: 2rem;
  font-weight: 500;
  margin-left: 0.5rem;
}

.cpu { color: #27ae60; }
.memory { color: #2980b9; }
.disk { color: #8e44ad; }

.metric-detail {
  font-size: 1rem;
  color: #34495e;
  margin-top: 0.5rem;
}

.chart-wrapper {
  margin-top: 1.5rem;
  height: 150px; /* 차트의 높이를 지정 */
}

.timestamp {
  margin-top: 3rem;
  font-size: 1rem;
  color: #95a5a6;
}

.error-box {
  font-size: 1.5rem;
  color: #e74c3c;
  border: 2px solid #e74c3c;
  padding: 1rem 1.5rem;
  border-radius: 8px;
}

.charts-container {
  display: grid;
  grid-template-columns: 1fr 1fr; /* 2개의 컬럼으로 나눔 */
  gap: 2rem;
  width: 100%;
  max-width: 1200px;
  margin-top: 2rem;
}
</style>
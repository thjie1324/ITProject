<script setup>
import { ref, onMounted, onUnmounted } from 'vue'; // reactive 대신 ref 사용
import { Line } from 'vue-chartjs';
import { Chart as ChartJS, CategoryScale, LinearScale, PointElement, LineElement, Title, Tooltip, Legend } from 'chart.js';
import apiClient from '../api';

ChartJS.register(CategoryScale, LinearScale, PointElement, LineElement, Title, Tooltip, Legend);

const props = defineProps({
  title: String,
  apiEndpoint: String,
  metricKey: String,
  unit: String,
  chartColor: String,
});

// reactive 대신 ref로 chartData 전체를 관리
const chartData = ref({
  labels: [],
  datasets: [
    {
      label: props.title,
      backgroundColor: props.chartColor,
      borderColor: props.chartColor,
      data: [],
      tension: 0.1,
      pointRadius: 2,
    },
  ],
});

const chartOptions = ref({
  responsive: true,
  maintainAspectRatio: false,
  scales: {
    y: {
      beginAtZero: true,
      ticks: {
        callback: (value) => `${value}${props.unit}`
      }
    },
    x: {
      ticks: {
        maxRotation: 0,
        minRotation: 0,
        autoSkip: true,
        maxTicksLimit: 10
      }
    }
  },
  plugins: {
    legend: {
      display: false,
    },
  },
});

let intervalId = null;

const fetchData = async () => {
  try {
    const response = await apiClient.get(props.apiEndpoint);
    const data = response.data;

    if (!Array.isArray(data)) return;

    const newLabels = data.map(item => new Date(item.timestamp).toLocaleTimeString('ko-KR'));
    const newData = data.map(item => item[props.metricKey]);

    // ▼▼▼ 여기가 핵심! 데이터 객체 전체를 새로 할당하여 Vue에 변경을 확실히 알림 ▼▼▼
    chartData.value = {
      labels: newLabels,
      datasets: [
        {
          ...chartData.value.datasets[0], // 기존 스타일 설정은 유지
          data: newData,
        },
      ],
    };

  } catch (error) {
    console.error(`Error fetching ${props.title}:`, error);
  }
};

onMounted(() => {
  fetchData();
  intervalId = setInterval(fetchData, 10000);
});

onUnmounted(() => {
  if (intervalId) clearInterval(intervalId);
});
</script>

<template>
  <div class="line-chart-container">
    <h3>{{ title }}</h3>
    <Line :data="chartData" :options="chartOptions" />
  </div>
</template>

<style scoped>
.line-chart-container {
  height: 300px;
  background: white;
  padding: 1.5rem;
  border-radius: 12px;
  box-shadow: 0 4px 15px rgba(0, 0, 0, 0.05);
}
h3 {
  margin-top: 0;
  text-align: left;
}
</style>
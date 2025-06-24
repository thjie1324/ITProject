<script setup>
import { computed } from 'vue';
import { Doughnut } from 'vue-chartjs';
import { Chart as ChartJS, ArcElement, Tooltip, Legend } from 'chart.js';

ChartJS.register(ArcElement, Tooltip, Legend);

// 이 컴포넌트는 'percent'라는 이름으로 숫자 데이터를 받습니다.
const props = defineProps({
  percent: {
    type: Number,
    required: true,
  },
  chartColor: {
    type: String,
    default: '#27ae60' // 기본 색상
  }
});

// Chart.js가 요구하는 데이터 형식에 맞게 가공합니다.
const chartData = computed(() => ({
  labels: ['사용 중', '여유'],
  datasets: [
    {
      backgroundColor: [props.chartColor, '#ecf0f1'],
      data: [props.percent, 100 - props.percent],
      borderColor: 'transparent', // 테두리 없음
      cutout: '80%', // 도넛 두께 조절
    },
  ],
}));

// 차트 옵션 설정
const chartOptions = {
  responsive: true,
  maintainAspectRatio: false,
  plugins: {
    legend: {
      display: false, // 하단 범례 숨기기
    },
  },
};
</script>

<template>
  <Doughnut :data="chartData" :options="chartOptions" />
</template>
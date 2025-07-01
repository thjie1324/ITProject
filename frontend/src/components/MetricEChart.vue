<script setup>
import { ref, onMounted, onUnmounted } from 'vue';
import { use } from 'echarts/core';
import { CanvasRenderer } from 'echarts/renderers';
import { LineChart, ScatterChart } from 'echarts/charts'; // ScatterChart 추가
import { TitleComponent, TooltipComponent, GridComponent, LegendComponent } from 'echarts/components'; // LegendComponent 추가
import VChart from 'vue-echarts';
import apiClient from '../api';

// 필요한 ECharts 컴포넌트 등록
use([ CanvasRenderer, LineChart, ScatterChart, TitleComponent, TooltipComponent, GridComponent, LegendComponent ]);

const props = defineProps({
  title: String,
  apiEndpoint: String,
  metricKey: String,
  unit: String,
  chartColor: String,
});

const option = ref({});
let intervalId = null;

const fetchData = async () => {
  try {
    const response = await apiClient.get(props.apiEndpoint);
    const data = response.data;
    if (!Array.isArray(data) || data.length === 0) return;

    const newLabels = data.map(item => new Date(item.timestamp).toLocaleTimeString('ko-KR'));
    
    // --- 2개의 데이터 시리즈 생성 ---
    // 1. 모든 데이터를 위한 '선' 시리즈 데이터
    const lineData = data.map(item => item[props.metricKey]);
    
    // 2. '이상 징후' 데이터만으로 이루어진 '점' 시리즈 데이터
    //    정상 데이터는 null로 처리하여 점을 찍지 않음
    const anomalyData = data.map(item => item.is_anomaly ? item[props.metricKey] : null);

    // ECharts 옵션 객체 업데이트
    option.value = {
      title: { text: props.title, textStyle: { fontWeight: 'normal', fontSize: 16 }, left: 'center' },
      tooltip: { trigger: 'axis' },
      legend: { // 범례 표시
        data: ['정상', '이상 징후'],
        bottom: 0,
      },
      grid: { left: '3%', right: '4%', bottom: '10%', containLabel: true },
      xAxis: {
        type: 'category',
        boundaryGap: false,
        data: newLabels,
      },
      yAxis: {
        type: 'value',
        axisLabel: { formatter: `{value} ${props.unit}` },
        min: 0,
      },
      // ▼▼▼ 두 개의 시리즈를 함께 정의 ▼▼▼
      series: [
        {
          name: '정상', // 범례에 표시될 이름
          data: lineData,
          type: 'line',
          smooth: true,
          showSymbol: false, // 평소에는 점을 숨김
          lineStyle: { color: props.chartColor },
        },
        {
          name: '이상 징후', // 범례에 표시될 이름
          data: anomalyData,
          type: 'scatter', // '점' 그래프
          symbolSize: 6,
          itemStyle: {
            color: '#e74c3c', // 빨간색
            shadowColor: 'rgba(231, 76, 60, 0.5)',
            shadowBlur: 10
          }
        }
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
  <div class="echart-container">
    <v-chart class="chart" :option="option" autoresize />
  </div>
</template>

<style scoped>
.echart-container {
  height: 350px;
  background: white;
  padding: 1.5rem;
  border-radius: 12px;
  box-shadow: 0 4px 15px rgba(0, 0, 0, 0.05);
}
.chart {
  height: 100%;
  width: 100%;
}
h3 {
  margin-top: 0;
  text-align: left;
}
</style>
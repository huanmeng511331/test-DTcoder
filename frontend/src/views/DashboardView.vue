<script setup>
import { onBeforeUnmount, onMounted, ref } from 'vue'
import * as echarts from 'echarts'
import { getStatistics } from '../api/hazard'

const loading = ref(false)
const stats = ref(null)
const failed = ref(false)

const statusRef = ref(null)
const levelRef = ref(null)
const typeRef = ref(null)
const trendRef = ref(null)

const STATUS_COLORS = { 待审核: '#e6a23c', 整改中: '#409eff', 待验收: '#909399', 已关闭: '#67c23a', 超期未整改: '#f56c6c' }
let charts = []

function renderCharts() {
  charts.forEach((chart) => chart.dispose())
  charts = []

  const levelChart = echarts.init(levelRef.value)
  levelChart.setOption({
    title: { text: '等级分布', left: 'center', textStyle: { fontSize: 14 } },
    tooltip: {},
    xAxis: { type: 'category', data: ['一般', '较大', '重大'] },
    yAxis: { type: 'value', minInterval: 1 },
    series: [
      {
        type: 'bar',
        barWidth: '40%',
        data: stats.value.by_level['一般'] !== undefined
          ? [
              { value: stats.value.by_level['一般'], itemStyle: { color: '#909399' } },
              { value: stats.value.by_level['较大'], itemStyle: { color: '#e6a23c' } },
              { value: stats.value.by_level['重大'], itemStyle: { color: '#f56c6c' } },
            ]
          : [],
        label: { show: true, position: 'top' },
      },
    ],
  })
  charts.push(levelChart)

  const typeChart = echarts.init(typeRef.value)
  typeChart.setOption({
    title: { text: '类型分布', left: 'center', textStyle: { fontSize: 14 } },
    tooltip: { trigger: 'item', formatter: '{b}：{c}（{d}%）' },
    legend: { bottom: 0 },
    series: [
      {
        type: 'pie',
        radius: ['35%', '60%'],
        center: ['50%', '45%'],
        data: Object.entries(stats.value.by_type).map(([name, value]) => ({ name, value })),
        label: { formatter: '{b}: {c}' },
      },
    ],
  })
  charts.push(typeChart)

  const trendChart = echarts.init(trendRef.value)
  trendChart.setOption({
    title: { text: '近 7 日趋势', left: 'center', textStyle: { fontSize: 14 } },
    tooltip: { trigger: 'axis' },
    legend: { bottom: 0 },
    grid: { top: 40, left: 40, right: 24, bottom: 60 },
    xAxis: { type: 'category', data: stats.value.trend.map((point) => point.date.slice(5)) },
    yAxis: { type: 'value', minInterval: 1 },
    series: [
      { name: '新增', type: 'line', smooth: true, data: stats.value.trend.map((point) => point.new) },
      { name: '关闭', type: 'line', smooth: true, data: stats.value.trend.map((point) => point.closed) },
    ],
  })
  charts.push(trendChart)
}

async function fetchData() {
  loading.value = true
  failed.value = false
  try {
    const { data } = await getStatistics()
    stats.value = data
    renderCharts()
  } catch (err) {
    stats.value = null
    failed.value = true
  } finally {
    loading.value = false
  }
}

function onResize() {
  charts.forEach((chart) => chart.resize())
}

onMounted(() => {
  fetchData()
  window.addEventListener('resize', onResize)
})

onBeforeUnmount(() => {
  window.removeEventListener('resize', onResize)
  charts.forEach((chart) => chart.dispose())
  charts = []
})
</script>

<template>
  <div v-loading="loading">
    <el-row :gutter="14" class="cards">
      <el-col v-for="key in ['待审核', '整改中', '待验收', '已关闭', '超期未整改']" :key="key" :span="4" :offset="key === '待审核' ? 2 : 0">
        <el-card shadow="hover" class="stat-card">
          <div class="stat-value" :style="{ color: STATUS_COLORS[key] }">
            {{ key === '超期未整改' ? (stats ? stats.overdue_count : '—') : (stats ? stats.by_status[key] : '—') }}
          </div>
          <div class="stat-label">{{ key }}</div>
        </el-card>
      </el-col>
    </el-row>

    <el-row v-if="stats" :gutter="14">
      <el-col :span="12">
        <el-card shadow="never" class="chart-card"><div ref="levelRef" class="chart" /></el-card>
      </el-col>
      <el-col :span="12">
        <el-card shadow="never" class="chart-card"><div ref="typeRef" class="chart" /></el-card>
      </el-col>
    </el-row>
    <el-row v-if="stats">
      <el-col :span="24">
        <el-card shadow="never" class="chart-card"><div ref="trendRef" class="chart chart-wide" /></el-card>
      </el-col>
    </el-row>

    <el-empty v-if="!stats && !loading && !failed" description="暂无统计数据" />
    <el-result
      v-if="failed && !loading"
      icon="error"
      title="加载失败"
      sub-title="统计数据加载失败，请稍后重试"
    >
      <template #extra>
        <el-button type="primary" @click="fetchData">重试</el-button>
      </template>
    </el-result>
  </div>
</template>

<style scoped>
.cards {
  margin-bottom: 14px;
}

.stat-card {
  text-align: center;
}

.stat-value {
  font-size: 30px;
  font-weight: 700;
}

.stat-label {
  margin-top: 4px;
  color: #909399;
  font-size: 13px;
}

.chart-card {
  margin-bottom: 14px;
}

.chart {
  height: 280px;
}

.chart-wide {
  height: 240px;
}
</style>


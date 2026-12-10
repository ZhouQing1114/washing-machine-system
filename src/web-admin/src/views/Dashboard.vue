<template>
  <div class="dashboard">
    <header class="topbar">
      <h1>宿舍共享洗衣机 · 实时监控大屏</h1>
      <div class="topbar-right">
        <el-tag :type="wsConnected ? 'success' : 'danger'" effect="dark" size="large">
          {{ wsConnected ? '实时推送已连接' : '推送断开，重连中' }}
        </el-tag>
        <el-tag v-if="usingMock" type="warning" effect="dark" size="large">后端未连接，展示演示数据</el-tag>
        <span class="clock">{{ nowText }}</span>
      </div>
    </header>

    <section class="stats">
      <div class="stat" v-for="s in stats" :key="s.label">
        <div class="stat-value" :style="{ color: s.color }">{{ s.value }}</div>
        <div class="stat-label">{{ s.label }}</div>
      </div>
    </section>

    <section class="grid">
      <div
        v-for="d in devices"
        :key="d.deviceNo"
        class="card device-card"
        :class="{ 'is-active': d.deviceNo === selectedNo }"
        @click="selectDevice(d.deviceNo)"
      >
        <div class="dc-head">
          <span class="dot" :style="{ background: stateColor(d.runState) }"></span>
          <span class="dc-no">{{ d.deviceNo }}</span>
          <span class="dc-online" :class="d.onlineStatus === 1 ? 'on' : 'off'">
            {{ d.onlineStatus === 1 ? '在线' : '离线' }}
          </span>
        </div>
        <div class="dc-name">{{ d.building }} {{ d.room }}</div>
        <div class="dc-state" :style="{ color: stateColor(d.runState) }">{{ stateText(d.runState) }}</div>
        <div class="dc-remain">{{ remainText(d) }}</div>
      </div>
    </section>

    <section class="charts">
      <div class="card chart-card">
        <h3>全楼设备状态分布</h3>
        <div ref="pieRef" class="chart"></div>
      </div>
      <div class="card chart-card">
        <h3>{{ selectedNo }} 电流 / 功率时序</h3>
        <div ref="lineRef" class="chart"></div>
      </div>
      <div class="card chart-card">
        <h3>{{ selectedNo }} 近 24 小时状态时长</h3>
        <div ref="barRef" class="chart"></div>
      </div>
    </section>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import * as echarts from 'echarts'
import axios from 'axios'

/* ---------------- 常量：与后端 RunState 枚举保持一致 ---------------- */
const STATE_TEXT = { 0: '空闲', 1: '洗涤', 2: '脱水', 3: '结束待取件', 4: '故障' }
const STATE_COLOR = {
  0: '#2E8B57',
  1: '#2E75B6',
  2: '#C1743A',
  3: '#D9A441',
  4: '#C0504D'
}
const POLL_MS = 30000
const WS_RETRY_MS = 3000

/* ---------------- 响应式状态 ---------------- */
const pieRef = ref(null)
const lineRef = ref(null)
const barRef = ref(null)

const devices = ref([])
const selectedNo = ref('')
const wsConnected = ref(false)
const usingMock = ref(false)
const nowText = ref('')

let pieChart = null
let lineChart = null
let barChart = null
let ws = null
let wsTimer = null
let pollTimer = null
let clockTimer = null
let manualClosed = false

/* ---------------- 视图工具 ---------------- */
const stateText = (code) => STATE_TEXT[code] ?? '未知'
const stateColor = (code) => STATE_COLOR[code] ?? '#909399'

const remainText = (d) => {
  if (d.runState !== 1 && d.runState !== 2) return '—'
  const sec = Number(d.remainingSec || 0)
  if (sec <= 0) return '剩余时间未知'
  const m = Math.floor(sec / 60)
  const s = sec % 60
  return `剩余 ${m} 分 ${String(s).padStart(2, '0')} 秒`
}

const pad = (n) => String(n).padStart(2, '0')
const fmtTime = (t) => {
  const d = new Date(t)
  if (Number.isNaN(d.getTime())) return String(t ?? '')
  return `${pad(d.getHours())}:${pad(d.getMinutes())}:${pad(d.getSeconds())}`
}
const fmtDateTime = (t) => {
  const d = new Date(t)
  if (Number.isNaN(d.getTime())) return String(t ?? '')
  return `${d.getMonth() + 1}-${pad(d.getDate())} ${pad(d.getHours())}:${pad(d.getMinutes())}`
}

/* ---------------- 顶部统计 ---------------- */
const stats = computed(() => {
  const total = devices.value.length
  const idle = devices.value.filter((d) => d.runState === 0).length
  const busy = devices.value.filter((d) => d.runState === 1 || d.runState === 2).length
  const fault = devices.value.filter((d) => d.runState === 4).length
  const offline = devices.value.filter((d) => d.onlineStatus !== 1).length
  return [
    { label: '设备总数', value: total, color: '#303133' },
    { label: '空闲', value: idle, color: STATE_COLOR[0] },
    { label: '使用中', value: busy, color: STATE_COLOR[1] },
    { label: '故障', value: fault, color: STATE_COLOR[4] },
    { label: '离线', value: offline, color: '#909399' }
  ]
})

/* ---------------- 演示兜底数据：后端没起时保证大屏不空白 ---------------- */
const mockDevices = () => [
  { deviceNo: 'WASH-A101-01', name: 'A栋101-01', building: 'A栋', room: '101', onlineStatus: 1, runState: 1, remainingSec: 1320, faultCode: '' },
  { deviceNo: 'WASH-A101-02', name: 'A栋101-02', building: 'A栋', room: '101', onlineStatus: 1, runState: 0, remainingSec: 0, faultCode: '' },
  { deviceNo: 'WASH-B203-01', name: 'B栋203-01', building: 'B栋', room: '203', onlineStatus: 1, runState: 3, remainingSec: 0, faultCode: '' },
  { deviceNo: 'WASH-B203-02', name: 'B栋203-02', building: 'B栋', room: '203', onlineStatus: 0, runState: 0, remainingSec: 0, faultCode: '' },
  { deviceNo: 'WASH-C305-01', name: 'C栋305-01', building: 'C栋', room: '305', onlineStatus: 1, runState: 2, remainingSec: 420, faultCode: '' },
  { deviceNo: 'WASH-C305-02', name: 'C栋305-02', building: 'C栋', room: '305', onlineStatus: 1, runState: 4, remainingSec: 0, faultCode: 'E03' }
]

const mockLogs = () => {
  const base = Date.now() - 30 * 60 * 1000
  return Array.from({ length: 24 }, (_, i) => ({
    reportTime: new Date(base + i * 75 * 1000).toISOString(),
    currentA: Number((0.35 + Math.sin(i / 3) * 0.25 + Math.random() * 0.05).toFixed(3)),
    powerW: Number((78 + Math.sin(i / 3) * 55 + Math.random() * 10).toFixed(1))
  }))
}

const mockUsage = () => ({
  byState: { 空闲: 5400, 洗涤: 8100, 脱水: 1200, 结束待取件: 600, 故障: 300 }
})

/* ---------------- 图表 ---------------- */
const ensureCharts = () => {
  if (!pieChart && pieRef.value) pieChart = echarts.init(pieRef.value)
  if (!lineChart && lineRef.value) lineChart = echarts.init(lineRef.value)
  if (!barChart && barRef.value) barChart = echarts.init(barRef.value)
}

const renderPie = () => {
  ensureCharts()
  if (!pieChart) return
  const counter = {}
  devices.value.forEach((d) => {
    const name = stateText(d.runState)
    counter[name] = (counter[name] || 0) + 1
  })
  const order = ['空闲', '洗涤', '脱水', '结束待取件', '故障']
  const colorMap = { 空闲: STATE_COLOR[0], 洗涤: STATE_COLOR[1], 脱水: STATE_COLOR[2], 结束待取件: STATE_COLOR[3], 故障: STATE_COLOR[4] }
  const data = order
    .filter((k) => counter[k])
    .map((k) => ({ name: k, value: counter[k], itemStyle: { color: colorMap[k] } }))

  pieChart.setOption({
    tooltip: { trigger: 'item', formatter: '{b}：{c} 台（{d}%）' },
    legend: { bottom: 0, icon: 'circle' },
    series: [
      {
        type: 'pie',
        radius: ['42%', '66%'],
        center: ['50%', '45%'],
        avoidLabelOverlap: true,
        label: { formatter: '{b}\n{c} 台', fontSize: 13 },
        data
      }
    ]
  }, true)
}

const renderLine = (rows) => {
  ensureCharts()
  if (!lineChart) return
  const list = [...rows].sort((a, b) => new Date(a.reportTime) - new Date(b.reportTime))
  lineChart.setOption({
    tooltip: { trigger: 'axis' },
    legend: { bottom: 0, data: ['电流 A', '功率 W'] },
    grid: { left: 46, right: 46, top: 24, bottom: 46 },
    xAxis: {
      type: 'category',
      boundaryGap: false,
      data: list.map((r) => fmtDateTime(r.reportTime))
    },
    yAxis: [
      { type: 'value', name: 'A', min: 0 },
      { type: 'value', name: 'W', min: 0 }
    ],
    series: [
      {
        name: '电流 A',
        type: 'line',
        smooth: true,
        showSymbol: false,
        data: list.map((r) => Number(r.currentA ?? 0)),
        lineStyle: { color: STATE_COLOR[1] },
        itemStyle: { color: STATE_COLOR[1] },
        areaStyle: { opacity: 0.12 }
      },
      {
        name: '功率 W',
        type: 'line',
        smooth: true,
        showSymbol: false,
        yAxisIndex: 1,
        data: list.map((r) => Number(r.powerW ?? 0)),
        lineStyle: { color: STATE_COLOR[2] },
        itemStyle: { color: STATE_COLOR[2] }
      }
    ]
  }, true)
}

const renderBar = (usage) => {
  ensureCharts()
  if (!barChart) return
  const byState = usage?.byState ?? {}
  const names = Object.keys(byState)
  const colorMap = { 空闲: STATE_COLOR[0], 洗涤: STATE_COLOR[1], 脱水: STATE_COLOR[2], 结束待取件: STATE_COLOR[3], 故障: STATE_COLOR[4] }
  barChart.setOption({
    tooltip: {
      trigger: 'axis',
      axisPointer: { type: 'shadow' },
      formatter: (p) => `${p[0].name}：${(p[0].value / 60).toFixed(1)} 分钟`
    },
    grid: { left: 46, right: 24, top: 24, bottom: 46 },
    xAxis: { type: 'category', data: names, axisLabel: { interval: 0, fontSize: 12 } },
    yAxis: { type: 'value', name: '秒' },
    series: [
      {
        type: 'bar',
        barWidth: '48%',
        data: names.map((n) => ({
          value: byState[n] ?? 0,
          itemStyle: { color: colorMap[n] ?? '#909399' }
        })),
        label: { show: true, position: 'top', formatter: (p) => `${(p.value / 60).toFixed(0)} 分` }
      }
    ]
  }, true)
}

/* ---------------- 接口调用 ---------------- */
const loadDevices = async () => {
  try {
    const res = await axios.get('/api/devices')
    if (res.data?.code === 0) {
      devices.value = res.data.data ?? []
      usingMock.value = false
      renderPie()
      if (!selectedNo.value && devices.value.length) {
        selectDevice(devices.value[0].deviceNo)
      } else if (selectedNo.value && !devices.value.some((d) => d.deviceNo === selectedNo.value)) {
        selectDevice(devices.value[0]?.deviceNo || '')
      }
      return true
    }
    throw new Error(res.data?.msg || '返回码非 0')
  } catch (e) {
    console.warn('[大屏] 设备列表接口失败，切换到演示数据', e?.message || e)
    if (!usingMock.value) {
      devices.value = mockDevices()
      usingMock.value = true
      renderPie()
      renderLine(mockLogs())
      renderBar(mockUsage())
      selectedNo.value = devices.value[0]?.deviceNo || ''
    }
    return false
  }
}

/* 当天 0 点（本地时区，ISO 无时区后缀），后端接 LocalDateTime */
const todayStart = () => {
  const d = new Date()
  const p = (n) => String(n).padStart(2, '0')
  return `${d.getFullYear()}-${p(d.getMonth() + 1)}-${p(d.getDate())}T00:00:00`
}

const loadDeviceDetail = async (deviceNo) => {
  const dev = devices.value.find((d) => d.deviceNo === deviceNo)
  if (!dev?.id) {
    renderLine(mockLogs())
    renderBar(mockUsage())
    return
  }
  try {
    const from = todayStart()
    const [logsRes, usageRes] = await Promise.all([
      axios.get(`/api/devices/${dev.id}/logs`, { params: { limit: 200, from } }),
      axios.get(`/api/devices/${dev.id}/usage`, { params: { from } })
    ])
    if (logsRes.data?.code === 0) {
      // 接口按时间倒序返回，画曲线前转成升序，否则折线会来回横跳
      const rows = (logsRes.data.data ?? [])
        .slice()
        .sort((a, b) => new Date(a.reportTime) - new Date(b.reportTime))
      renderLine(rows)
    }
    if (usageRes.data?.code === 0) renderBar(usageRes.data.data ?? {})
  } catch (e) {
    console.warn('[大屏] 设备明细接口失败', e?.message || e)
  }
}

const selectDevice = (deviceNo) => {
  if (!deviceNo) return
  selectedNo.value = deviceNo
  loadDeviceDetail(deviceNo)
}

/* ---------------- WebSocket 增量推送 ---------------- */
const connectWs = () => {
  if (manualClosed) return
  const host = window.location.hostname || '127.0.0.1'
  ws = new WebSocket(`ws://${host}:8080/ws/devices`)

  ws.onopen = () => {
    wsConnected.value = true
    console.log('[大屏] WebSocket 已连接')
  }

  ws.onmessage = (event) => {
    let msg
    try {
      msg = JSON.parse(event.data)
    } catch {
      return
    }
    const target = devices.value.find((d) => d.deviceNo === msg.deviceNo)
    if (!target) return

    if (msg.type === 'device_state') {
      target.runState = msg.runState
      target.remainingSec = msg.remainingSec
      target.onlineStatus = msg.onlineStatus
      target.currentUserNo = msg.currentUserNo
      target.faultCode = msg.faultCode
      usingMock.value = false
      renderPie()
      if (msg.deviceNo === selectedNo.value) loadDeviceDetail(msg.deviceNo)
    } else if (msg.type === 'device_offline') {
      target.onlineStatus = 0
      renderPie()
    }
  }

  ws.onclose = () => {
    wsConnected.value = false
    if (manualClosed) return
    console.log(`[大屏] WebSocket 断开，${WS_RETRY_MS / 1000}s 后重连`)
    wsTimer = setTimeout(connectWs, WS_RETRY_MS)
  }

  ws.onerror = () => {
    wsConnected.value = false
    try {
      ws?.close()
    } catch {
      /* 忽略重复关闭 */
    }
  }
}

/* ---------------- 生命周期 ---------------- */
const tickClock = () => {
  const d = new Date()
  nowText.value = `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())} ${pad(d.getHours())}:${pad(d.getMinutes())}:${pad(d.getSeconds())}`
}

const handleResize = () => {
  pieChart?.resize()
  lineChart?.resize()
  barChart?.resize()
}

onMounted(async () => {
  ensureCharts()
  renderPie()
  tickClock()
  await loadDevices()
  connectWs()
  clockTimer = setInterval(tickClock, 1000)
  pollTimer = setInterval(loadDevices, POLL_MS)
  window.addEventListener('resize', handleResize)
})

onUnmounted(() => {
  manualClosed = true
  clearTimeout(wsTimer)
  clearInterval(pollTimer)
  clearInterval(clockTimer)
  window.removeEventListener('resize', handleResize)
  try {
    ws?.close()
  } catch {
    /* 忽略 */
  }
  pieChart?.dispose()
  lineChart?.dispose()
  barChart?.dispose()
})
</script>

<style scoped>
.dashboard {
  min-height: 100vh;
  padding: 20px 28px 28px;
  background: #f4f6f9;
  box-sizing: border-box;
}

.topbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 18px;
}

.topbar h1 {
  margin: 0;
  font-size: 24px;
  font-weight: 600;
  color: #1f2d3d;
  letter-spacing: 1px;
}

.topbar-right {
  display: flex;
  align-items: center;
  gap: 12px;
}

.clock {
  font-size: 15px;
  color: #5a6b7c;
  font-variant-numeric: tabular-nums;
}

.stats {
  display: grid;
  grid-template-columns: repeat(5, 1fr);
  gap: 16px;
  margin-bottom: 18px;
}

.stat {
  background: #fff;
  border-radius: 10px;
  padding: 16px 12px;
  text-align: center;
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.06);
}

.stat-value {
  font-size: 30px;
  font-weight: 700;
  line-height: 1.1;
  font-variant-numeric: tabular-nums;
}

.stat-label {
  margin-top: 6px;
  font-size: 14px;
  color: #7a8899;
}

.grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(210px, 1fr));
  gap: 14px;
  margin-bottom: 18px;
}

.card {
  background: #fff;
  border-radius: 10px;
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.06);
}

.device-card {
  padding: 14px 16px;
  cursor: pointer;
  border: 2px solid transparent;
  transition: all 0.15s ease;
}

.device-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 6px 16px rgba(0, 0, 0, 0.1);
}

.device-card.is-active {
  border-color: #2e75b6;
}

.dc-head {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 8px;
}

.dot {
  width: 10px;
  height: 10px;
  border-radius: 50%;
  flex: none;
}

.dc-no {
  font-size: 14px;
  font-weight: 600;
  color: #303133;
  flex: 1;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.dc-online {
  font-size: 12px;
  padding: 1px 6px;
  border-radius: 8px;
}

.dc-online.on {
  color: #2e8b57;
  background: #e8f5ee;
}

.dc-online.off {
  color: #909399;
  background: #f0f2f5;
}

.dc-name {
  font-size: 13px;
  color: #7a8899;
  margin-bottom: 6px;
}

.dc-state {
  font-size: 18px;
  font-weight: 600;
  margin-bottom: 4px;
}

.dc-remain {
  font-size: 13px;
  color: #8a95a3;
  font-variant-numeric: tabular-nums;
}

.charts {
  display: grid;
  grid-template-columns: 1fr 1.4fr 1fr;
  gap: 16px;
}

.chart-card {
  padding: 14px 16px 8px;
}

.chart-card h3 {
  margin: 0 0 6px;
  font-size: 15px;
  font-weight: 600;
  color: #2c3a4b;
  text-align: center;
}

.chart {
  width: 100%;
  height: 300px;
}

@media (max-width: 1400px) {
  .charts {
    grid-template-columns: 1fr 1fr;
  }
}
</style>
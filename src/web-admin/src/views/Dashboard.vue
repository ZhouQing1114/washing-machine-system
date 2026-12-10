<template>
  <div class="dashboard-container">
    <h2 class="title">宿舍洗衣机监控大屏</h2>
    <div class="chart-wrap">
      <div class="chart-card">
        <h3>洗衣机使用率</h3>
        <div ref="pieRef" class="chart"></div>
      </div>
      <div class="chart-card">
        <h3>洗衣机使用时序曲线</h3>
        <div ref="lineRef" class="chart"></div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, watch } from 'vue'
import * as echarts from 'echarts'
import axios from 'axios'

const pieRef = ref(null)
const lineRef = ref(null)
let pieChart = null
let lineChart = null
let ws = null
let timer = null

// 假兜底数据
const mockPieData = [
  { name: '空闲', value: 12 },
  { name: '运行中', value: 7 },
  { name: '故障', value: 2 }
]
const mockLineData = {
  xAxis: ['08:00','10:00','12:00','14:00','16:00','18:00','20:00','22:00'],
  series: [2,5,7,4,6,8,9,3]
}

// 初始化饼图
const initPie = (data) => {
  if(!pieChart) pieChart = echarts.init(pieRef.value)
  const opt = {
    tooltip: { trigger: 'item' },
    series: [{
      type: 'pie',
      radius: '60%',
      data
    }]
  }
  pieChart.setOption(opt)
}

// 初始化折线图
const initLine = (data) => {
  if(!lineChart) lineChart = echarts.init(lineRef.value)
  const opt = {
    tooltip: { trigger: 'axis' },
    xAxis: { type: 'category', data: data.xAxis },
    yAxis: { type: 'value', min:0 },
    series: [{
      name: '使用数量',
      type: 'line',
      data: data.series,
      smooth:true
    }]
  }
  lineChart.setOption(opt)
}

// 更新图表
const updateChart = (pieData, lineData) => {
  initPie(pieData)
  initLine(lineData)
}

// 拉取接口数据
const fetchDeviceData = async (deviceId = 1) => {
  try {
    const [pieRes, lineRes] = await Promise.all([
      axios.get(`/api/devices/${deviceId}/usage`),
      axios.get(`/api/devices/${deviceId}/logs`)
    ])
    if(pieRes.data.code === 0 && lineRes.data.code ===0){
      updateChart(pieRes.data.data, lineRes.data.data)
      return true
    }else{
      updateChart(mockPieData, mockLineData)
      return false
    }
  }catch(e){
    console.log('接口请求失败，使用兜底假数据',e)
    updateChart(mockPieData, mockLineData)
    return false
  }
}

// WebSocket连接
function connectWs(){
  ws = new WebSocket('ws://127.0.0.1:8080/ws/devices')
  ws.onopen = ()=>{
    console.log('WebSocket 连接成功，开始接收增量推送')
  }
  ws.onmessage = (event)=>{
    // 后端推送增量消息，直接更新图表（不轮询接口！）
    const msg = JSON.parse(event.data)
    if(msg.type === 'deviceUpdate'){
      updateChart(msg.pieData, msg.lineData)
    }
  }
  ws.onclose = ()=>{
    console.log('WebSocket断开，3s后重连')
    timer = setTimeout(()=>connectWs(),3000)
  }
  ws.onerror = (err)=>{
    console.error('WebSocket错误',err)
    ws.close()
  }
}

onMounted(async ()=>{
  // 页面挂载：先拉一次全量数据
  await fetchDeviceData(1)
  // 建立ws监听增量
  connectWs()
  // 窗口大小自适应图表
  window.addEventListener('resize',()=>{
    pieChart?.resize()
    lineChart?.resize()
  })
})

onUnmounted(()=>{
  clearTimeout(timer)
  ws?.close()
  pieChart?.dispose()
  lineChart?.dispose()
})
</script>

<style scoped>
.dashboard-container{
  padding:30px;
}
.title{
  text-align:center;
  margin-bottom:24px;
}
.chart-wrap{
  display:flex;
  gap:20px;
}
.chart-card{
  flex:1;
  padding:20px;
  background:#fff;
  border-radius:10px;
  box-shadow: 0 2px 12px rgba(0,0,0,0.08);
}
.chart-card h3{
  text-align:center;
  margin:0 0 12px;
  font-size:16px;
}
.chart{
  height:320px;
  width:100%;
}
</style>

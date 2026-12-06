<template>
  <div class="dashboard-container">
    <el-row gutter="20">
      <el-col :span="24">
        <el-card shadow="hover">
          <h2 style="text-align:center">宿舍洗衣机监控大屏</h2>
        </el-card>
      </el-col>
    </el-row>

    <el-row gutter="20" style="margin-top:20px">
      <el-col :span="8">
        <el-card shadow="hover">
          <div ref="pieChartRef" style="width:100%;height:300px"></div>
        </el-card>
      </el-col>
      <el-col :span="16">
        <el-card shadow="hover">
          <div ref="lineChartRef" style="width:100%;height:300px"></div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import * as echarts from 'echarts'
import axios from 'axios'

const pieChartRef = ref(null)
const lineChartRef = ref(null)
let pieChart, lineChart
let ws

// 初始化饼图（使用率）
const initPie = () => {
  pieChart = echarts.init(pieChartRef.value)
  pieChart.setOption({
    title:{text:"设备使用率",left:"center"},
    series:[{
      type:'pie',
      radius:'60%',
      data:[
        {name:'空闲',value:6},
        {name:'使用中',value:3},
        {name:'故障',value:1}
      ]
    }]
  })
}
// 初始化时序曲线
const initLine = () => {
  lineChart = echarts.init(lineChartRef.value)
  lineChart.setOption({
    title:{text:"使用时序明细",left:"center"},
    xAxis:{type:'category',data:['08:00','10:00','12:00','14:00','16:00','18:00','20:00']},
    yAxis:{type:'value'},
    series:[{type:'line',data:[1,2,4,3,2,5,4]}]
  })
}

// websocket连接
const connectWs = ()=>{
  ws = new WebSocket('ws://127.0.0.1:8080/ws/devices')
  ws.onmessage = (evt)=>{
    console.log('ws收到设备推送：',evt.data)
    // 后续在这里更新图表，增量更新，不轮询
  }
}

onMounted(()=>{
  initPie()
  initLine()
  connectWs()
})
onUnmounted(()=>{
  pieChart?.dispose()
  lineChart?.dispose()
  ws?.close()
})
</script>

<style scoped>
.dashboard-container{
  padding:20px;
  background:#f4f7fa;
  min-height:100vh;
}
</style>


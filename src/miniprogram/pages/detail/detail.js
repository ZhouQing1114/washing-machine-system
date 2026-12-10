const api = require('../../utils/api')

const RUN_TEXT = { 0: '空闲', 1: '洗涤中', 2: '脱水', 3: '待取件', 4: '故障' }
const RUN_CLASS = { 0: 'idle', 1: 'wash', 2: 'dehydrate', 3: 'finish', 4: 'fault' }

function fmtSec(sec) {
  if (!sec || sec <= 0) return ''
  const m = Math.floor(sec / 60)
  const s = sec % 60
  return m + ' 分 ' + s + ' 秒'
}

// 后端返回的是 2026-11-25T19:52:31 这种 ISO 字符串，直接显示太丑，去掉 T 和毫秒
function fmtTime(t) {
  if (!t) return '—'
  return String(t).replace('T', ' ').substring(0, 19)
}

Page({
  data: {
    id: null,
    device: null,
    logs: [],
    loading: true,
    error: '',
    queueLen: 0,
    myRank: 0,
    joining: false
  },

  onLoad: function (options) {
    this.setData({ id: options.id })
    this.load()
  },

  onPullDownRefresh: function () {
    const that = this
    this.load(function () {
      wx.stopPullDownRefresh()
    })
  },

  load: function (done) {
    const that = this
    this.setData({ loading: true, error: '' })

    // 三个请求并行，设备详情在数据里占主要位置，日志失败不影响主信息展示
    Promise.all([
      api.request('/api/devices/' + this.data.id),
      api.request('/api/devices/' + this.data.id + '/logs?limit=8').catch(function () { return [] }),
      api.request('/queue/list').catch(function () { return [] })
    ]).then(function (res) {
      const d = res[0] || {}
      const offline = d.onlineStatus !== 1
      const logs = (res[1] || []).map(function (l) {
        return {
          id: l.id,
          stateText: RUN_TEXT[l.runState] || '未知',
          stateClass: RUN_CLASS[l.runState] || 'unknown',
          current: l.currentA,
          power: l.powerW,
          time: fmtTime(l.reportTime)
        }
      })
      const queue = res[2] || []
      const me = api.getUserId()

      that.setData({
        device: Object.assign({}, d, {
          stateText: offline ? '离线' : (RUN_TEXT[d.runState] || '未知'),
          stateClass: offline ? 'offline' : (RUN_CLASS[d.runState] || 'unknown'),
          restText: (!offline && (d.runState === 1 || d.runState === 2)) ? fmtSec(d.remainingSec) : '',
          lastReportText: fmtTime(d.lastReport),
          lastHeartbeatText: fmtTime(d.lastHeartbeat),
          onlineText: offline ? '离线' : '在线'
        }),
        logs: logs,
        queueLen: queue.length,
        myRank: queue.indexOf(me) >= 0 ? queue.indexOf(me) + 1 : 0,
        loading: false
      })
    }).catch(function (err) {
      that.setData({
        loading: false,
        error: '读取设备详情失败' + (err && err.message ? '（' + err.message + '）' : '')
      })
    }).then(function () {
      if (typeof done === 'function') done()
    })
  },

  // 第一轮队列在 WashQueueService 里是内存 List<String> 占位，
  // 只有「加入」没有「取消」，所以这里只做加入，界面上也不放假按钮。
  joinQueue: function () {
    const that = this
    if (this.data.joining) return
    this.setData({ joining: true })

    api.request('/queue/add?userId=' + encodeURIComponent(api.getUserId()), {
      method: 'POST'
    }).then(function (msg) {
      wx.showToast({ title: msg || '排队成功', icon: 'none' })
      that.load()
    }).catch(function () {
      // 失败提示已经在 api.request 里弹过了
    }).then(function () {
      that.setData({ joining: false })
    })
  },

  goRepair: function () {
    wx.navigateTo({ url: '/pages/repair/repair?deviceId=' + this.data.device.deviceNo })
  }
})
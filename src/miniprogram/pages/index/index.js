const api = require('../../utils/api')

// 状态码到文案、样式的映射。后端 runState：0 空闲 / 1 洗涤 / 2 脱水 / 3 结束待取件 / 4 故障
const RUN_TEXT = { 0: '空闲', 1: '洗涤中', 2: '脱水', 3: '待取件', 4: '故障' }
const RUN_CLASS = { 0: 'idle', 1: 'wash', 2: 'dehydrate', 3: 'finish', 4: 'fault' }

// 剩余秒数转成人话。后端 remainingSec 为 0 表示未知，不显示
function fmtSec(sec) {
  if (!sec || sec <= 0) return ''
  const m = Math.floor(sec / 60)
  const s = sec % 60
  return m > 0 ? m + ' 分 ' + s + ' 秒' : s + ' 秒'
}

Page({
  data: {
    list: [],
    filtered: [],
    buildings: ['全部'],
    activeBuilding: '全部',
    onlineCount: 0,
    idleCount: 0,
    loading: true,
    error: ''
  },

  // 用 onShow 而不是 onLoad：从详情页返回时设备状态可能已经变了，要重新拉
  onShow: function () {
    this.loadDevices()
  },

  onPullDownRefresh: function () {
    const that = this
    this.loadDevices(function () {
      wx.stopPullDownRefresh()
    })
  },

  loadDevices: function (done) {
    const that = this
    this.setData({ loading: true, error: '' })

    api.request('/api/devices').then(function (data) {
      const raw = data || []
      const list = raw.map(function (d) {
        const offline = d.onlineStatus !== 1
        return {
          id: d.id,
          deviceNo: d.deviceNo,
          name: d.name,
          building: d.building,
          room: d.room,
          brand: d.brand,
          runState: d.runState,
          onlineStatus: d.onlineStatus,
          currentUserNo: d.currentUserNo,
          // 状态标签文字：离线优先，离线时运行状态没有参考意义
          stateText: offline ? '离线' : (RUN_TEXT[d.runState] || '未知'),
          stateClass: offline ? 'offline' : (RUN_CLASS[d.runState] || 'unknown'),
          // 只有洗涤、脱水才显示剩余时间；空闲和待取件没有倒计时
          restText: (!offline && (d.runState === 1 || d.runState === 2)) ? fmtSec(d.remainingSec) : '',
          // 使用人只在机器真被占用时显示。库里有残留：run_state 已回到 0，
          // current_user_no 却没清空，直接显示会出现「空闲 + 使用中」的矛盾
          usingNo: (!offline && (d.runState === 1 || d.runState === 2 || d.runState === 3) && d.currentUserNo)
            ? d.currentUserNo
            : ''
        }
      })

      // 楼栋筛选条按数据里真实出现的楼栋生成，不写死，换宿舍楼也不用改代码
      const buildings = []
      list.forEach(function (d) {
        if (d.building && buildings.indexOf(d.building) < 0) buildings.push(d.building)
      })
      buildings.sort()

      that.setData({
        list: list,
        buildings: ['全部'].concat(buildings),
        onlineCount: list.filter(function (d) { return d.onlineStatus === 1 }).length,
        idleCount: list.filter(function (d) { return d.onlineStatus === 1 && d.runState === 0 }).length,
        loading: false
      }, function () {
        that.applyFilter()
      })
    }).catch(function (err) {
      that.setData({
        loading: false,
        error: '连不上后端。先确认后端已在 8080 端口启动' + (err && err.message ? '（' + err.message + '）' : '')
      })
    }).then(function () {
      if (typeof done === 'function') done()
    })
  },

  applyFilter: function () {
    const b = this.data.activeBuilding
    const filtered = b === '全部'
      ? this.data.list
      : this.data.list.filter(function (d) { return d.building === b })
    this.setData({ filtered: filtered })
  },

  switchBuilding: function (e) {
    const that = this
    this.setData({ activeBuilding: e.currentTarget.dataset.b }, function () {
      that.applyFilter()
    })
  },

  goDetail: function (e) {
    wx.navigateTo({ url: '/pages/detail/detail?id=' + e.currentTarget.dataset.id })
  }
})
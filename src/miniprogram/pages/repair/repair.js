const api = require('../../utils/api')

Page({
  data: {
    deviceId: '',
    content: '',
    loading: false
  },

  // 从设备详情页跳进来时会带上设备编号，直接填好，不用学生自己敲
  onLoad: function (options) {
    if (options && options.deviceId) {
      this.setData({ deviceId: options.deviceId })
    }
  },

  onDeviceInput: function (e) {
    this.setData({ deviceId: e.detail.value })
  },

  onContentInput: function (e) {
    this.setData({ content: e.detail.value })
  },

  submit: function () {
    const that = this
    if (!this.data.deviceId || !this.data.content.trim()) {
      wx.showToast({ title: '设备编号和故障描述都要填', icon: 'none' })
      return
    }
    if (this.data.loading) return
    this.setData({ loading: true })

    // 字段名严格按后端 RepairRequest：userId / deviceId / content
    // 第一轮 RepairService 只是桩实现，直接把描述回显出来，没有落库
    api.request('/repair/submit', {
      method: 'POST',
      data: {
        userId: api.getUserId(),
        deviceId: this.data.deviceId,
        content: this.data.content
      }
    }).then(function (msg) {
      wx.showToast({ title: '报修已提交', icon: 'success' })

      // 后端暂时没有报修查询接口，先把提交记录存本机，供「我的报修」页展示
      const old = wx.getStorageSync('localRepairs') || []
      old.unshift({
        deviceId: that.data.deviceId,
        content: that.data.content,
        time: new Date().toLocaleString()
      })
      wx.setStorageSync('localRepairs', old.slice(0, 20))

      that.setData({ content: '' })
      setTimeout(function () {
        wx.navigateBack()
      }, 800)
    }).catch(function () {
      // 错误提示已由 api.request 统一弹出
    }).then(function () {
      that.setData({ loading: false })
    })
  }
})
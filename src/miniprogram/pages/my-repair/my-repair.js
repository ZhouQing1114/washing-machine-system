Page({
  data: {
    rows: []
  },

  onShow: function () {
    this.load()
  },

  // 后端第一轮只有 POST /repair/submit，没有查询报修记录的接口（RepairService 是桩实现）。
  // 所以这里读的是本机缓存里提交过的记录，等后端补了 /repair/my 再换成接口。
  load: function () {
    const rows = wx.getStorageSync('localRepairs') || []
    this.setData({ rows: rows })
  },

  clear: function () {
    const that = this
    wx.showModal({
      title: '清空本地记录',
      content: '只清手机上的缓存，不影响服务器数据',
      success: function (res) {
        if (res.confirm) {
          wx.removeStorageSync('localRepairs')
          that.load()
        }
      }
    })
  }
})
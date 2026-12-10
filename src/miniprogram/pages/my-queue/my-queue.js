Page({
  data: {
    queueList: []
  },
  onShow() {
    this.loadMyQueue()
  },
  loadMyQueue() {
    wx.request({
      url: "/api/queue/my",
      method: "GET",
      header: { token: wx.getStorageSync("token") },
      success: res => {
        if (res.data.code === 200) {
          this.setData({ queueList: res.data.data })
        }
      }
    })
  },
  cancel(e) {
    const id = e.currentTarget.dataset.id
    wx.request({
      url: "/api/queue/cancel",
      method: "POST",
      data: { machineId: id },
      header: { token: wx.getStorageSync("token") },
      success: res => {
        if (res.data.code === 200) {
          wx.showToast({ title: "已取消" })
          this.loadMyQueue()
        }
      }
    })
  }
})

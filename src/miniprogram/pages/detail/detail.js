Page({
  data: {
    machineId: null,
    machine: null,
    inQueue: false
  },
  onLoad(options) {
    this.setData({ machineId: options.id })
    this.loadDetail()
  },
  loadDetail() {
    wx.request({
      url: `/api/machine/${this.data.machineId}`,
      method: "GET",
      success: res => {
        if (res.data.code === 200) {
          this.setData({ machine: res.data.data })
        }
      }
    })
  },
  joinQueue() {
    wx.request({
      url: "/api/queue/join",
      method: "POST",
      data: { machineId: this.data.machineId },
      header: { token: wx.getStorageSync("token") },
      success: res => {
        if (res.data.code === 200) {
          wx.showToast({ title: "排队成功" })
          this.loadDetail()
        } else {
          wx.showToast({ title: res.data.msg, icon: "none" })
        }
      }
    })
  },
  cancelQueue() {
    wx.request({
      url: "/api/queue/cancel",
      method: "POST",
      data: { machineId: this.data.machineId },
      header: { token: wx.getStorageSync("token") },
      success: res => {
        if (res.data.code === 200) {
          wx.showToast({ title: "已取消排队" })
          this.loadDetail()
        }
      }
    })
  }
})

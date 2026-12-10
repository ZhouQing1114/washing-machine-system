Page({
  data: {
    repairList: []
  },
  onShow() {
    this.loadMyRepair()
  },
  loadMyRepair() {
    wx.request({
      url: "/api/repair/my",
      method: "GET",
      header: { token: wx.getStorageSync("token") },
      success: res => {
        if (res.data.code === 200) {
          this.setData({ repairList: res.data.data })
        }
      }
    })
  }
})

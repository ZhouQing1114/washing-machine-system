Page({
  data: {
    userInfo: null
  },
  onShow() {
    this.loadUserInfo()
  },
  loadUserInfo() {
    wx.request({
      url: "/api/user/info",
      method: "GET",
      header: { token: wx.getStorageSync("token") },
      success: res => {
        if (res.data.code === 200) {
          this.setData({ userInfo: res.data.data })
        }
      }
    })
  },
  goMyRepair() {
    wx.navigateTo({ url: "/pages/my-repair/my-repair" })
  },
  logout() {
    wx.removeStorageSync("token")
    wx.showToast({ title: "已退出登录" })
    wx.reLaunch({ url: "/pages/login/login" })
  }
})

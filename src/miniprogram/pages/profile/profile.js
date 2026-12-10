Page({
  data: {
    userId: '',
    avatar: '?',
    baseUrl: ''
  },

  onShow: function () {
    const app = getApp()
    const uid = (app.globalData.userId || wx.getStorageSync('userId')) || ''
    this.setData({
      userId: uid || '未登录',
      avatar: uid ? uid.substring(0, 1).toUpperCase() : '?',
      baseUrl: app.globalData.baseUrl
    })
  },

  goDevices: function () {
    wx.switchTab({ url: '/pages/index/index' })
  },

  goQueue: function () {
    wx.switchTab({ url: '/pages/my-queue/my-queue' })
  },

  goMyRepair: function () {
    wx.navigateTo({ url: '/pages/my-repair/my-repair' })
  },

  goRepair: function () {
    wx.navigateTo({ url: '/pages/repair/repair' })
  },

  logout: function () {
    wx.removeStorageSync('token')
    wx.removeStorageSync('userId')
    const app = getApp()
    app.globalData.token = ''
    app.globalData.userId = ''
    wx.showToast({ title: '已退出登录' })
    wx.reLaunch({ url: '/pages/login/login' })
  }
})
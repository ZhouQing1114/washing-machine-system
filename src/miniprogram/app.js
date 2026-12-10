App({
  globalData: {
    // 后端地址。开发者工具里用 localhost 就行；
    // 真机预览必须换成电脑的局域网 IP，例如 http://192.168.1.10:8080
    // 不要写 127.0.0.1，部分安卓真机会把它解析成手机自己。
    baseUrl: 'http://localhost:8080',
    token: '',
    userId: ''
  },

  onLaunch: function () {
    // 启动时把上次登录的信息从本地缓存读回来，避免每次都要重新登录
    const token = wx.getStorageSync('token')
    const userId = wx.getStorageSync('userId')
    if (token) {
      this.globalData.token = token
    }
    if (userId) {
      this.globalData.userId = userId
    }
  }
})
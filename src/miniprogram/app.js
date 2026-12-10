App({
  globalData: {
    token: "",
    userInfo: null,
    baseUrl: "http://你的后端地址/api"
  },
  onLaunch() {
    // 启动时读取本地缓存登录信息
    const token = wx.getStorageSync("token");
    if (token) {
      this.globalData.token = token;
    }
  }
})

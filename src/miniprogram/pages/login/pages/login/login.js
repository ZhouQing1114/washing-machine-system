Page({
  data: {
    account: '',
    password: ''
  },
  onAccountInput(e) {
    this.setData({ account: e.detail.value })
  },
  onPwdInput(e) {
    this.setData({ password: e.detail.value })
  },
  onLogin() {
    const { account, password } = this.data
    if (!account || !password) {
      wx.showToast({ title: '账号密码不能为空', icon: 'none' })
      return
    }
    // 和组员2后端登录接口对接
    wx.request({
      url: 'https://你的后端地址/api/user/login',
      method: 'POST',
      data: { account, password },
      success(res) {
        if (res.data.code === 200) {
          wx.setStorageSync('token', res.data.data.token)
          wx.switchTab({ url: '/pages/home/home' })
        } else {
          wx.showToast({ title: res.data.msg, icon: 'none' })
        }
      }
    })
  }
})

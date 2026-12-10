Page({
  data: {
    account: '',
    password: ''
  },
  inputAccount(e) {
    this.setData({ account: e.detail.value })
  },
  inputPwd(e) {
    this.setData({ password: e.detail.value })
  },
  onLogin() {
    // 对接组员2 业务域登录鉴权接口，后续替换真实地址
    wx.request({
      url: '待替换: /api/user/login',
      method: 'POST',
      data: {
        account: this.data.account,
        password: this.data.password
      },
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

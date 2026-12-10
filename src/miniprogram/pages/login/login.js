const api = require('../../utils/api')

Page({
  data: {
    username: '',
    password: '',
    loading: false
  },

  // 注意方法名必须和 wxml 里 bindinput 绑的名字完全一致，
  // 原来模板绑 onAccountInput，这里写 inputAccount，打字根本进不来。
  onUsernameInput: function (e) {
    this.setData({ username: e.detail.value })
  },

  onPasswordInput: function (e) {
    this.setData({ password: e.detail.value })
  },

  onLogin: function () {
    const that = this
    if (!this.data.username || !this.data.password) {
      wx.showToast({ title: '请填写账号和密码', icon: 'none' })
      return
    }
    if (this.data.loading) return
    this.setData({ loading: true })

    // 后端 AuthController 目前是硬编码校验，只有 admin / 123456 这一个账号，
    // 第二轮换成真实学生表和 JWT，这里的调用方式不用改。
    api.request('/auth/login', {
      method: 'POST',
      data: {
        username: this.data.username,
        password: this.data.password
      }
    }).then(function (token) {
      wx.setStorageSync('token', token || 'token')
      wx.setStorageSync('userId', that.data.username)
      const app = getApp()
      app.globalData.token = token || 'token'
      app.globalData.userId = that.data.username
      wx.switchTab({ url: '/pages/index/index' })
    }).catch(function () {
      // 错误提示已在 api.request 里统一弹出
    }).then(function () {
      that.setData({ loading: false })
    })
  },

  // 演示用：不登录直接进设备列表。后端设备接口本身不校验 token，
  // 加这个入口是为了让现场演示不被登录环节卡住。
  skipLogin: function () {
    wx.setStorageSync('userId', 'student')
    const app = getApp()
    app.globalData.userId = 'student'
    wx.switchTab({ url: '/pages/index/index' })
  }
})
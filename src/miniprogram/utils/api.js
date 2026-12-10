/**
 * 统一请求封装。
 *
 * 为什么要这一层：
 * 1. 后端 Result.ok() 返回的 code 是 0，不是 200。页面里如果各自判断 code === 200，
 *    永远进不去成功分支，看起来像"接口没数据"。这个判断只放在这里，改一处全站生效。
 * 2. 每个页面都要拼 baseUrl，散落在各处改地址要改十几个地方。
 * 3. wx.request 是回调风格，页面里用 await/then 更好读。
 */
function getBaseUrl() {
  const app = getApp()
  return (app && app.globalData && app.globalData.baseUrl) || 'http://localhost:8080'
}

function request(path, options) {
  const opts = options || {}
  return new Promise(function (resolve, reject) {
    wx.request({
      url: getBaseUrl() + path,
      method: opts.method || 'GET',
      data: opts.data,
      header: Object.assign({ 'content-type': 'application/json' }, opts.header || {}),
      success: function (res) {
        const body = res.data
        if (body && body.code === 0) {
          resolve(body.data)
          return
        }
        const msg = (body && body.msg) || '请求失败（HTTP ' + res.statusCode + '）'
        wx.showToast({ title: msg, icon: 'none' })
        reject(new Error(msg))
      },
      fail: function (err) {
        wx.showToast({ title: '连不上后端', icon: 'none' })
        reject(err)
      }
    })
  })
}

function getUserId() {
  const app = getApp()
  const fromGlobal = app && app.globalData && app.globalData.userId
  return fromGlobal || wx.getStorageSync('userId') || 'student'
}

module.exports = {
  request: request,
  getUserId: getUserId
}
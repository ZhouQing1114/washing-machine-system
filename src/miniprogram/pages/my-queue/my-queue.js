const api = require('../../utils/api')

Page({
  data: {
    rows: [],
    queueLen: 0,
    myRank: 0,
    userId: '',
    loading: true
  },

  onShow: function () {
    this.load()
  },

  onPullDownRefresh: function () {
    const that = this
    this.load(function () {
      wx.stopPullDownRefresh()
    })
  },

  // 第一轮后端只有一个全局队列（WashQueueService 里的内存 List<String>），
  // 没有「我的排队」这个接口，所以这里拉全局队列，前端标出自己在第几位。
  // 第二轮换成 Redis ZSET 后接口语义不变，这个页面不用重写。
  load: function (done) {
    const that = this
    const me = api.getUserId()
    this.setData({ loading: true })

    api.request('/queue/list').then(function (list) {
      const queue = list || []
      const rows = queue.map(function (uid, i) {
        return {
          userId: uid,
          rank: i + 1,
          mine: uid === me
        }
      })
      const idx = queue.indexOf(me)
      that.setData({
        rows: rows,
        queueLen: queue.length,
        myRank: idx >= 0 ? idx + 1 : 0,
        userId: me,
        loading: false
      })
    }).catch(function () {
      that.setData({ loading: false })
    }).then(function () {
      if (typeof done === 'function') done()
    })
  }
})
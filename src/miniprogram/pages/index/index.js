Page({
  data: {
    machineList: []
  },
  onLoad() {
    this.loadMachineList()
  },
  loadMachineList() {
    // 对接组员1 设备状态接口
    wx.request({
      url: "/api/machine/list",
      method: "GET",
      success: res => {
        if (res.data.code === 200) {
          this.setData({ machineList: res.data.data })
        }
      }
    })
  },
  goDetail(e) {
    const id = e.currentTarget.dataset.id
    wx.navigateTo({ url: `/pages/detail/detail?id=${id}` })
  }
})

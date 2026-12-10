Page({
  data: {
    machineId: "",
    content: ""
  },
  inputId(e) {
    this.setData({ machineId: e.detail.value })
  },
  inputContent(e) {
    this.setData({ content: e.detail.value })
  },
  submit() {
    if (!this.data.machineId || !this.data.content.trim()) {
      wx.showToast({ title: "请填写完整", icon: "none" })
      return
    }
    wx.request({
      url: "/api/repair/submit",
      method: "POST",
      header: { token: wx.getStorageSync("token") },
      data: {
        machineId: this.data.machineId,
        content: this.data.content
      },
      success: res => {
        if (res.data.code === 200) {
          wx.showToast({ title: "报修提交成功" })
          wx.navigateBack()
        } else {
          wx.showToast({ title: res.data.msg, icon: "none" })
        }
      }
    })
  }
})

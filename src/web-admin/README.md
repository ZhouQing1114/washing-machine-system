# web-admin 宿管后台与数据大屏
组员：4号 chenjiaxin
功能：洗衣机设备状态看板、使用率饼图、时序日志曲线
技术栈：Vue3 + Element Plus + ECharts
WebSocket地址：ws://127.0.0.1:8080/ws/devices
接口：
- /api/devices/{id}/usage 设备使用率饼图
- /api/devices/{id}/logs 设备时序明细曲线
规则：code===0 代表业务成功；前端不修改runState状态

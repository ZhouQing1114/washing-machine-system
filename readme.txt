项目名称：宿舍共享洗衣机状态监测与排队系统
课程：软件工程 —— 课程实践设计2（开发有创意、上规模和高质量的软件系统）

【一句话说明】
用电流特征识别洗衣机处于空闲 / 洗涤 / 脱水 / 结束哪个阶段，学生在小程序实时查看空机与剩余时间，
支持排队叫号、洗好前提醒、故障报修；宿管端看设备看板与使用率统计。

【成员与分工】（代码量合计约 10500 行，人均约 2100 行）
组员1（组长，第一轮主讲）：后端·设备域
    设备注册与在线状态、MQTT 接入与报文解析、状态机、时序数据入库、WebSocket 实时推送、云部署与 CI   约 2150 行
组员2：后端·业务域
    用户注册登录与鉴权、排队队列（Redis）、叫号与超时提醒（延迟消息）、报修工单、使用统计接口          约 2100 行
组员3：小程序学生端
    机器状态列表、机器详情（剩余时间）、排队与取消、我的提醒、报修提交、订阅消息、个人中心            约 2100 行
组员4：Web 宿管端 + 数据大屏
    设备看板、故障告警、使用率统计报表、ECharts 大屏、数据导出                                    约 2100 行
组员5：边缘端 + 算法
    ESP32 固件（电流采样、特征提取、断线重连、上报）、阶段识别算法、剩余时长预测、自动化测试与测试报告  约 2100 行

文档与测试分摊：
    需求构思及描述（一页纸）  组员2 主笔，全员提供调研素材
    需求规格说明书            组员2 主笔，各人写自己模块的用例
    设计规格说明书            组员1 + 组员5 主笔，各人写自己模块的设计章节
    测试报告                  组员5 主笔，各人写自己模块的测试用例
    总结报告 / 汇报 PPT       组长统筹，各人负责自己那块的内容页
    技术博客                  每周轮值 1 人

【技术栈】
后端：Spring Boot 3 / JDK 21 / MySQL / Redis / RabbitMQ / MQTT（EMQX）
前端：微信小程序 / Vue 3 + Element Plus / ECharts
边缘：ESP32 + 电流钳传感器 / Arduino 或 PlatformIO

【目录说明】
model/   UML 模型（用例图、用例顺序图、分析类图、包图、设计类图、活动图、状态图、部署图）
doc/     文档（需求构思及描述、需求规格说明书、设计规格说明书、测试报告、总结报告）
src/     源代码
other/   其他资料（宣传彩页、演示视频、汇报 PPT、技术博客链接汇总）

目录结构为课程规定，不得随意增删顶层目录。

【分支与提交规范】
main 分支只放可运行版本；每人使用自己的分支 feature/姓名-模块 开发，合并前发 PR 互相 review。
提交信息格式：feat(设备域): 新增 MQTT 上报报文解析
注意：不要用组长一个账号提交所有人的代码，个人贡献按提交记录统计。

【运行方式】
后端：cd src/backend 后执行 mvn spring-boot:run
小程序：微信开发者工具导入 src/miniprogram
固件：PlatformIO 打开 src/firmware 后烧录

【后端本地启动完整步骤（每个人第一次都要做一遍）】
详细版见 doc/部署说明.md（含故障排查表与演示前清单），下面是速查版本。
1. 建库建表
   用 MySQL 客户端执行 src/backend/sql/schema.sql
   或者命令行：mysql -uroot -p < src/backend/sql/schema.sql
   执行完会得到 washer 库、device 表、device_status_log 表，以及 6 台示例设备。

2. 配置自己的数据库密码
   application.yml 里的密码是占位符 ${MYSQL_PASSWORD:123456}，
   真实密码请写在自己新建的 src/backend/src/main/resources/application-local.yml（该文件已被 .gitignore 忽略，不会上传）：
   spring:
     datasource:
       username: root
       password: 你的密码

3. 启动 MQTT broker（设备上报要用）
   本地开发用 amqtt：python -m amqtt.scripts.broker_script -c other/mqtt/amqtt-config.yaml
   依赖：pip install paho-mqtt（客户端）、pip install amqtt（broker）
   答辩或部署时换成 EMQX / Mosquitto 即可，只改 application.yml 的 washer.mqtt.broker，代码不用动。

4. 启动后端
   cd src/backend && mvn spring-boot:run
   验证：浏览器访问 http://127.0.0.1:8080/api/health 应返回 {"code":0,"msg":"ok"}

5. 模拟设备上报（另开一个终端）
   python other/mqtt/simulator.py            # 6 台机器持续上报
   python other/mqtt/pub_test.py WASH-A101-01 1   # 单台发一条指定状态
   python other/mqtt/ws_test.py              # 连 WebSocket 看实时推送

6. 跑单元测试
   cd src/backend && mvn test
   单元测试不依赖数据库，CI 上也能直接跑。

【后端接口清单（设备域，组员1）】
GET    /api/health                     健康检查
POST   /api/devices                    注册设备
GET    /api/devices                    设备列表，支持 building / runState / onlineStatus / keyword 过滤
GET    /api/devices/{id}               设备详情
GET    /api/devices/no/{deviceNo}      按设备编号查
PUT    /api/devices/{id}/state         修改运行状态（走状态机校验，非法跳转返回 400）
DELETE /api/devices/{id}               注销设备（逻辑删除）
GET    /api/devices/{id}/logs          历史上报记录，参数 from / to / limit
GET    /api/devices/{id}/usage         各状态累计时长统计，给大屏画使用率
WS     /ws/devices                     WebSocket，推送 device_state / device_offline

【MQTT 主题约定】
washer/up/{deviceNo}          设备上报运行数据
washer/heartbeat/{deviceNo}   设备心跳
washer/down/{deviceNo}        服务端下发指令

【运行状态码】
0 空闲 / 1 洗涤 / 2 脱水 / 3 结束待取件 / 4 故障
状态跳转由 RunStateMachine 校验，非法跳转不改设备状态，但原始上报仍写入时序表。
结束待取件超过 30 分钟无人取走，定时任务自动释放为空闲。

【文档编号约定】
需求规格说明书：<项目名> – SRS – 1.0
设计规格说明书：<项目名> – SDS – 1.0
每份文档开头保留模板自带的「文档变更历史记录」表，每次改动都要登记。

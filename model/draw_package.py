# -*- coding: utf-8 -*-
"""
用 PIL 逐条线、逐个方框手绘《设计规格说明书》3.1 需要的 UML 包图。
左→右五列：客户端/外部设备 · 接入层 · 领域层 · 支撑层 · 基础设施。
连线走正交折线，只在列间空隙转弯；只给跨层的外部连线标注构造型，
避免满图 «use» 标签糊在一起。
"""
import math
from PIL import Image, ImageDraw, ImageFont

S = 2
W, H = 1860, 1000
img = Image.new("RGB", (W * S, H * S), "white")
d = ImageDraw.Draw(img)


def P(x, y):
    return (x * S, y * S)


F = r"C:\Windows\Fonts"
f_title = ImageFont.truetype(F + r"\simhei.ttf", 21 * S)
f_pkg = ImageFont.truetype(F + r"\simhei.ttf", 15 * S)
f_hdr = ImageFont.truetype(F + r"\simhei.ttf", 14 * S)
f_item = ImageFont.truetype(F + r"\msyh.ttc", 12 * S)
f_tag = ImageFont.truetype(F + r"\msyh.ttc", 10 * S)

BLUE = ("#2E75B6", "#EAF2FA")
GREEN = ("#2E8B57", "#E8F4ED")
ORANGE = ("#C1743A", "#FBEFE5")
GREY = ("#5C6670", "#F3F4F6")

ITEM_H = 21
TOP_PAD = 62


def line(p1, p2, color="#6B747D", width=2, dash=None):
    x1, y1 = p1
    x2, y2 = p2
    if dash:
        dx, dy = x2 - x1, y2 - y1
        dist = math.hypot(dx, dy)
        if dist == 0:
            return
        ux, uy = dx / dist, dy / dist
        t = 0
        while t < dist:
            a, b = t, min(t + dash, dist)
            d.line([P(x1 + ux * a, y1 + uy * a), P(x1 + ux * b, y1 + uy * b)],
                   fill=color, width=width * S)
            t += dash * 1.7
    else:
        d.line([P(x1, y1), P(x2, y2)], fill=color, width=width * S)


def head(p_from, p_to, color="#6B747D", size=8):
    dx, dy = p_to[0] - p_from[0], p_to[1] - p_from[1]
    ang = math.atan2(dy, dx)
    a1, a2 = ang + math.radians(157), ang - math.radians(157)
    d.polygon([P(*p_to),
               P(p_to[0] + size * math.cos(a1), p_to[1] + size * math.sin(a1)),
               P(p_to[0] + size * math.cos(a2), p_to[1] + size * math.sin(a2))],
              fill=color)


def ortho(pts, color="#6B747D", label="", lx=None, ly=None, anchor="mm"):
    for i in range(len(pts) - 1):
        line(pts[i], pts[i + 1], color, 2)
    head(pts[-2], pts[-1], color, 7)
    if label:
        d.text(P(lx, ly), "«" + label + "»", font=f_tag, fill=color, anchor=anchor)


def pkg(x, y, title, items, color, w=324, tab_w=104):
    """高度按条目数自动算，保证文字永远落在框里"""
    h = TOP_PAD + ITEM_H * len(items) + 12
    stroke, fill = color
    th = 24
    d.rectangle([P(x, y + th), P(x + w, y + h)], fill=fill, outline=stroke, width=2 * S)
    d.rectangle([P(x, y), P(x + tab_w, y + th)], fill=fill, outline=stroke, width=2 * S)
    d.text(P(x + 8, y + th / 2), "package", font=f_tag, fill=stroke, anchor="lm")
    d.text(P(x + 12, y + th + 16), title, font=f_pkg, fill="#1F2933", anchor="lm")
    yy = y + TOP_PAD
    for it in items:
        d.text(P(x + 16, yy), "· " + it, font=f_item, fill="#3C4650", anchor="lm")
        yy += ITEM_H
    return h


def note(x, y, w, h, title, lines, color="#2E75B6"):
    d.rectangle([P(x, y), P(x + w, y + h)], fill="#FBFCFE", outline=color, width=2 * S)
    d.text(P(x + 14, y + 18), title, font=f_hdr, fill=color, anchor="lm")
    yy = y + 46
    for t in lines:
        d.text(P(x + 14, yy), t, font=f_tag, fill="#3C4650", anchor="lm")
        yy += 20


# ---------- 标题 ----------
d.text(P(W / 2, 36), "宿舍共享洗衣机状态监测与排队系统 · 后端体系结构包图",
       font=f_title, fill="#1F2933", anchor="mm")

# ---------- 列背景 ----------
COLS = [
    (40, 206, 612, "客户端 / 外部设备", "#F7F8FA", "#2F3A45"),
    (300, 364, 600, "接入层", "#F4F8FC", "#2E75B6"),
    (680, 364, 745, "领域层", "#F3F9F5", "#2E8B57"),
    (1060, 364, 745, "支撑层", "#F4F8FC", "#2E75B6"),
    (1440, 380, 745, "基础设施", "#FAF6F1", "#C1743A"),
]
for x, w, y2, name, bg, fg in COLS:
    d.rectangle([P(x, 74), P(x + w, y2)], fill=bg, outline="#DCE0E5", width=1 * S)
    d.text(P(x + w / 2, 92), name, font=f_hdr, fill=fg, anchor="mm")

# ---------- 客户端 / 外部设备 ----------
pkg(56, 118, "客户端（组员3/4）",
    ["学生端：状态 / 排队", "学生端：提醒 / 报修", "宿管端：看板 / 工单",
     "大屏：使用率统计"], GREY, w=190)
pkg(56, 296, "ESP32 边缘节点",
    ["电流采样", "阶段识别", "上报 + 心跳"], GREY, w=190)
pkg(56, 448, "MQTT Broker",
    ["amqtt / EMQX", "up / down 主题"], GREY, w=190)

# ---------- 接入层 ----------
pkg(320, 118, "ws",
    ["DeviceWebSocketHandler", "DevicePushService", "在线会话管理"], BLUE)
pkg(320, 268, "device.controller",
    ["DeviceController", "REST /api/devices/*", "参数校验 + Result 包装"], BLUE)
pkg(320, 420, "mqtt",
    ["MqttClientManager", "MqttMessageHandler", "报文解析 / 断线重连"], BLUE)

# ---------- 领域层 ----------
pkg(700, 118, "device.service",
    ["DeviceService / Impl", "注册·列表·详情·注销", "applyReport / logs / usage",
     "状态机校验 + 1 秒去重"], BLUE)
pkg(700, 300, "device.state",
    ["RunStateMachine", "RunState 白名单", "isValidCode() 严格校验"], BLUE)
pkg(700, 452, "device.task",
    ["HeartbeatScheduler", "60 秒判离线", "30 分钟自动释放"], BLUE)
pkg(700, 604, "biz（组员2）",
    ["QueueService / Redis", "RepairService 工单", "StatisticsService"], ORANGE)

# ---------- 支撑层 ----------
pkg(1080, 118, "device.entity",
    ["Device", "DeviceStatusLog", "RunState 枚举"], GREEN)
pkg(1080, 268, "device.mapper",
    ["DeviceMapper", "DeviceStatusLogMapper", "MyBatis-Plus"], GREEN)
pkg(1080, 418, "配置与阈值",
    ["application.yml", "application-local.yml", "washer.device.* 阈值"], GREEN)
pkg(1080, 568, "sql / 运维脚本",
    ["schema.sql 建库建表", "other/mqtt 模拟器", "CI: backend-ci.yml"], GREEN)

# ---------- 基础设施 ----------
pkg(1460, 268, "MySQL 8",
    ["washer 库", "device / device_status_log"], ORANGE, w=340)
pkg(1460, 418, "运行环境",
    ["JDK 21 + Spring Boot 3.3.5", "mvn test / package", "GitHub Actions"], ORANGE, w=340)
pkg(1460, 568, "后续接入",
    ["Redis（组员2 排队队列）", "RabbitMQ（延迟提醒）"], GREY, w=340)

# ---------- 依赖连线 ----------
# 三个前端共用同一套 REST 入口
ortho([(246, 168), (280, 168), (280, 340), (320, 340)], "#2F3A45", "HTTP", 254, 152)
# ESP32 → MQTT Broker
ortho([(152, 433), (152, 448)], GREEN[0], "publish", 162, 446, "lm")
# Broker → mqtt
ortho([(246, 506), (292, 506), (292, 488), (320, 488)], GREEN[0], "subscribe", 250, 524, "lm")
# controller → service
ortho([(644, 340), (655, 340), (655, 200), (700, 200)], BLUE[0])
# mqtt → service
ortho([(644, 500), (690, 500), (690, 260), (700, 260)], BLUE[0])
# task → service（沿空隙折上去，绕过 state）
ortho([(700, 490), (668, 490), (668, 220), (700, 220)], BLUE[0])
# service → ws（出站适配器，受控反向调用）
ortho([(700, 172), (644, 172)], BLUE[0], "push", 668, 156)
# service → state
ortho([(862, 278), (862, 300)], BLUE[0])
# service → entity
ortho([(1024, 162), (1080, 162)], BLUE[0])
# service → mapper
ortho([(1024, 235), (1052, 235), (1052, 330), (1080, 330)], BLUE[0])
# entity → mapper
ortho([(1242, 255), (1242, 268)], GREEN[0])
# mapper → MySQL
ortho([(1404, 330), (1460, 330)], ORANGE[0], "JDBC", 1432, 314)

# ---------- 说明 ----------
note(40, 772, 580, 190, "分层与依赖原则", [
    "① 只允许 客户端 → 接入层 → 领域层 → 支撑层 单向依赖；",
    "② 唯一例外：DevicePushService 是出站适配器，由领域层调用，",
    "     属受控反向调用，不算越层；",
    "③ 领域层不直接 new MQTT / JDBC 客户端，只用注入的适配器；",
    "④ 三个前端共用同一套 REST 接口，不为端上另写一套 Controller；",
    "⑤ 外部系统只出现在接入层和支撑层，领域层感知不到其存在。",
], "#2E75B6")

note(640, 772, 580, 190, "关键设计决策", [
    "① 状态流转只存在于 RunStateMachine 一处，REST 与 MQTT 共用白名单，",
    "     两个入口行为必然一致；",
    "② 两条入口都收敛到 DeviceService.applyReport()，去重与入库只有一份；",
    "③ 非法跳转不阻塞上报：设备状态保持不变，原始报文仍写入时序表，",
    "     保留真实数据，便于组员5 追查固件问题；",
    "④ 越界状态码（如 99）直接拒绝，防止被 of() 兜底成空闲而放行；",
    "⑤ 阈值（1 秒去重 / 60 秒离线 / 30 分钟释放）全部外置到配置。",
], "#2E8B57")

note(1240, 772, 580, 190, "与组员2 / 组员4 的协作边界", [
    "① 契约一：device.entity / DeviceStatusLog，他人只读不写；",
    "② 契约二：common.Result 统一返回结构，错误码语义共享；",
    "③ 契约三：WebSocket 消息 {type, deviceNo, runState, remainingSec,",
    "     onlineStatus, currentUserNo, faultCode, ts}，组员4 按此解析，",
    "     组员1 不得随意改字段名；",
    "④ 组员2 的排队逻辑不改 device 表的 run_state，只用查询结果，",
    "     避免两个模块同时写同一张表造成状态打架。",
], "#C1743A")

out = r"C:\Users\19095\Doubao\chats\2026-11-22\new-chat\washing-machine-system\model\包图-后端分层结构.png"
img.save(out, "PNG", optimize=True)
print("saved:", out, img.size)

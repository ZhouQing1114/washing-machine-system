# -*- coding: utf-8 -*-
"""
用 PIL 手绘《设计规格说明书》3.6 需要的 UML 部署图。
节点用 3D 立方体表示（«device»），内部构件用 «artifact» 小方框，
通信路径标协议与端口。
"""
import math
from PIL import Image, ImageDraw, ImageFont

S = 2
W, H = 1640, 880
img = Image.new("RGB", (W * S, H * S), "white")
d = ImageDraw.Draw(img)

F = r"C:\Windows\Fonts"
f_title = ImageFont.truetype(F + r"\simhei.ttf", 21 * S)
f_node = ImageFont.truetype(F + r"\simhei.ttf", 14 * S)
f_art = ImageFont.truetype(F + r"\msyh.ttc", 12 * S)
f_tag = ImageFont.truetype(F + r"\msyh.ttc", 10 * S)
f_note = ImageFont.truetype(F + r"\msyh.ttc", 11 * S)

BLUE = ("#2E75B6", "#EAF2FA")
GREEN = ("#2E8B57", "#E8F4ED")
ORANGE = ("#C1743A", "#FBEFE5")
PURPLE = ("#7A5AA6", "#EAE2F3")
GREY = ("#6B747D", "#F3F4F6")


def P(x, y):
    return (x * S, y * S)


def node3d(x, y, w, h, title, color, dashed=False, depth=12):
    """UML 部署图的 3D 节点框"""
    stroke, fill = color
    # 右侧面
    d.polygon([P(x + w, y), P(x + w + depth, y - depth),
               P(x + w + depth, y + h - depth), P(x + w, y + h)], fill="#FFFFFF")
    # 顶面
    d.polygon([P(x, y), P(x + depth, y - depth),
               P(x + w + depth, y - depth), P(x + w, y)], fill="#FFFFFF")
    d.rectangle([P(x, y), P(x + w, y + h)], fill=fill, outline=stroke, width=2 * S)
    if dashed:
        d.line([P(x + w, y), P(x + w + depth, y - depth)], fill=stroke, width=2 * S)
        d.line([P(x + depth, y - depth), P(x + w + depth, y - depth)], fill=stroke, width=2 * S)
        d.line([P(x + w + depth, y - depth), P(x + w + depth, y + h - depth)], fill=stroke, width=2 * S)
    d.text(P(x + 12, y - 2), "«device»", font=f_tag, fill=stroke, anchor="ls")
    d.text(P(x + 12, y + 20), title, font=f_node, fill="#1F2933", anchor="lm")


def artifact(x, y, w, h, name, lines, color):
    stroke, fill = color
    d.rectangle([P(x, y), P(x + w, y + h)], fill="#FFFFFF", outline=stroke, width=2 * S)
    d.text(P(x + 8, y + 13), "«artifact»", font=f_tag, fill=stroke, anchor="lm")
    d.text(P(x + 8, y + 30), name, font=f_art, fill="#1F2933", anchor="lm")
    yy = y + 48
    for t in lines:
        d.text(P(x + 8, yy), t, font=f_tag, fill="#5C6670", anchor="lm")
        yy += 16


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


def arrow(p1, p2, color="#6B747D", label="", lx=None, ly=None, anchor="mm", dash=None):
    line(p1, p2, color, 2, dash)
    dx, dy = p2[0] - p1[0], p2[1] - p1[1]
    ang = math.atan2(dy, dx)
    for off in (155, -155):
        a = ang + math.radians(off)
        d.line([P(*p2), P(p2[0] + 7 * math.cos(a), p2[1] + 7 * math.sin(a))],
               fill=color, width=2 * S)
    if label:
        d.text(P(lx, ly), label, font=f_tag, fill=color, anchor=anchor)


def note(x, y, w, h, title, lines, color="#2E75B6"):
    d.rectangle([P(x, y), P(x + w, y + h)], fill="#FBFCFE", outline=color, width=2 * S)
    d.text(P(x + 12, y + 16), title, font=f_node, fill=color, anchor="lm")
    yy = y + 40
    for t in lines:
        d.text(P(x + 12, yy), t, font=f_note, fill="#3C4650", anchor="lm")
        yy += 18


# ---------- 标题 ----------
d.text(P(W / 2, 34), "宿舍共享洗衣机系统 · 部署图（本机演示环境）",
       font=f_title, fill="#1F2933", anchor="mm")

# ---------- 演示主机 ----------
node3d(390, 150, 560, 440, "演示主机 · Windows 11 笔记本", BLUE)
d.text(P(402, 196), "OS: Windows 11 · JDK 21 · MySQL 8.0.46", font=f_tag, fill="#5C6670", anchor="lm")

artifact(410, 214, 240, 108, "amqtt broker", ["MQTT broker", "tcp 监听 :1883", "匿名接入（演示用）"], GREEN)
artifact(410, 340, 240, 108, "MySQL 8", ["数据库 washer", "表 device / device_status_log", "jdbc 监听 :3306"], ORANGE)
artifact(700, 214, 230, 176, "washer-backend.jar", ["Spring Boot 3.3.5", "http  :8080",
                                                    "ws    /ws/devices", "读 application-local.yml"], BLUE)
d.text(P(410, 480), "启动顺序：MySQL → broker → backend", font=f_tag, fill="#5C6670", anchor="lm")
d.text(P(410, 502), "演示端口：8080（后端） / 1883（MQTT） / 3306（MySQL）", font=f_tag, fill="#5C6670", anchor="lm")
d.text(P(410, 524), "无需公网 IP，本机 127.0.0.1 访问即可", font=f_tag, fill="#5C6670", anchor="lm")

# 主机内部构件间通信
arrow((650, 262), (700, 262), BLUE[0], "MQTT", 652, 248)
arrow((650, 388), (700, 388), BLUE[0], "JDBC", 652, 374)

# ---------- 边缘节点 ----------
node3d(60, 270, 250, 170, "边缘节点 · ESP32", GREY)
d.text(P(72, 320), "Wokwi 仿真 / 实物可选", font=f_tag, fill="#5C6670", anchor="lm")
d.text(P(72, 342), "电流钳采样 + 阶段识别", font=f_tag, fill="#5C6670", anchor="lm")
d.text(P(72, 364), "上报 washer/up/{deviceNo}", font=f_tag, fill="#5C6670", anchor="lm")
d.text(P(72, 386), "心跳 washer/heartbeat", font=f_tag, fill="#5C6670", anchor="lm")

# ---------- 客户端 ----------
node3d(1080, 150, 420, 120, "学生手机 · 微信小程序", ORANGE)
d.text(P(1092, 200), "开发者工具 / 真机调试", font=f_tag, fill="#5C6670", anchor="lm")
d.text(P(1092, 222), "列表 · 详情 · 排队 · 报修", font=f_tag, fill="#5C6670", anchor="lm")

node3d(1080, 320, 420, 120, "宿管电脑 · Web 端浏览器", PURPLE)
d.text(P(1092, 370), "设备看板 · 故障告警 · 工单", font=f_tag, fill="#5C6670", anchor="lm")
d.text(P(1092, 392), "统计报表 · 导出", font=f_tag, fill="#5C6670", anchor="lm")

node3d(1080, 490, 420, 120, "大屏 · 浏览器全屏", PURPLE)
d.text(P(1092, 540), "ECharts 实时状态分布", font=f_tag, fill="#5C6670", anchor="lm")
d.text(P(1092, 562), "楼栋空闲排名", font=f_tag, fill="#5C6670", anchor="lm")

# ---------- 通信路径 ----------
# ESP32 → 主机（MQTT）
arrow((310, 355), (390, 300), GREEN[0], "MQTT :1883", 314, 296, "lm")
# 手机 → 主机（HTTP 请求）
arrow((1080, 195), (950, 195), ORANGE[0], "HTTP :8080", 1015, 182)
# 主机 → 手机（WS 推送）
arrow((950, 245), (1080, 245), ORANGE[0], "WS 推送", 1015, 232)
# 宿管电脑 → 主机
arrow((1080, 380), (966, 380), PURPLE[0], "HTTP :8080 / WS", 1004, 366)
# 大屏 → 主机
arrow((1080, 550), (966, 550), PURPLE[0], "WS :8080", 1016, 536)

# ---------- CI ----------
node3d(390, 690, 300, 130, "GitHub Actions", GREEN)
d.text(P(402, 738), "ubuntu-latest · JDK 21", font=f_tag, fill="#5C6670", anchor="lm")
d.text(P(402, 760), "mvn test + package", font=f_tag, fill="#5C6670", anchor="lm")
arrow((540, 590), (540, 690), GREEN[0], "push（经本地转发）", 546, 640, "lm", dash=6)

# ---------- 可选云方案 ----------
node3d(60, 690, 250, 150, "云主机（可选）", GREY, dashed=True)
d.text(P(72, 740), "上云时把「演示主机」整体", font=f_tag, fill="#5C6670", anchor="lm")
d.text(P(72, 762), "替换为一台云主机，", font=f_tag, fill="#5C6670", anchor="lm")
d.text(P(72, 784), "构件与端口完全不变", font=f_tag, fill="#5C6670", anchor="lm")

# ---------- 说明 ----------
note(720, 690, 540, 130, "部署约束（答辩要讲的三点）", [
    "① 单机部署是为了「零成本 + 零翻车」，所有构件都在一台机器上，",
    "     演示时不依赖宿舍网络、不依赖外网。",
    "② 端口全部用默认值，换机器只需改 application-local.yml 的数据库密码。",
    "③ 上云方案与本图同构：换掉主机节点即可，代码和配置不改。",
], "#2E75B6")

note(1280, 650, 320, 160, "图例", [
    "«device»  部署节点（一台机器）",
    "«artifact» 节点上运行的构件",
    "实线箭头  通信路径 + 协议端口",
    "虚线      可选 / 非必备路径",
    "灰色虚线框  上云替换方案",
], "#6B747D")

out = r"C:\Users\19095\Doubao\chats\2026-11-22\new-chat\washing-machine-system\model\部署图-本机演示环境.png"
img.save(out, "PNG", optimize=True)
print("saved:", out, img.size)

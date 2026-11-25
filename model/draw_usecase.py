# -*- coding: utf-8 -*-
import math
from PIL import Image, ImageDraw, ImageFont

S = 2
W, H = 2200, 1420
img = Image.new("RGB", (W * S, H * S), "white")
d = ImageDraw.Draw(img)

def f(size): return ImageFont.truetype(r"C:\Windows\Fonts\simhei.ttf", size * S)
f_title = f(20); f_uc = f(13); f_actor = f(15)
f_lbl = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 12 * S)
f_leg = f(13)

COL = {
    1: ("#2E75B6", "#DCE9F7", "组员1 · 后端设备域"),
    2: ("#2E8B57", "#DFF0E6", "组员2 · 后端业务域"),
    3: ("#E28A3B", "#FCEBDC", "组员3 · 小程序学生端"),
    4: ("#7A5AA6", "#EAE2F3", "组员4 · 管理端与数据大屏"),
    5: ("#C0504D", "#F6E0DE", "组员5 · 边缘固件与算法"),
}

def P(x, y): return (x * S, y * S)

def line(p1, p2, color="#6B747D", width=2, dash=None):
    x1, y1 = p1; x2, y2 = p2
    if dash:
        dx, dy = x2 - x1, y2 - y1
        dist = math.hypot(dx, dy)
        if dist == 0: return
        ux, uy = dx / dist, dy / dist
        t = 0
        while t < dist:
            a, b = t, min(t + dash, dist)
            d.line([P(x1 + ux * a, y1 + uy * a), P(x1 + ux * b, y1 + uy * b)], fill=color, width=width * S)
            t += dash * 1.7
    else:
        d.line([P(x1, y1), P(x2, y2)], fill=color, width=width * S)

def arrow_head(p_from, p_to, color="#6B747D", size=9):
    dx, dy = p_to[0] - p_from[0], p_to[1] - p_from[1]
    ang = math.atan2(dy, dx)
    a1 = ang + math.radians(155); a2 = ang - math.radians(155)
    p1 = (p_to[0] + size * math.cos(a1), p_to[1] + size * math.sin(a1))
    p2 = (p_to[0] + size * math.cos(a2), p_to[1] + size * math.sin(a2))
    d.polygon([P(*p_to), P(*p1), P(*p2)], fill=color)

def uc(cx, cy, text, owner, w=238, h=72):
    stroke, fill, _ = COL[owner]
    d.ellipse([P(cx - w / 2, cy - h / 2), P(cx + w / 2, cy + h / 2)],
              fill=fill, outline=stroke, width=2 * S)
    d.text(P(cx, cy), text, font=f_uc, fill="#1F2933", anchor="mm")

def actor(cx, cy, name):
    c = "#3C4650"
    r = 11
    d.ellipse([P(cx - r, cy - r), P(cx + r, cy + r)], outline=c, width=2 * S)
    line((cx, cy + r), (cx, cy + r + 26), c, 2)
    line((cx - 16, cy + r + 10), (cx + 16, cy + r + 10), c, 2)
    line((cx, cy + r + 26), (cx - 13, cy + r + 48), c, 2)
    line((cx, cy + r + 26), (cx + 13, cy + r + 48), c, 2)
    d.text(P(cx, cy + r + 60), name, font=f_actor, fill="#1F2933", anchor="mm")

# ---------- 系统边界 ----------
BX1, BY1, BX2, BY2 = 380, 62, 1860, 1300
d.rectangle([P(BX1, BY1), P(BX2, BY2)], outline="#9AA3AB", width=2 * S)
d.text(P((BX1 + BX2) / 2, 100), "宿舍共享洗衣机状态监测与排队系统",
       font=f_title, fill="#1F2933", anchor="mm")

# ---------- 用例 ----------
pos = {}
SC, AC = 680, 1500

stu = [
    ("B1", "注册 / 登录", 2, 140),
    ("C1", "查看洗衣机状态", 3, 240),
    ("C2", "查看剩余时间", 3, 340),
    ("C3", "查看排队进度", 3, 440),
    ("B2", "加入排队", 2, 540),
    ("B3", "取消排队", 2, 640),
    ("C4", "接收洗好提醒", 3, 740),
    ("C5", "提交报修", 3, 840),
]
for k, t, o, y in stu:
    pos[k] = (SC, y, t, o)

adm = [
    ("D1", "设备看板监控", 4, 140),
    ("D2", "故障告警查看", 4, 260),
    ("D3", "处理报修工单", 4, 380),
    ("D4", "使用统计报表", 4, 500),
    ("A1", "设备信息维护", 1, 620),
]
for k, t, o, y in adm:
    pos[k] = (AC, y, t, o)

dev = [
    ("E1", "采集电流数据", 5, 560, 1000),
    ("E2", "识别运行阶段", 5, 830, 1000),
    ("E3", "上报运行数据", 5, 1100, 1000),
    ("E4", "设备心跳上报", 5, 1370, 1000),
    ("E5", "剩余时长预测", 5, 1640, 1000),
    # 组员1 的后端用例（由上报/心跳触发）
    ("A2", "接收并解析上报", 1, 1100, 1110),
    ("A4", "实时状态推送", 1, 1100, 1220),
    ("A3", "设备在线判定", 1, 1370, 1110),
    # 组员2 的定时任务用例
    ("B4", "排队叫号与超时释放", 2, 560, 1110),
    ("B5", "提醒消息触发", 2, 560, 1220),
]
for k, t, o, x, y in dev:
    pos[k] = (x, y, t, o)

for k, (x, y, t, o) in pos.items():
    uc(x, y, t, o)

# ---------- 参与者 ----------
actor(150, 380, "学生")
actor(1970, 380, "宿管员")
actor(150, 900, "边缘节点\n(ESP32)")
actor(150, 1140, "定时任务")

# ---------- 关联线 ----------
stu_a = (172, 400)
for k in ["B1", "C1", "C2", "C3", "B2", "B3", "C4", "C5"]:
    x, y, _, _ = pos[k]
    line(stu_a, (x - 119, y), "#6B747D", 2)

adm_a = (1948, 400)
for k in ["D1", "D2", "D3", "D4", "A1"]:
    x, y, _, _ = pos[k]
    line(adm_a, (x + 119, y), "#6B747D", 2)

# 边缘节点 -> 5 个设备用例（从上方连线，避免穿过其他用例）
edg_a = (150, 900)
for k in ["E1", "E2", "E3", "E4", "E5"]:
    x, y, _, _ = pos[k]
    line(edg_a, (x, y - 36), "#6B747D", 2)

# 定时任务 -> 两个定时用例
tim_a = (150, 1140)
for k in ["B4", "B5"]:
    x, y, _, _ = pos[k]
    line(tim_a, (x - 119, y), "#6B747D", 2)

# ---------- «extend»：查看剩余时间 -> 查看洗衣机状态 ----------
line((SC, 304), (SC, 278), "#B9793B", 2, dash=6)
arrow_head((SC, 304), (SC, 276), "#B9793B", 7)
d.text(P(SC + 10, 291), "«extend»", font=f_lbl, fill="#B9793B", anchor="lm")

# ---------- «include»：上报运行数据 -> 接收并解析上报 ----------
line((1100, 1036), (1100, 1074), "#C0504D", 2, dash=6)
arrow_head((1100, 1036), (1100, 1076), "#C0504D", 7)
d.text(P(1110, 1055), "«include»", font=f_lbl, fill="#C0504D", anchor="lm")

# ---------- «include»：设备心跳上报 -> 设备在线判定 ----------
line((1370, 1036), (1370, 1074), "#C0504D", 2, dash=6)
arrow_head((1370, 1036), (1370, 1076), "#C0504D", 7)
d.text(P(1380, 1055), "«include»", font=f_lbl, fill="#C0504D", anchor="lm")

# ---------- «include»：接收并解析上报 -> 实时状态推送 ----------
line((1100, 1146), (1100, 1184), "#2E75B6", 2, dash=6)
arrow_head((1100, 1146), (1100, 1186), "#2E75B6", 7)
d.text(P(1110, 1165), "«include»", font=f_lbl, fill="#2E75B6", anchor="lm")

# ---------- 图例 ----------
LY = 1360
d.text(P(BX1, LY - 26), "用例归属（共 23 个用例，颜色 = 负责人）：",
       font=f_leg, fill="#1F2933", anchor="lm")
lx = BX1
for i in range(1, 6):
    stroke, fill, label = COL[i]
    d.rectangle([P(lx, LY), P(lx + 24, LY + 16)], fill=fill, outline=stroke, width=2 * S)
    d.text(P(lx + 32, LY + 8), label, font=f_leg, fill="#1F2933", anchor="lm")
    lx += 320

out = r"C:\Users\19095\Doubao\chats\2026-11-22\new-chat\washing-machine-system\model\用例图-洗衣机状态监测与排队系统.png"
img.save(out, "PNG", optimize=True)
print("saved:", out, img.size)

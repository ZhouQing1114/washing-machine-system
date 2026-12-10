# -*- coding: utf-8 -*-
"""画 applyReport 的算法活动图（UML activity diagram）。

竖向主流程 + 右侧早退分支，每个早退分支自带结束节点，
避免多条线汇聚到同一个结束点造成互相穿越。
"""

import math
from PIL import Image, ImageDraw, ImageFont

S = 2
F_HEI = r"C:\Windows\Fonts\simhei.ttf"
F_YH = r"C:\Windows\Fonts\msyh.ttc"

INK = "#1F2933"
MUT = "#6B747D"
LINE = "#5E6873"
BLUE = "#2E75B6"
GREEN = "#2E8B57"
ORANGE = "#C1743A"
GREY = "#7A8794"

W, H = 1480, 2010
CX = 520           # 主列中心
BX1, BX2 = 800, 1180  # 分支框左右
EX = 1250          # 结束节点


def font(size, yh=False):
    return ImageFont.truetype(F_YH if yh else F_HEI, size * S)


img = Image.new("RGB", (W * S, H * S), "white")
d = ImageDraw.Draw(img)
f_tab = font(15, True)
f_box = font(12.5, True)
f_lbl = font(11.5, True)


def P(x, y):
    return (x * S, y * S)


def text(xy, s, f, fill=INK, anchor="mm"):
    d.text(P(*xy), s, font=f, fill=fill, anchor=anchor)


def arrow(pts, color=LINE, dash=False, head=True):
    if dash:
        for i in range(len(pts) - 1):
            (x1, y1), (x2, y2) = pts[i], pts[i + 1]
            dist = math.hypot(x2 - x1, y2 - y1)
            if dist == 0:
                continue
            ux, uy = (x2 - x1) / dist, (y2 - y1) / dist
            t = 0
            while t < dist:
                a, b = t, min(t + 8, dist)
                d.line([P(x1 + ux * a, y1 + uy * a), P(x1 + ux * b, y1 + uy * b)],
                       fill=color, width=2 * S)
                t += 15
    else:
        d.line([P(x, y) for x, y in pts], fill=color, width=2 * S, joint="curve")
    if head:
        tip, frm = pts[-1], pts[-2]
        ang = math.atan2(tip[1] - frm[1], tip[0] - frm[0])
        a1, a2 = ang + math.radians(152), ang - math.radians(152)
        p1 = (tip[0] + 11 * math.cos(a1), tip[1] + 11 * math.sin(a1))
        p2 = (tip[0] + 11 * math.cos(a2), tip[1] + 11 * math.sin(a2))
        d.polygon([P(*tip), P(*p1), P(*p2)], fill=color)


def action(cx, top, lines, color=BLUE, w=400, h=None):
    if h is None:
        h = 22 * len(lines) + 22
    x1, x2 = cx - w // 2, cx + w // 2
    d.rounded_rectangle([P(x1, top), P(x2, top + h)], radius=10 * S,
                        fill="#F6F9FD", outline=color, width=2 * S)
    for i, ln in enumerate(lines):
        text((cx, top + h / 2 + (i - (len(lines) - 1) / 2) * 22), ln, f_box)
    return x1, top, x2, top + h


def decision(cx, top, lines, w=320, h=120):
    x1, x2 = cx - w // 2, cx + w // 2
    y1, y2 = top, top + h
    cy = (y1 + y2) / 2
    pts = [P(cx, y1), P(x2, cy), P(cx, y2), P(x1, cy)]
    d.polygon(pts, fill="#FFFCF3", outline=ORANGE, width=2 * S)
    for i, ln in enumerate(lines):
        text((cx, cy + (i - (len(lines) - 1) / 2) * 20), ln, f_box)
    return x1, y1, x2, y2, cy


def start(cx, y):
    d.ellipse([P(cx - 13, y - 13), P(cx + 13, y + 13)], fill=INK)
    return y + 13


def end(cx, y, r=14):
    d.ellipse([P(cx - r, y - r), P(cx + r, y + r)], outline=INK, width=2 * S)
    d.ellipse([P(cx - r + 4, y - r + 4), P(cx + r - 4, y + r - 4)], fill=INK)


def tag(x, y, s):
    text((x, y), s, f_lbl, MUT)


# ---------------------------------------------------------------- 标题
text((40, 34), "3.4 算法活动图：applyReport 处理一条设备上报", f_tab, INK, anchor="lm")
text((W - 40, 34), "SDS 1.0 · 3.4", f_lbl, MUT, anchor="rm")
arrow([(40, 56), (W - 40, 56)], "#DCE3EA", head=False)

y = 80
start(CX, y)
y += 13

def next_top(prev_bottom, gap=44):
    return prev_bottom + gap

# 1 入口
arrow([(CX, y), (CX, y + 44)])
b = action(CX, y + 44, ["handle(topic, payload)", "按主题前缀分流：上报 / 心跳"], BLUE)
y = b[3]

# 2 反序列化
arrow([(CX, y), (CX, y + 44)])
b = action(CX, y + 44, ["反序列化为 DeviceReportMsg"], BLUE)
y = b[3]

# 3 判定 deviceNo
arrow([(CX, y), (CX, y + 44)])
x1, y1, x2, y2, cy = decision(CX, y + 44, ["报文含 deviceNo？"])
y = y2
# 是分支 → 右
arrow([(x2, cy), (BX1, cy)])
b = action((BX1 + BX2) // 2, cy - 34, ["记 warn，丢弃报文"], GREY, w=BX2 - BX1)
arrow([(BX2, cy), (EX - 16, cy)])
end(EX, cy)
tag(CX + 22, y2 + 22, "是")
arrow([(CX, y2), (CX, y2 + 44)])
tag(x2 + 16, cy - 22, "否")

# 4 查设备
b = action(CX, y2 + 44, ["applyReport(msg)", "detailByNo(deviceNo) 查设备"], GREEN)
y = b[3]

# 5 判定存在
arrow([(CX, y), (CX, y + 44)])
x1, y1, x2, y2, cy = decision(CX, y + 44, ["设备存在？"])
y = y2
arrow([(x2, cy), (BX1, cy)])
action((BX1 + BX2) // 2, cy - 34, ["记 warn，返回 null"], GREY, w=BX2 - BX1)
arrow([(BX2, cy), (EX - 16, cy)])
end(EX, cy)
tag(x2 + 16, cy - 22, "否")
arrow([(CX, y2), (CX, y2 + 44)])
tag(CX + 22, y2 + 22, "是")

# 6 计算时间
b = action(CX, y2 + 44, ["计算 reportTime：优先取报文 ts"], GREEN)
y = b[3]

# 7 判定去重
arrow([(CX, y), (CX, y + 44)])
x1, y1, x2, y2, cy = decision(CX, y + 44, ["距上次上报 <", "dedupeWindowMs？"])
y = y2
arrow([(x2, cy), (BX1, cy)])
action((BX1 + BX2) // 2, cy - 34, ["直接返回当前对象，不写库"], GREY, w=BX2 - BX1)
arrow([(BX2, cy), (EX - 16, cy)])
end(EX, cy)
tag(x2 + 16, cy - 22, "是")
arrow([(CX, y2), (CX, y2 + 44)])
tag(CX + 22, y2 + 22, "否")

# 8 记录时间
b = action(CX, y2 + 44, ["lastReportMs[deviceNo] = now"], GREEN)
y = b[3]

# 9 判定状态机：拆成「改状态」与「不改状态」两条分支，再汇合
arrow([(CX, y), (CX, y + 44)])
x1, y1, x2, y2, cy = decision(CX, y + 44, ["canTransit(当前码, 上报码)？"], w=360)
y = y2
tag(CX + 22, y2 + 22, "是")
tag(x2 + 16, cy - 22, "否")

BC = (BX1 + BX2) // 2
arrow([(x2, cy), (BX1, cy)])
action(BC, cy - 33, ["记 warn：非法跳转", "不改 runState"], GREY, w=BX2 - BX1)
arrow([(CX, y2), (CX, y2 + 40)])
A = action(CX, y2 + 40, ["d.setRunState(上报码)"], GREEN)

merge_y = A[3] + 56
arrow([(CX, A[3]), (CX, merge_y - 12)])
arrow([(BC, cy + 33), (BC, merge_y), (CX + 18, merge_y)])
d.polygon([P(CX, merge_y - 12), P(CX + 18, merge_y), P(CX, merge_y + 12),
           P(CX - 18, merge_y)], fill="#FFFCF3", outline=ORANGE, width=2 * S)
arrow([(CX, merge_y + 12), (CX, merge_y + 52)])

# 10 刷新字段
b = action(CX, merge_y + 52, ["刷新 remainingSec / faultCode /",
                              "firmwareVer / onlineStatus=1 / lastReport"], GREEN, w=460)
y = b[3]

# 11 写主表
arrow([(CX, y), (CX, y + 44)])
b = action(CX, y + 44, ["deviceMapper.updateById(d)"], GREEN, w=460)
y = b[3]

# 12 写日志
arrow([(CX, y), (CX, y + 44)])
b = action(CX, y + 44, ["statusLogMapper.insert(row)", "（记录设备原始上报状态）"], GREEN, w=460)
y = b[3]

# 13 推送
arrow([(CX, y), (CX, y + 44)])
b = action(CX, y + 44, ["pushService.pushState(d)"], GREEN, w=460)
y = b[3]

arrow([(CX, y), (CX, y + 44)])
end(CX, y + 44)

# ---------------------------------------------------------------- 图例
ly = y + 100
items = [(BLUE, "接入层动作"), (GREEN, "业务层动作"), (GREY, "异常出口"),
         (ORANGE, "判定节点")]
lx = 40
for color, name in items:
    d.rounded_rectangle([P(lx, ly - 9), P(lx + 26, ly + 9)], radius=4 * S,
                        fill="#F6F9FD", outline=color, width=2 * S)
    text((lx + 34, ly), name, f_lbl, MUT, anchor="lm")
    lx += 220
text((40, ly + 34), "注：右侧四个早退出口均为「不中断订阅」设计，异常只记日志并结束本次处理。",
     f_lbl, MUT, anchor="lm")

out = r"C:\Users\19095\Doubao\chats\2026-11-22\new-chat\washing-machine-system\model\活动图-applyReport算法.png"
img.resize((W, H), Image.LANCZOS).save(out, "PNG", optimize=True)
print("saved:", out, W, H)

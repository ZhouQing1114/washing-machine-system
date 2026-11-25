# -*- coding: utf-8 -*-
"""
用 PIL 手绘《设计规格说明书》3.2 用户界面设计需要的「界面跳转关系图」。
上行：小程序学生端；下行：Web 宿管端 + 数据大屏。
"""
from PIL import Image, ImageDraw, ImageFont

S = 2
W, H = 1560, 780
img = Image.new("RGB", (W * S, H * S), "white")
d = ImageDraw.Draw(img)

F = r"C:\Windows\Fonts"
f_title = ImageFont.truetype(F + r"\simhei.ttf", 21 * S)
f_box = ImageFont.truetype(F + r"\msyh.ttc", 12 * S)
f_box_b = ImageFont.truetype(F + r"\simhei.ttf", 12 * S)
f_tag = ImageFont.truetype(F + r"\msyh.ttc", 11 * S)
f_row = ImageFont.truetype(F + r"\simhei.ttf", 14 * S)


def P(x, y):
    return (x * S, y * S)


def box(x, y, w, h, title, sub, color, fill):
    d.rounded_rectangle([P(x, y), P(x + w, y + h)], radius=8 * S,
                        fill=fill, outline=color, width=2 * S)
    d.text(P(x + w / 2, y + 22), title, font=f_box_b, fill="#1F2933", anchor="mm")
    yy = y + 44
    for s in sub:
        d.text(P(x + w / 2, yy), s, font=f_tag, fill="#4A5560", anchor="mm")
        yy += 17


def arrow(p1, p2, color="#6B747D", label="", ly=None):
    d.line([P(*p1), P(*p2)], fill=color, width=2 * S)
    x, y = p2
    dx, dy = p2[0] - p1[0], p2[1] - p1[1]
    import math
    ang = math.atan2(dy, dx)
    for off in (150, -150):
        a = ang + math.radians(off)
        d.line([P(x, y), P(x + 7 * math.cos(a), y + 7 * math.sin(a))], fill=color, width=2 * S)
    if label:
        d.text(P((p1[0] + p2[0]) / 2, ly if ly else p1[1] - 10),
               label, font=f_tag, fill="#7A828A", anchor="mm")


d.text(P(W / 2, 34), "宿舍共享洗衣机系统 · 用户界面跳转关系图",
       font=f_title, fill="#1F2933", anchor="mm")

# ================= 学生端 =================
d.text(P(60, 120), "① 小程序 · 学生端（组员3）", font=f_row, fill="#C1743A", anchor="lm")
STU = ("#C1743A", "#FBEFE5")
box(60, 150, 190, 92, "登录 / 绑定", ["微信授权", "学号绑定"], *STU)
box(300, 150, 200, 92, "机器列表", ["按楼栋筛选", "空闲 / 使用中 标记"], *STU)
box(550, 150, 200, 92, "机器详情", ["当前阶段", "剩余时间 / 排队人数"], *STU)
box(800, 150, 190, 92, "排队确认", ["选机器 → 取号", "显示预计等待"], *STU)
box(1040, 150, 220, 92, "我的排队", ["进度 / 取消", "洗好提醒开关"], *STU)
box(550, 290, 200, 78, "报修提交", ["故障类型 + 描述", "现场照片"], *STU)
box(800, 290, 190, 78, "我的报修", ["进度跟踪", "处理结果"], *STU)

arrow((250, 196), (300, 196), "#C1743A")
arrow((500, 196), (550, 196), "#C1743A")
arrow((750, 196), (800, 196), "#C1743A")
arrow((990, 196), (1040, 196), "#C1743A")
arrow((650, 242), (650, 290), "#C1743A", "遇到故障", 262)
arrow((750, 329), (800, 329), "#C1743A")

# ================= 宿管端 =================
d.text(P(60, 430), "② Web · 宿管端 + 数据大屏（组员4）", font=f_row, fill="#7A5AA6", anchor="lm")
ADM = ("#7A5AA6", "#EAE2F3")
box(60, 460, 190, 92, "账号登录", ["工号 + 密码", "角色权限校验"], *ADM)
box(300, 460, 210, 92, "设备看板", ["楼栋分组卡片", "状态色块 + 在线标记"], *ADM)
box(560, 460, 200, 92, "故障告警", ["故障设备列表", "告警时间 / 等级"], *ADM)
box(810, 460, 200, 92, "工单处理", ["接单 / 派单", "处理结果回填"], *ADM)
box(1060, 460, 200, 92, "统计报表", ["使用率 / 空闲率", "导出 Excel"], *ADM)
box(1060, 600, 200, 78, "数据大屏", ["ECharts 实时大屏", "楼栋空闲排名"], *ADM)
box(300, 600, 210, 78, "设备信息维护", ["注册 / 编辑 / 注销", "楼栋与编号管理"], "#2E75B6", "#EAF2FA")

arrow((250, 506), (300, 506), "#7A5AA6")
arrow((510, 506), (560, 506), "#7A5AA6")
arrow((760, 506), (810, 506), "#7A5AA6")
arrow((1010, 506), (1060, 506), "#7A5AA6")
arrow((300, 639), (300, 552), "#2E75B6")
ortho_arrow = None
d.line([P(1160, 552), P(1160, 600)], fill="#7A5AA6", width=2 * S)
import math as _m
for off in (150, -150):
    a = _m.radians(90) + _m.radians(off)
    d.line([P(1160, 600), P(1160 + 7 * _m.cos(a), 600 + 7 * _m.sin(a))], fill="#7A5AA6", width=2 * S)
d.text(P(1148, 574), "点击「大屏」", font=f_tag, fill="#7A828A", anchor="rm")

# ================= 图例 =================
d.rectangle([P(60, 720), P(76, 736)], fill="#FBEFE5", outline="#C1743A", width=2 * S)
d.text(P(84, 728), "组员3 负责页面", font=f_tag, fill="#3C4650", anchor="lm")
d.rectangle([P(220, 720), P(236, 736)], fill="#EAE2F3", outline="#7A5AA6", width=2 * S)
d.text(P(244, 728), "组员4 负责页面", font=f_tag, fill="#3C4650", anchor="lm")
d.rectangle([P(380, 720), P(396, 736)], fill="#EAF2FA", outline="#2E75B6", width=2 * S)
d.text(P(404, 728), "组员1 提供的接口支撑页面", font=f_tag, fill="#3C4650", anchor="lm")
d.text(P(680, 728), "注：箭头表示用户的自然跳转方向；登录与鉴权接口由组员2 统一提供，页面不重复实现。",
       font=f_tag, fill="#5C6670", anchor="lm")

out = r"C:\Users\19095\Doubao\chats\2026-11-22\new-chat\washing-machine-system\model\界面跳转图.png"
img.save(out, "PNG", optimize=True)
print("saved:", out, img.size)

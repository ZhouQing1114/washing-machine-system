# -*- coding: utf-8 -*-
"""画 3.5 数据设计的表结构关系图（两张表 + 1:0..* 关联）。"""

import math
from PIL import Image, ImageDraw, ImageFont

S = 2
F_HEI = r"C:\Windows\Fonts\simhei.ttf"
F_YH = r"C:\Windows\Fonts\msyh.ttc"
F_MONO = r"C:\Windows\Fonts\consola.ttf"

INK = "#1F2933"
MUT = "#6B747D"
LINE = "#5E6873"
BLUE = "#2E75B6"
ORANGE = "#C1743A"
GREY = "#B9C2CB"

W, H = 1520, 820


def font(path, size):
    return ImageFont.truetype(path, size * S)


img = Image.new("RGB", (W * S, H * S), "white")
d = ImageDraw.Draw(img)
f_big = font(F_YH, 19)
f_tab = font(F_YH, 15)
f_name = font(F_MONO, 12)
f_type = font(F_MONO, 11.5)
f_lbl = font(F_HEI, 11.5)


def P(x, y):
    return (x * S, y * S)


def text(xy, s, f, fill=INK, anchor="lm"):
    d.text(P(*xy), s, font=f, fill=fill, anchor=anchor)


def table(x, y, w, title, rows, color):
    """rows: (字段, 类型, 标记)"""
    h_head = 46
    h_row = 25
    h = h_head + h_row * len(rows) + 8
    d.rectangle([P(x, y), P(x + w, y + h)], fill="white", outline=color, width=2 * S)
    d.rectangle([P(x, y), P(x + w, y + h_head)], fill=color)
    text((x + w / 2, y + h_head / 2), title, f_tab, "white", anchor="mm")

    yy = y + h_head + 4
    for i, (nm, tp, tag) in enumerate(rows):
        if i % 2 == 1:
            d.rectangle([P(x + 1, yy), P(x + w - 1, yy + h_row)], fill="#F7F9FC")
        text((x + 14, yy + h_row / 2), nm, f_name, INK)
        text((x + w * 0.42, yy + h_row / 2), tp, f_type, MUT)
        if tag:
            tc = ORANGE if tag in ("PK", "UK") else BLUE
            tw = d.textlength(tag, font=f_lbl) / S
            d.rounded_rectangle([P(x + w - tw - 22, yy + 4.5), P(x + w - 10, yy + h_row - 4.5)],
                                radius=4 * S, fill="#EFF4FA", outline=tc, width=1 * S)
            text((x + w - 16, yy + h_row / 2), tag, f_lbl, tc, anchor="rm")
        yy += h_row
    d.line([P(x, y + h_head), P(x + w, y + h_head)], fill=color, width=2 * S)
    return h


text((44, 36), "宿舍共享洗衣机系统 · 设备域数据表结构（3.5 数据设计）", f_big, INK)
text((W - 44, 36), "SDS 1.0", f_lbl, MUT, anchor="rm")
d.line([P(44, 58), P(W - 44, 58)], fill="#DCE3EA", width=2 * S)

dev_rows = [
    ("id", "BIGINT", "PK"),
    ("device_no", "VARCHAR(32)", "UK"),
    ("name", "VARCHAR(64)", ""),
    ("building", "VARCHAR(32)", "IDX"),
    ("room", "VARCHAR(32)", ""),
    ("location", "VARCHAR(64)", ""),
    ("brand", "VARCHAR(32)", ""),
    ("online_status", "TINYINT", ""),
    ("run_state", "TINYINT", "IDX"),
    ("fault_code", "VARCHAR(32)", ""),
    ("remaining_sec", "INT", ""),
    ("current_user_no", "VARCHAR(32)", ""),
    ("firmware_ver", "VARCHAR(32)", ""),
    ("last_heartbeat", "DATETIME", ""),
    ("last_report", "DATETIME", ""),
    ("deleted", "TINYINT", ""),
    ("created_at", "DATETIME", ""),
    ("updated_at", "DATETIME", ""),
]
log_rows = [
    ("id", "BIGINT", "PK"),
    ("device_no", "VARCHAR(32)", "IDX"),
    ("run_state", "TINYINT", ""),
    ("current_a", "DECIMAL(6,3)", ""),
    ("power_w", "DECIMAL(8,2)", ""),
    ("remaining_sec", "INT", ""),
    ("report_time", "DATETIME(3)", "IDX"),
    ("created_at", "DATETIME", ""),
]

DX, LX = 60, 985
DW = 600
top = 100
h1 = table(DX, top, DW, "device　设备主表（当前状态快照）", dev_rows, ORANGE)
h2 = table(LX, top, DW, "device_status_log　上报时序表（只追加）", log_rows, BLUE)

# 关联线：device.device_no → log.device_no
y_dev_no = top + 46 + 4 + 25 * 1 + 12
y_log_no = top + 46 + 4 + 25 * 1 + 12
mid_y = (y_dev_no + y_log_no) / 2
x1, x2 = DX + DW, LX
d.line([P(x1, mid_y), P(x2, mid_y)], fill=LINE, width=2 * S)
# 多重度
text((x1 + 10, mid_y - 22), "1", f_lbl, MUT)
text((x2 - 26, mid_y - 22), "0..*", f_lbl, MUT)
# 两端小标记
d.line([P(x1, mid_y - 12), P(x1, mid_y + 12)], fill=LINE, width=2 * S)
d.line([P(x2, mid_y - 10), P(x2 - 14, mid_y - 18)], fill=LINE, width=2 * S)
d.line([P(x2, mid_y + 10), P(x2 - 14, mid_y + 18)], fill=LINE, width=2 * S)

label1 = "按 device_no 关联"
label2 = "（不建外键）"
mid_x = (x1 + x2) / 2
text((mid_x, mid_y - 34), label1, f_lbl, MUT, anchor="mm")
text((mid_x, mid_y + 34), label2, f_lbl, MUT, anchor="mm")

# 说明块
ny = top + max(h1, h2) + 46
notes = [
    ("唯一索引 uk_device_no", "device_no 全局唯一，保证 MQTT 上报能唯一定位设备；也是日志关联的语义基础"),
    ("联合索引 idx_building_room", "支撑小程序「查 A 栋的空闲机」，EXPLAIN 实测走该索引，只扫 2 行"),
    ("联合索引 idx_device_time", "支撑历史曲线与使用率统计，EXPLAIN 实测为 Backward index scan，无 filesort"),
    ("逻辑删除 deleted", "MyBatis-Plus @TableLogic 自动补 deleted = 0，注销设备不删行、日志永久保留"),
    ("时间双列", "last_report 存设备侧时间，created_at/updated_at 存库侧时间，用于排查时钟偏差"),
]
yy = ny
for k, v in notes:
    d.ellipse([P(44, yy - 4), P(52, yy + 4)], fill=BLUE)
    text((64, yy), k + "：", f_lbl, INK)
    kw = d.textlength(k + "：", font=f_lbl) / S
    text((64 + kw + 4, yy), v, f_lbl, MUT)
    yy += 30

out = r"C:\Users\19095\Doubao\chats\2026-11-22\new-chat\washing-machine-system\model\数据表关系图.png"
img.resize((W, H), Image.LANCZOS).save(out, "PNG", optimize=True)
print("saved:", out, W, H)
# -*- coding: utf-8 -*-
"""画三张用例实现的顺序图（UML sequence diagram）。

三张图分别对应用例清单里的 A2 / C1 / B2：
  A2 接收并解析上报（含 A4 实时推送）
  C1 查看洗衣机状态（REST 读链路）
  B2 加入排队（跨模块只读协作）
"""

import math
from PIL import Image, ImageDraw, ImageFont

S = 2
FONT_HEI = r"C:\Windows\Fonts\simhei.ttf"
FONT_YH = r"C:\Windows\Fonts\msyh.ttc"

COL_ACTOR = "#3C4650"
COL_CTRL = "#2E75B6"
COL_ENT = "#2E8B57"
COL_UI = "#E28A3B"
COL_INFRA = "#7A5AA6"
COL_LINE = "#8A939C"
COL_INK = "#1F2933"


def font(size, yh=False):
    return ImageFont.truetype(FONT_YH if yh else FONT_HEI, size * S)


def draw_seq(title, actors, messages, out_path, step_x=250, step_y=56, top=44):
    n = len(actors)
    width = 2 * 90 + (n - 1) * step_x
    height = top + 120 + len(messages) * step_y + 90
    img = Image.new("RGB", (width * S, height * S), "white")
    d = ImageDraw.Draw(img)

    def P(x, y):
        return (x * S, y * S)

    f_name = font(13, yh=True)
    f_msg = font(12, yh=True)
    f_tab = font(14)

    # 参与者列
    xs = [90 + i * step_x for i in range(n)]

    # 外框与标题栏
    d.rectangle([P(10, 10), P(width - 10, height - 10)], outline="#B7C0C9", width=2 * S)
    d.rectangle([P(10, 10), P(10 + 320, 10 + 34)], fill="#F1F4F8", outline="#B7C0C9", width=2 * S)
    d.text(P(22, 27), title, font=f_tab, fill=COL_INK, anchor="lm")

    # 参与者头 + 生命线
    head_y1, head_y2 = top + 26, top + 70
    for i, name in enumerate(actors):
        color = COL_ACTOR
        if name.startswith("«界面»") or name.startswith("«边界»") or "页" in name or "学生" in name:
            color = COL_UI
        elif name.startswith("«控制»") or name.startswith("«服务接口»"):
            color = COL_CTRL
        elif (name.startswith("«实体»") or name.startswith("«支撑»") or name.startswith("«规则»")
              or "Mapper" in name or "Service" in name):
            color = COL_ENT
        elif "队列存储" in name or "Redis" in name or "Broker" in name or "MySQL" in name:
            color = COL_INFRA

        lines = name.split("\n")
        bw = max(140, max(d.textlength(t, font=f_name) for t in lines) / S + 28)
        bh = 30 if len(lines) == 1 else 46
        x = xs[i]
        d.rectangle([P(x - bw / 2, head_y1), P(x + bw / 2, head_y1 + bh)],
                    fill="#F7F9FC", outline=color, width=2 * S)
        for j, t in enumerate(lines):
            d.text(P(x, head_y1 + bh / 2 + (j - (len(lines) - 1) / 2) * 17), t,
                   font=f_name, fill=COL_INK, anchor="mm")

        # 生命线
        y = head_y1 + bh
        while y < height - 40:
            d.line([P(x, y), P(x, min(y + 9, height - 40))], fill=COL_LINE, width=1 * S)
            y += 16

    def arrow(x1, x2, y, label, dashed=False):
        head = 10
        if x2 > x1:
            tip, back = x2, x2 - head
        else:
            tip, back = x2, x2 + head

        if dashed:
            # 虚线 + 开口箭头（UML 返回消息）
            direction = 1 if x2 > x1 else -1
            step, seg = 9, 5
            xx = x1
            while (xx < x2) if direction > 0 else (xx > x2):
                xe = xx + direction * seg
                if (direction > 0 and xe > x2) or (direction < 0 and xe < x2):
                    xe = x2
                d.line([P(xx, y), P(xe, y)], fill="#5E6873", width=2 * S)
                xx += direction * step * 1.8
            for sgn in (1, -1):
                d.line([P(tip, y), P(back, y + sgn * 5)], fill="#5E6873", width=2 * S)
        else:
            d.line([P(x1, y), P(x2, y)], fill="#5E6873", width=2 * S)
            d.polygon([P(back, y - 5), P(back, y + 5), P(tip, y)], fill="#5E6873")

        if label:
            w = d.textlength(label, font=f_msg) / S
            if abs(x2 - x1) > 60:
                cx = (x1 + x2) / 2
            else:
                cx = max(x1, x2) + 20 + w / 2
            d.rectangle([P(cx - w / 2 - 5, y - 19), P(cx + w / 2 + 5, y - 3)], fill="white")
            d.text(P(cx, y - 11), label, font=f_msg, fill=COL_INK, anchor="mm")

    y = head_y2 + 46
    for msg in messages:
        kind = msg[0]
        if kind == "self":
            _, idx, label = msg
            x = xs[idx]
            w = d.textlength(label, font=f_msg) / S
            d.line([P(x, y - 6), P(x + 34, y - 6), P(x + 34, y + 10), P(x + 4, y + 10)],
                   fill="#5E6873", width=2 * S)
            d.polygon([P(x + 14, y + 5), P(x + 14, y + 15), P(x + 4, y + 10)], fill="#5E6873")
            d.rectangle([P(x + 40, y - 20), P(x + 44 + w, y - 2)], fill="white")
            d.text(P(x + 42, y - 11), label, font=f_msg, fill=COL_INK, anchor="lm")
        else:
            _, a, b, label = msg[0], msg[1], msg[2], msg[3]
            dashed = msg[0] == "ret"
            arrow(xs[a], xs[b], y, label, dashed=dashed)
        # 激活条
        y += step_y

    img = img.resize((width, height), Image.LANCZOS)
    img.save(out_path, "PNG", optimize=True)
    print("saved:", out_path, img.size)


# ---------------------------------------------------------------- A2
a2 = [
    "边缘节点\n(ESP32)",
    "MQTT Broker",
    "«边界»\nMqttMessage\nHandler",
    "«服务接口»\nDeviceService",
    "«规则»\nRunStateMachine",
    "«支撑»\nDeviceMapper",
    "«边界»\nDevicePushService",
    "大屏 / 小程序",
]
a2_msgs = [
    ("msg", 0, 1, "publish  washer/up/{deviceNo}"),
    ("msg", 1, 2, "handle(topic, payload)"),
    ("msg", 2, 3, "applyReport(msg)"),
    ("msg", 3, 5, "detailByNo(deviceNo)"),
    ("ret", 5, 3, "Device（当前状态、在线标记）"),
    ("msg", 3, 4, "canTransit(0 → 1)"),
    ("ret", 4, 3, "true"),
    ("msg", 3, 5, "updateById(d) / insert(row)"),
    ("ret", 5, 3, "rows = 1"),
    ("msg", 3, 6, "pushState(d)"),
    ("msg", 6, 7, "device_state 报文"),
    ("ret", 3, 2, "Device"),
]

# ---------------------------------------------------------------- C1
c1 = [
    "学生",
    "«界面»\n机器列表页",
    "«边界»\nDeviceController",
    "«服务接口»\nDeviceService",
    "«支撑»\nDeviceMapper",
    "MySQL",
]
c1_msgs = [
    ("msg", 0, 1, "选择楼栋 A"),
    ("msg", 1, 2, "GET /api/devices?building=A"),
    ("msg", 2, 3, "list(building, runState, …)"),
    ("msg", 3, 4, "selectList(wrapper)"),
    ("msg", 4, 5, "select … where deleted = 0"),
    ("ret", 5, 4, "6 行"),
    ("ret", 4, 3, "List<Device>"),
    ("ret", 3, 2, "List<Device>"),
    ("ret", 2, 1, "Result{code:0, data:[…]}"),
    ("ret", 1, 0, "卡片墙（颜色 = 运行状态）"),
]

# ---------------------------------------------------------------- B2
b2 = [
    "学生",
    "«界面»\n机器详情页",
    "«边界»\nQueueController",
    "«控制»\nWashQueueService",
    "«服务接口»\nDeviceService",
    "队列存储\n（内存 List）",
]
b2_msgs = [
    ("msg", 0, 1, "点“加入排队”"),
    ("msg", 1, 2, "POST /queue/add?userId=…"),
    ("msg", 2, 3, "addQueue(userId)"),
    ("msg", 3, 4, "detailByNo(deviceNo)　只读"),
    ("ret", 4, 3, "runState=1（洗涤）, remainingSec=1440"),
    ("self", 3, "（第二轮）校验：非空闲才可排队、重复排队拒绝"),
    ("msg", 3, 5, "add(userId)　第一轮为 List.add"),
    ("ret", 5, 3, "当前位置 = 3"),
    ("ret", 3, 2, "String：排队成功，当前位置：3"),
    ("ret", 2, 1, "Result{code:0, data:“排队成功…”}"),
    ("ret", 1, 0, "“前面还有 3 位”"),
]

if __name__ == "__main__":
    base = r"C:\Users\19095\Doubao\chats\2026-11-22\new-chat\washing-machine-system\model"
    draw_seq("sd  A2 接收并解析上报（含 A4 实时推送）", a2, a2_msgs,
             base + r"\顺序图-A2接收并解析上报.png", step_x=246, step_y=60)
    draw_seq("sd  C1 查看洗衣机状态", c1, c1_msgs,
             base + r"\顺序图-C1查看洗衣机状态.png", step_x=286, step_y=62)
    draw_seq("sd  B2 加入排队（跨模块只读协作）", b2, b2_msgs,
             base + r"\顺序图-B2加入排队.png", step_x=286, step_y=58)
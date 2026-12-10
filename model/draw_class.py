# -*- coding: utf-8 -*-
"""画设备域设计类图（UML class diagram）。

只画设备域（组员1）与业务域的边界，业务域内部的类第一轮还是占位实现，
放在 3.4 的类规格表里说明，不在这里画空盒子。
"""

import math
from PIL import Image, ImageDraw, ImageFont

S = 2
FONT_HEI = r"C:\Windows\Fonts\simhei.ttf"
FONT_YH = r"C:\Windows\Fonts\msyh.ttc"

INK = "#1F2933"
MUT = "#6B747D"
LINE = "#5E6873"
C_BOUND = "#2E75B6"   # 边界类
C_CTRL = "#2E8B57"    # 控制类
C_ENT = "#C1743A"     # 实体类
C_SUP = "#7A5AA6"     # 支撑类

W_BOX = 420


def f(size, yh=False):
    return ImageFont.truetype(FONT_YH if yh else FONT_HEI, size * S)


class Canvas:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.img = Image.new("RGB", (w * S, h * S), "white")
        self.d = ImageDraw.Draw(self.img)
        self.f_title = f(14, True)
        self.f_stereo = f(11, True)
        self.f_mem = f(11.5, True)
        self.f_lbl = f(11, True)
        self.f_big = f(19)

    def P(self, x, y):
        return (x * S, y * S)

    def text(self, xy, s, font, fill=INK, anchor="lm"):
        self.d.text(self.P(*xy), s, font=font, fill=fill, anchor=anchor)

    def rect(self, x1, y1, x2, y2, outline, fill="white", width=2):
        self.d.rectangle([self.P(x1, y1), self.P(x2, y2)], fill=fill,
                         outline=outline, width=width * S)

    def line(self, pts, color=LINE, width=2, dash=None):
        if dash:
            for i in range(len(pts) - 1):
                (x1, y1), (x2, y2) = pts[i], pts[i + 1]
                dist = math.hypot(x2 - x1, y2 - y1)
                if dist == 0:
                    continue
                ux, uy = (x2 - x1) / dist, (y2 - y1) / dist
                t = 0
                while t < dist:
                    a, b = t, min(t + dash, dist)
                    self.d.line([self.P(x1 + ux * a, y1 + uy * a),
                                 self.P(x1 + ux * b, y1 + uy * b)],
                                fill=color, width=width * S)
                    t += dash * 1.75
        else:
            self.d.line([self.P(x, y) for x, y in pts], fill=color, width=width * S)

    def arrow_head(self, tip, frm, color=LINE, size=11, open_=False, filled=True):
        ang = math.atan2(tip[1] - frm[1], tip[0] - frm[0])
        a1, a2 = ang + math.radians(150), ang - math.radians(150)
        p1 = (tip[0] + size * math.cos(a1), tip[1] + size * math.sin(a1))
        p2 = (tip[0] + size * math.cos(a2), tip[1] + size * math.sin(a2))
        if filled and not open_:
            self.d.polygon([self.P(*tip), self.P(*p1), self.P(*p2)], fill=color)
        else:
            self.line([tip, p1], color, 2)
            self.line([tip, p2], color, 2)

    def triangle(self, tip, frm, color=LINE, size=13):
        ang = math.atan2(frm[1] - tip[1], frm[0] - tip[0])
        p1 = (tip[0] + size * math.cos(ang + math.radians(28)),
              tip[1] + size * math.sin(ang + math.radians(28)))
        p2 = (tip[0] + size * math.cos(ang - math.radians(28)),
              tip[1] + size * math.sin(ang - math.radians(28)))
        self.d.polygon([self.P(*tip), self.P(*p1), self.P(*p2)], fill="white",
                       outline=color, width=2 * S)

    def diamond(self, at, toward, color=LINE, size=13, filled=False):
        ang = math.atan2(toward[1] - at[1], toward[0] - at[0])
        p1 = (at[0] + size * math.cos(ang), at[1] + size * math.sin(ang))
        mid = ((at[0] + p1[0]) / 2, (at[1] + p1[1]) / 2)
        w = 6
        pa = (mid[0] + w * math.cos(ang + math.pi / 2), mid[1] + w * math.sin(ang + math.pi / 2))
        pb = (mid[0] + w * math.cos(ang - math.pi / 2), mid[1] + w * math.sin(ang - math.pi / 2))
        pts = [self.P(*at), self.P(*pa), self.P(*p1), self.P(*pb)]
        if filled:
            self.d.polygon(pts, fill=color)
        else:
            self.d.polygon(pts, fill="white", outline=color, width=2 * S)


class Klass:
    def __init__(self, name, stereo, attrs, methods, color=None, note=None):
        self.name = name
        self.stereo = stereo
        self.attrs = attrs
        self.methods = methods
        if color is None:
            st = stereo or ""
            if "实体" in st or "规则" in st:
                color = C_ENT
            elif "配置" in st:
                color = C_SUP
            elif "控制" in st or "定时" in st:
                color = C_CTRL
            else:
                color = C_BOUND
        self.color = color
        self.note = note


def draw_box(cv, x, y, w, h, k):
    cv.rect(x, y, x + w, y + h, k.color)
    cv.d.line([cv.P(x, y + 34), cv.P(x + w, y + 34)], fill=k.color, width=2 * S)
    cv.text((x + w / 2, y + 17), k.name, cv.f_title, INK, anchor="mm")
    if k.stereo:
        cv.text((x + w / 2, y + 48), "«%s»" % k.stereo, cv.f_stereo, k.color, anchor="mm")
        top = y + 64
    else:
        top = y + 42

    yy = top + 6
    for a in k.attrs:
        cv.text((x + 12, yy + 9), a, cv.f_mem, MUT)
        yy += 19
    if k.attrs:
        yy += 4
        cv.d.line([cv.P(x, yy), cv.P(x + w, yy)], fill="#C8D0D8", width=1 * S)
        yy += 6
    for m in k.methods:
        cv.text((x + 12, yy + 9), m, cv.f_mem, INK)
        yy += 19


def main():
    cv = Canvas(2400, 1590)

    # 标题
    cv.text((60, 34), "宿舍共享洗衣机状态监测与排队系统 · 设计类图（设备域）", cv.f_big, INK)
    cv.text((2340, 34), "SDS 1.0 · 3.4", cv.f_lbl, MUT, anchor="rm")

    A = 80   # 边界/接入层
    B = 430  # 领域层
    C = 800  # 支撑层
    D = 1140 # 实体层
    hA, hB, hC, hD = 230, 300, 200, 355

    boxes = {}

    def put(key, x, y, w, h, k):
        boxes[key] = (x, y, x + w, y + h)
        draw_box(cv, x, y, w, h, k)

    put("ctrl", 60, A, W_BOX, hA, Klass(
        "DeviceController", "边界类",
        ["- deviceService : DeviceService"],
        ["+ list(building, runState,", "    onlineStatus, keyword) : Result",
         "+ detail(id) : Result",
         "+ logs(id, from, to, limit) : Result"]))
    put("mqtt", 540, A, W_BOX, hA, Klass(
        "MqttMessageHandler", "边界类",
        ["- deviceService : DeviceService", "- objectMapper : ObjectMapper",
         "- properties : MqttProperties"],
        ["+ handle(topic, payload) : void", "- handleReport(json) : void",
         "- handleHeartbeat(json) : void"]))
    put("task", 1020, A, W_BOX, hA, Klass(
        "DeviceStateTask", "定时任务",
        ["- deviceMapper : DeviceMapper", "- deviceProperties : DeviceProperties",
         "- heartbeatProperties : HeartbeatProperties"],
        ["+ releaseFinishedDevices() : void", "+ markOfflineDevices() : void"]))
    put("push", 1500, A, W_BOX, hA, Klass(
        "DevicePushService", "边界类（出站）",
        ["- handler : DeviceWebSocketHandler", "- objectMapper : ObjectMapper"],
        ["+ pushState(d : Device) : void", "+ pushOffline(d : Device) : void",
         "- send(msg : Map) : void"]))
    put("ws", 1980, A, W_BOX, hA, Klass(
        "DeviceWebSocketHandler", "边界类",
        ["- sessions : Set<WebSocketSession>"],
        ["+ broadcast(json : String) : void",
         "+ afterConnectionEstablished(s) : void",
         "+ afterConnectionClosed(s) : void"]))

    put("svc", 60, B, W_BOX, hB, Klass(
        "DeviceService", "接口",
        [],
        ["+ register(req) : Device", "+ list(building, runState,",
         "    onlineStatus, keyword) : List<Device>", "+ detail(id) : Device",
         "+ detailByNo(deviceNo) : Device", "+ updateState(id, req) : Device",
         "+ remove(id) : void", "+ applyReport(msg) : Device",
         "+ heartbeat(deviceNo, time) : void", "+ logs(id, from, to, limit)",
         "+ usage(id, from, to) : Map"]))
    put("impl", 540, B, W_BOX, hB, Klass(
        "DeviceServiceImpl", "控制类",
        ["- deviceMapper : DeviceMapper", "- statusLogMapper : DeviceStatusLogMapper",
         "- deviceProperties : DeviceProperties", "- pushService : DevicePushService"],
        ["+ applyReport(msg) : Device", "+ heartbeat(deviceNo, time) : void",
         "+ updateState(id, req) : Device", "+ list(...) : List<Device>",
         "+ logs(...) : List<DeviceStatusLog>", "+ usage(...) : Map"]))
    put("fsm", 1020, B, W_BOX, hB, Klass(
        "RunStateMachine", "实体类（规则）",
        ["{static} - ALLOWED : Map<RunState,", "    Set<RunState>>（跳转白名单）"],
        ["{static} + canTransit(fromCode, toCode)", "{static} + rejectMessage(fromCode, toCode)",
         "{static} - isValidCode(code) : boolean"], C_ENT))

    put("dm", 60, C, W_BOX, hC, Klass(
        "DeviceMapper", "接口",
        [],
        ["+ selectList(wrapper) : List<Device>", "+ selectById(id) : Device",
         "+ selectOne(wrapper) : Device", "+ insert(d) / updateById(d) : int"]))
    put("slm", 700, C, W_BOX, hC, Klass(
        "DeviceStatusLogMapper", "接口",
        [],
        ["+ insert(row) : int", "+ selectList(wrapper) : List<DeviceStatusLog>"]))
    put("prop", 1340, C, W_BOX, hC, Klass(
        "DeviceProperties", "配置",
        ["- dedupeWindowMs : long", "- finishTimeoutMinutes : int"],
        ["+ getDedupeWindowMs() : long"], C_SUP))

    put("dev", 60, D, W_BOX, hD, Klass(
        "Device", "实体类",
        ["- id : Long", "- deviceNo : String", "- name / brand : String",
         "- building / room / location : String", "- onlineStatus : Integer",
         "- runState : Integer", "- faultCode : String", "- remainingSec : Integer",
         "- currentUserNo : String", "- firmwareVer : String",
         "- lastHeartbeat / lastReport : DateTime", "- deleted : Integer（逻辑删除）"],
        ["（getter / setter 由 @Data 生成）"], C_ENT))
    put("log", 700, D, W_BOX, hD, Klass(
        "DeviceStatusLog", "实体类",
        ["- id : Long", "- deviceNo : String", "- runState : Integer",
         "- currentA : BigDecimal", "- powerW : BigDecimal",
         "- remainingSec : Integer", "- reportTime : DateTime",
         "- createdAt : DateTime（库默认值）"],
        ["（只追加，不修改；getter / setter 由 @Data 生成）"], C_ENT))

    def R(key, side, t=0.5):
        x1, y1, x2, y2 = boxes[key]
        if side == "top":
            return (x1 + (x2 - x1) * t, y1)
        if side == "bottom":
            return (x1 + (x2 - x1) * t, y2)
        if side == "left":
            return (x1, y1 + (y2 - y1) * t)
        return (x2, y1 + (y2 - y1) * t)

    def rel(pts, kind="dep", label=None, lpos=None, mult=(None, None)):
        if kind == "real":
            cv.line(pts, LINE, 2, dash=9)
            cv.triangle(pts[-1], pts[-2])
        elif kind == "dep":
            cv.line(pts, LINE, 2, dash=9)
            cv.arrow_head(pts[-1], pts[-2], LINE, 11, open_=True)
        elif kind == "assoc":
            cv.line(pts, LINE, 2)
        elif kind == "agg":
            cv.line(pts, LINE, 2)
            cv.diamond(pts[0], pts[1], LINE, 13, filled=False)
        if label:
            x, y = lpos
            w = cv.d.textlength(label, font=cv.f_lbl) / S
            cv.d.rectangle([cv.P(x, y - 11), cv.P(x + w, y + 11)], fill="white")
            cv.text((x + 2, y), label, cv.f_lbl, MUT)
        if mult[0]:
            cv.text((mult[0][0], mult[0][1]), mult[0][2], cv.f_lbl, MUT)
        if mult[1]:
            cv.text((mult[1][0], mult[1][1]), mult[1][2], cv.f_lbl, MUT)

    # 1 Controller -> DeviceService
    rel([R("ctrl", "bottom"), R("svc", "top")], "dep", "«use»", (282, 368))
    # 2 MqttHandler -> DeviceService
    rel([R("mqtt", "left"), (500, R("mqtt", "left")[1]),
         (500, R("svc", "right", 0.4)[1]), R("svc", "right", 0.4)],
        "dep", "«use»", (508, 330))
    # 3 Impl 实现 DeviceService
    rel([R("impl", "left"), R("svc", "right", 0.55)], "real")
    # 4 Impl -> RunStateMachine
    rel([R("impl", "right"), R("fsm", "left")], "dep")
    # 5 Impl -> PushService
    rel([R("impl", "top", 0.25), (645, 380), (R("push", "bottom", 0.3)[0], 380),
         R("push", "bottom", 0.3)], "dep", "「更换状态后推送」", (652, 368))
    # 6 PushService -> WebSocketHandler
    rel([R("push", "right"), R("ws", "left")], "dep")
    # 7 DeviceStateTask -> PushService
    rel([R("task", "right"), R("push", "left")], "dep")
    # 8 DeviceStateTask -> DeviceMapper
    rel([R("task", "bottom", 0.2), (1104, 360), (990, 360), (990, 762),
         (R("dm", "top", 0.3)[0], 762), R("dm", "top", 0.3)], "dep",
        "「离线判定 / 释放」", (1002, 346))
    # 9 Impl -> DeviceMapper
    rel([R("impl", "bottom", 0.1), (582, 748), (R("dm", "top", 0.62)[0], 748),
         R("dm", "top", 0.62)], "dep")
    # 10 Impl -> DeviceStatusLogMapper
    rel([R("impl", "bottom", 0.82), (884, 762), (R("slm", "top", 0.5)[0], 762),
         R("slm", "top", 0.5)], "dep")
    # 11 Impl -> DeviceProperties
    rel([R("impl", "bottom", 0.45), (729, 776), (R("prop", "top", 0.5)[0], 776),
         R("prop", "top", 0.5)], "dep", "「去重窗口 / 洗涤超时」", (1150, 748))
    # 12 DeviceMapper -> Device
    rel([R("dm", "bottom", 0.5), R("dev", "top", 0.5)], "dep", "«依赖»", (278, 1070))
    # 13 DeviceStatusLogMapper -> DeviceStatusLog
    rel([R("slm", "bottom", 0.5), R("log", "top", 0.5)], "dep", "«依赖»", (918, 1070))
    # 14 Device —— DeviceStatusLog
    rel([R("dev", "right", 0.5), R("log", "left", 0.5)], "assoc", "按 deviceNo 关联（无外键）",
        (492, 1322),
        mult=((490, 1272, "1"), (618, 1272, "0..*")))

    # 图例
    ly = 1550
    items = [(C_BOUND, "边界类"), (C_CTRL, "控制类 / 定时任务"), (C_ENT, "实体类 / 规则类"),
             (C_SUP, "配置类")]
    lx = 60
    for color, name in items:
        cv.rect(lx, ly - 9, lx + 26, ly + 9, color, fill="white", width=2)
        cv.text((lx + 34, ly), name, cv.f_lbl, MUT)
        lx += 290
    cv.text((1260, ly), "实线 = 关联；虚线 = 依赖 / 实现；空心三角 = 实现", cv.f_lbl, MUT)

    out = r"C:\Users\19095\Doubao\chats\2026-11-22\new-chat\washing-machine-system\model\设计类图-设备域.png"
    cv.img.resize((cv.w, cv.h), Image.LANCZOS).save(out, "PNG", optimize=True)
    print("saved:", out, cv.w, cv.h)


if __name__ == "__main__":
    main()

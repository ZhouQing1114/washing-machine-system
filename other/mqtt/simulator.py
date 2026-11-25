# -*- coding: utf-8 -*-
"""
洗衣机上报模拟器（组员1 本地调试用，组员5 后续可扩展成真实电流曲线）

作用：模拟 6 台洗衣机按真实节奏向 broker 发报文，
      让后端的「MQTT 收报文 → 解析 → 落库 → 状态更新」链路能跑起来。

启动前先确保：
  1) broker 已运行：python -m amqtt.scripts.broker_script -c other/mqtt/amqtt-config.yaml
  2) 后端已启动：http://127.0.0.1:8080/api/health 返回 up
  3) 依赖已装：pip install paho-mqtt

运行：
  python other/mqtt/simulator.py            # 默认每台每 5 秒上报一次，跑 60 秒
  python other/mqtt/simulator.py --loop 0   # 一直跑（Ctrl+C 停）
"""
import argparse
import json
import random
import threading
import time
from datetime import datetime

import paho.mqtt.client as mqtt

BROKER = "127.0.0.1"
PORT = 1883

DEVICES = [
    "WASH-A101-01", "WASH-A101-02",
    "WASH-B203-01", "WASH-B203-02",
    "WASH-C305-01", "WASH-C305-02",
]

# 运行状态：0 空闲 1 洗涤 2 脱水 3 结束待取件 4 故障
IDLE, WASHING, SPINNING, FINISHED, FAULT = 0, 1, 2, 3, 4

# 电流特征：洗涤阶段电机正反转、电流波动大；脱水阶段转速高、电流平稳且偏大
CURRENT_RANGE = {
    IDLE: (0.0, 0.02),
    WASHING: (4.5, 8.0),
    SPINNING: (5.5, 7.0),
    FINISHED: (0.0, 0.02),
    FAULT: (0.0, 0.05),
}


def build_state():
    """给每台设备生成初始状态：两台空闲、两台洗涤、一台脱水、一台故障"""
    return {
        DEVICES[0]: {"state": IDLE, "remain": 0},
        DEVICES[1]: {"state": IDLE, "remain": 0},
        DEVICES[2]: {"state": WASHING, "remain": 1800},
        DEVICES[3]: {"state": WASHING, "remain": 900},
        DEVICES[4]: {"state": SPINNING, "remain": 300},
        DEVICES[5]: {"state": FAULT, "remain": 0},
    }


def make_report(device_no, item):
    state = item["state"]
    lo, hi = CURRENT_RANGE[state]
    current = round(random.uniform(lo, hi), 2)
    power = round(current * 220, 1)
    payload = {
        "deviceNo": device_no,
        "runState": state,
        "currentA": current,
        "powerW": power,
        "remainingSec": item["remain"],
        "ts": int(time.time() * 1000),
        "firmwareVer": "v1.2.0",
        "faultCode": "E03" if state == FAULT else "",
    }
    return json.dumps(payload, ensure_ascii=False)


def tick(states):
    """每轮推进一次状态：剩余时间递减，归零后进入「结束待取件」"""
    for no, item in states.items():
        if item["state"] in (WASHING, SPINNING):
            item["remain"] = max(item["remain"] - 5, 0)
            if item["remain"] == 0:
                item["state"] = FINISHED


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--interval", type=int, default=5, help="上报间隔秒")
    parser.add_argument("--loop", type=int, default=12, help="上报轮数，0 表示一直跑")
    args = parser.parse_args()

    client = mqtt.Client(client_id="washer-simulator")
    client.connect(BROKER, PORT, keepalive=30)
    client.loop_start()
    print(f"已连接 {BROKER}:{PORT}，间隔 {args.interval}s")

    states = build_state()
    rounds = 0
    try:
        while True:
            for no in DEVICES:
                topic = f"washer/up/{no}"
                body = make_report(no, states[no])
                client.publish(topic, body, qos=1)
                print(f"[{datetime.now():%H:%M:%S}] -> {topic} {body}")

            # 心跳单独走一个主题，频率低一点
            for no in DEVICES:
                client.publish(f"washer/heartbeat/{no}", json.dumps({"deviceNo": no, "ts": int(time.time() * 1000)}), qos=0)

            tick(states)
            rounds += 1
            if args.loop and rounds >= args.loop:
                break
            time.sleep(args.interval)
    except KeyboardInterrupt:
        print("手动停止")
    finally:
        client.loop_stop()
        client.disconnect()


if __name__ == "__main__":
    main()

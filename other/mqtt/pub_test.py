# -*- coding: utf-8 -*-
"""
单条报文发送工具（调试用）
用法：
  python other/mqtt/pub_test.py WASH-A101-01 2          # 向该设备报「脱水」，测试非法跳转
  python other/mqtt/pub_test.py WASH-A101-01 1 --twice  # 1 秒内发两条，测试去重
"""
import json
import sys
import time

import paho.mqtt.client as mqtt

BROKER, PORT = "127.0.0.1", 1883


def main():
    device_no = sys.argv[1]
    state = int(sys.argv[2])
    twice = "--twice" in sys.argv
    interval = 0.6

    client = mqtt.Client(client_id=f"pubtest-{int(time.time())}")
    client.connect(BROKER, PORT, keepalive=30)
    client.loop_start()

    for i in range(2 if twice else 1):
        payload = {
            "deviceNo": device_no,
            "runState": state,
            "currentA": 3.21,
            "powerW": 706.2,
            "remainingSec": 600,
            "ts": int(time.time() * 1000),
            "firmwareVer": "v1.2.0",
            "faultCode": "",
        }
        topic = f"washer/up/{device_no}"
        client.publish(topic, json.dumps(payload, ensure_ascii=False), qos=1)
        print(f"发送第{i + 1}条 -> {topic} runState={state}")
        if twice and i == 0:
            time.sleep(interval)

    time.sleep(0.5)
    client.loop_stop()
    client.disconnect()


if __name__ == "__main__":
    main()

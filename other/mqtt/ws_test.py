# -*- coding: utf-8 -*-
"""
WebSocket 推送验证脚本（组员1 调试用）

作用：模拟小程序/大屏连接 ws://127.0.0.1:8080/ws/devices，
      把服务端推过来的消息打印出来，证明「上报 → 推送」链路是通的。

用法：
  python other/mqtt/ws_test.py            # 监听 20 秒
  python other/mqtt/ws_test.py 60         # 监听 60 秒
"""
import asyncio
import json
import sys

import websockets

URL = "ws://127.0.0.1:8080/ws/devices"


async def listen(seconds: int):
    async with websockets.connect(URL) as ws:
        print(f"已连接 {URL}，开始监听 {seconds} 秒...")
        try:
            while True:
                raw = await asyncio.wait_for(ws.recv(), timeout=seconds)
                msg = json.loads(raw)
                print(f"[推送] type={msg.get('type')} deviceNo={msg.get('deviceNo')} "
                      f"runState={msg.get('runState')} remainingSec={msg.get('remainingSec')} "
                      f"onlineStatus={msg.get('onlineStatus')}")
        except asyncio.TimeoutError:
            print("监听结束，未再收到消息")


if __name__ == "__main__":
    secs = int(sys.argv[1]) if len(sys.argv) > 1 else 20
    asyncio.run(listen(secs))

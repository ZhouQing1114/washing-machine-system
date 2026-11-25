package com.washer.ws;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.washer.device.entity.Device;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Service;

import java.time.LocalDateTime;
import java.util.LinkedHashMap;
import java.util.Map;

/**
 * 推送服务：把设备状态变化包装成统一消息格式，交给 WebSocket 广播。
 *
 * 抽这一层是为了让协议格式只在一个地方定义：
 * 小程序、大屏、以后加的 Web 端都按这个格式解析，改格式只改这里。
 */
@Slf4j
@Service
@RequiredArgsConstructor
public class DevicePushService {

    private final DeviceWebSocketHandler handler;
    private final ObjectMapper objectMapper;

    /** 设备状态变化推送 */
    public void pushState(Device d) {
        Map<String, Object> msg = new LinkedHashMap<>();
        msg.put("type", "device_state");
        msg.put("deviceNo", d.getDeviceNo());
        msg.put("runState", d.getRunState());
        msg.put("remainingSec", d.getRemainingSec());
        msg.put("onlineStatus", d.getOnlineStatus());
        msg.put("currentUserNo", d.getCurrentUserNo());
        msg.put("faultCode", d.getFaultCode());
        msg.put("ts", System.currentTimeMillis());
        send(msg);
    }

    /** 设备掉线推送 */
    public void pushOffline(Device d) {
        Map<String, Object> msg = new LinkedHashMap<>();
        msg.put("type", "device_offline");
        msg.put("deviceNo", d.getDeviceNo());
        msg.put("runState", d.getRunState());
        msg.put("onlineStatus", 0);
        msg.put("ts", System.currentTimeMillis());
        send(msg);
    }

    private void send(Map<String, Object> msg) {
        try {
            String json = objectMapper.writeValueAsString(msg);
            handler.broadcast(json);
            log.debug("状态推送 {}", json);
        } catch (Exception e) {
            // 推送失败不能影响主流程（上报入库比推送重要得多）
            log.warn("状态推送失败 err={} at={}", e.getMessage(), LocalDateTime.now());
        }
    }
}

package com.washer.mqtt;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.washer.device.service.DeviceService;
import com.washer.mqtt.dto.DeviceReportMsg;
import com.washer.mqtt.dto.HeartbeatMsg;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Component;

import java.nio.charset.StandardCharsets;
import java.time.Instant;
import java.time.LocalDateTime;
import java.time.ZoneId;

/**
 * MQTT 报文处理：负责把 payload 的 JSON 转成对象，再交给 Service。
 *
 * 关键原则：这里绝对不能抛异常。
 * Paho 的 messageArrived 一旦抛异常，整条订阅通道会被关掉，
 * 后面的报文全都收不到——一条脏数据搞垮整个系统的典型场景。
 */
@Slf4j
@Component
@RequiredArgsConstructor
public class MqttMessageHandler {

    private final DeviceService deviceService;
    private final ObjectMapper objectMapper;
    private final MqttProperties properties;

    public void handle(String topic, byte[] payload) {
        String json = new String(payload, StandardCharsets.UTF_8);
        try {
            if (topic.startsWith(properties.getTopicHeartbeatPrefix())) {
                handleHeartbeat(json);
            } else if (topic.startsWith(properties.getTopicUpPrefix())) {
                handleReport(json);
            } else {
                log.debug("非业务主题，忽略 topic={}", topic);
            }
        } catch (Exception e) {
            log.warn("报文处理失败 topic={} payload={} err={}", topic, json, e.getMessage());
        }
    }

    /** 处理运行数据上报 */
    private void handleReport(String json) throws Exception {
        DeviceReportMsg msg = objectMapper.readValue(json, DeviceReportMsg.class);
        if (msg.getDeviceNo() == null || msg.getDeviceNo().isBlank()) {
            log.warn("上报缺少 deviceNo，丢弃 payload={}", json);
            return;
        }
        deviceService.applyReport(msg);
    }

    /** 处理心跳 */
    private void handleHeartbeat(String json) throws Exception {
        HeartbeatMsg msg = objectMapper.readValue(json, HeartbeatMsg.class);
        if (msg.getDeviceNo() == null || msg.getDeviceNo().isBlank()) {
            log.warn("心跳缺少 deviceNo，丢弃 payload={}", json);
            return;
        }
        LocalDateTime t = msg.getTs() != null
                ? LocalDateTime.ofInstant(Instant.ofEpochMilli(msg.getTs()), ZoneId.systemDefault())
                : LocalDateTime.now();
        deviceService.heartbeat(msg.getDeviceNo(), t);
    }
}

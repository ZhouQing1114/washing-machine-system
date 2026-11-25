package com.washer.mqtt.dto;

import lombok.Data;

/**
 * 心跳报文，对应主题 washer/heartbeat/{deviceNo} 的 payload。
 * 心跳只证明「设备活着」，不带运行数据，数据量小、频率高（建议 30 秒一次）。
 */
@Data
public class HeartbeatMsg {

    private String deviceNo;

    /** 可选：设备端时间戳 */
    private Long ts;
}

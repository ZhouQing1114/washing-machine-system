package com.washer.device;

import lombok.Data;
import org.springframework.boot.context.properties.ConfigurationProperties;
import org.springframework.stereotype.Component;

/**
 * 心跳参数，对应 application.yml 的 washer.heartbeat.*。
 */
@Data
@Component
@ConfigurationProperties(prefix = "washer.heartbeat")
public class HeartbeatProperties {

    /** 超过多少秒没收到心跳或上报，判定设备离线 */
    private int timeoutSeconds = 60;
}

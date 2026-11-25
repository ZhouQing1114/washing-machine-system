package com.washer.device;

import lombok.Data;
import org.springframework.boot.context.properties.ConfigurationProperties;
import org.springframework.stereotype.Component;

/**
 * 设备域业务参数，对应 application.yml 的 washer.device.*。
 * 这类「阈值」一定要可配置，写死在代码里以后调参要重新打包。
 */
@Data
@Component
@ConfigurationProperties(prefix = "washer.device")
public class DeviceProperties {

    /** 同一设备多少毫秒内的重复上报视为重复，直接忽略（默认 1 秒） */
    private long dedupeWindowMs = 1000L;

    /** 结束待取件状态超过多少分钟无人取走，自动回落为空闲（默认 30 分钟） */
    private int finishTimeoutMinutes = 30;
}

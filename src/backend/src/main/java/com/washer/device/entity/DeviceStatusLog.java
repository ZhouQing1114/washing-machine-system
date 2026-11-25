package com.washer.device.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

import java.math.BigDecimal;
import java.time.LocalDateTime;

/**
 * 设备上报时序记录，对应 device_status_log 表。
 * 每次收到 MQTT 上报就插一条，只追加不修改，用来做历史回放和统计。
 */
@Data
@TableName("device_status_log")
public class DeviceStatusLog {

    @TableId(value = "id", type = IdType.AUTO)
    private Long id;

    private String deviceNo;

    private Integer runState;

    /** 采样电流（安培） */
    private BigDecimal currentA;

    /** 功率（瓦） */
    private BigDecimal powerW;

    private Integer remainingSec;

    /** 上报时间，毫秒精度 */
    private LocalDateTime reportTime;

    /** 入库时间，由数据库默认值填充 */
    private LocalDateTime createdAt;
}

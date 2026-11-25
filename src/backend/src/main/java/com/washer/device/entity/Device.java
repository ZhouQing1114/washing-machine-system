package com.washer.device.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableField;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableLogic;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

import java.time.LocalDateTime;

/**
 * 设备实体，对应 device 表。
 * 字段与表结构一一对应，MyBatis-Plus 靠 @TableName 找表、靠驼峰映射找列，
 * 所以这里不能再手写 SQL 拼字段名，改字段名只改这一处和表结构。
 */
@Data
@TableName("device")
public class Device {

    @TableId(value = "id", type = IdType.AUTO)
    private Long id;

    /** 设备编号，MQTT 主题 washer/up/{deviceNo} 里的 deviceNo */
    private String deviceNo;

    private String name;
    private String building;
    private String room;
    private String location;
    private String brand;

    /** 在线状态：0 离线，1 在线 */
    private Integer onlineStatus;

    /** 运行状态：0 空闲，1 洗涤，2 脱水，3 结束待取件，4 故障 */
    private Integer runState;

    /** 故障码，空串表示无故障 */
    private String faultCode;

    /** 预计剩余秒数，0 表示未知 */
    private Integer remainingSec;

    /** 当前使用人学号，空串表示无人使用 */
    private String currentUserNo;

    private String firmwareVer;

    private LocalDateTime lastHeartbeat;

    private LocalDateTime lastReport;

    /** 逻辑删除：0 正常，1 已删除。加了 @TableLogic 后 delete 会自动变成 update */
    @TableLogic
    @TableField("deleted")
    private Integer deleted;

    private LocalDateTime createdAt;

    private LocalDateTime updatedAt;
}

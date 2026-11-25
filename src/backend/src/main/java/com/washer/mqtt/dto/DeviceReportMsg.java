package com.washer.mqtt.dto;

import lombok.Data;

/**
 * 设备上报报文，对应主题 washer/up/{deviceNo} 的 payload。
 * 固件端（组员5）按这个结构发；后端解析失败只记日志、不抛异常，
 * 避免一条脏报文把整个订阅线程打断。
 */
@Data
public class DeviceReportMsg {

    /** 设备编号，必须与 device 表里的 device_no 一致 */
    private String deviceNo;

    /** 运行状态 0~4 */
    private Integer runState;

    /** 采样电流（安培） */
    private Double currentA;

    /** 功率（瓦） */
    private Double powerW;

    /** 预估剩余秒数 */
    private Integer remainingSec;

    /** 设备本地时间戳（毫秒），为空则用服务器时间 */
    private Long ts;

    /** 固件版本，可选 */
    private String firmwareVer;

    /** 故障码，可选，空表示正常 */
    private String faultCode;
}

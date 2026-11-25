package com.washer.device.dto;

import lombok.Data;

/**
 * 修改设备运行状态的请求体。
 * 字段全部允许为空：传哪个改哪个，没传的保持原值。
 * 第 5 步做状态机时，这个接口会变成「只允许合法跳转」的严格版本。
 */
@Data
public class DeviceStateUpdateReq {

    /** 0 空闲，1 洗涤，2 脱水，3 结束待取件，4 故障 */
    private Integer runState;

    /** 预计剩余秒数 */
    private Integer remainingSec;

    /** 当前使用人学号，传空串表示释放 */
    private String currentUserNo;

    /** 故障码，传空串表示故障已清除 */
    private String faultCode;

    /** 在线状态 0 离线 1 在线 */
    private Integer onlineStatus;
}

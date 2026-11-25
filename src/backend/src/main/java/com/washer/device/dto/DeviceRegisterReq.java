package com.washer.device.dto;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Pattern;
import jakarta.validation.constraints.Size;
import lombok.Data;

/**
 * 设备注册请求体。
 * 只接收「设备固有信息」，运行状态不用前端传——
 * 状态是设备自己上报出来的，不是人填的。
 */
@Data
public class DeviceRegisterReq {

    /** 设备编号，MQTT 主题里要用，所以只允许字母数字和中划线 */
    @NotBlank(message = "设备编号不能为空")
    @Size(max = 32, message = "设备编号不能超过 32 个字符")
    @Pattern(regexp = "^[A-Za-z0-9\\-]+$", message = "设备编号只能包含字母、数字和中划线")
    private String deviceNo;

    @NotBlank(message = "设备名称不能为空")
    @Size(max = 64, message = "设备名称不能超过 64 个字符")
    private String name;

    @Size(max = 32)
    private String building;

    @Size(max = 32)
    private String room;

    @Size(max = 64)
    private String location;

    @Size(max = 32)
    private String brand;

    @Size(max = 32)
    private String firmwareVer;
}

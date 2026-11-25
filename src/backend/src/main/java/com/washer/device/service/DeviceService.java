package com.washer.device.service;

import com.washer.device.dto.DeviceRegisterReq;
import com.washer.device.dto.DeviceStateUpdateReq;
import com.washer.device.entity.Device;

import java.util.List;

/**
 * 设备业务接口。
 * 抽出接口而不是直接写实现，是为了让 Controller 只依赖契约：
 * 第 5 步换状态机实现、第 6 步加缓存时，Controller 一行都不用改。
 */
public interface DeviceService {

    /** 注册设备，deviceNo 重复则抛异常 */
    Device register(DeviceRegisterReq req);

    /** 按条件查询设备列表，条件为空表示不过滤 */
    List<Device> list(String building, Integer runState, Integer onlineStatus, String keyword);

    /** 按主键查详情，不存在抛异常 */
    Device detail(Long id);

    /** 按设备编号查，MQTT 收到上报时用这个 */
    Device detailByNo(String deviceNo);

    /** 修改运行状态，只改传入的字段 */
    Device updateState(Long id, DeviceStateUpdateReq req);

    /** 注销设备（逻辑删除） */
    void remove(Long id);
}

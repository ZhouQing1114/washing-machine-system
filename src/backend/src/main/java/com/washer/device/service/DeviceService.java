package com.washer.device.service;

import com.washer.device.dto.DeviceRegisterReq;
import com.washer.device.dto.DeviceStateUpdateReq;
import com.washer.device.entity.Device;
import com.washer.device.entity.DeviceStatusLog;
import com.washer.mqtt.dto.DeviceReportMsg;

import java.time.LocalDateTime;
import java.util.List;
import java.util.Map;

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

    /**
     * 处理一条设备上报：更新设备当前状态，并写一条时序记录。
     * 设备编号不存在时返回 null（只记警告，不抛异常，避免脏报文打断订阅）。
     */
    Device applyReport(DeviceReportMsg msg);

    /** 处理心跳：刷新最后心跳时间并把设备标记为在线 */
    void heartbeat(String deviceNo, LocalDateTime time);

    /**
     * 查询某台设备的历史上报记录，按时间倒序，供大屏画曲线/查历史用。
     * from、to 可为空表示不限；limit 做上限保护，避免一次拉爆内存。
     */
    List<DeviceStatusLog> logs(Long id, LocalDateTime from, LocalDateTime to, int limit);

    /**
     * 统计某台设备在时间范围内各状态的累计时长（秒）。
     * 用途：大屏「今日使用率」「各阶段耗时占比」。
     */
    Map<String, Object> usage(Long id, LocalDateTime from, LocalDateTime to);
}

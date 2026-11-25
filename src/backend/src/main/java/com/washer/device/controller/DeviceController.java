package com.washer.device.controller;

import com.washer.common.Result;
import com.washer.device.dto.DeviceRegisterReq;
import com.washer.device.dto.DeviceStateUpdateReq;
import com.washer.device.entity.Device;
import com.washer.device.entity.DeviceStatusLog;
import com.washer.device.service.DeviceService;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.format.annotation.DateTimeFormat;
import org.springframework.web.bind.annotation.DeleteMapping;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.PutMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import java.time.LocalDateTime;
import java.util.List;
import java.util.Map;

/**
 * 设备信息维护接口。
 * 只负责收参数、调 Service、包一层 Result，不做业务判断。
 */
@RestController
@RequestMapping("/api/devices")
@RequiredArgsConstructor
public class DeviceController {

    private final DeviceService deviceService;

    /** 注册设备：宿管员在 Web 端录入一台新洗衣机 */
    @PostMapping
    public Result<Device> register(@Valid @RequestBody DeviceRegisterReq req) {
        return Result.ok(deviceService.register(req));
    }

    /**
     * 查询设备列表。参数都可空，组合起来用：
     * 小程序查某栋楼的空闲机 = ?building=A栋&runState=0&onlineStatus=1
     */
    @GetMapping
    public Result<List<Device>> list(@RequestParam(required = false) String building,
                                     @RequestParam(required = false) Integer runState,
                                     @RequestParam(required = false) Integer onlineStatus,
                                     @RequestParam(required = false) String keyword) {
        return Result.ok(deviceService.list(building, runState, onlineStatus, keyword));
    }

    /** 按主键查详情 */
    @GetMapping("/{id}")
    public Result<Device> detail(@PathVariable Long id) {
        return Result.ok(deviceService.detail(id));
    }

    /** 按设备编号查详情，调试 MQTT 上报时用 */
    @GetMapping("/no/{deviceNo}")
    public Result<Device> detailByNo(@PathVariable String deviceNo) {
        Device d = deviceService.detailByNo(deviceNo);
        return d == null ? Result.fail(404, "设备不存在：" + deviceNo) : Result.ok(d);
    }

    /** 修改运行状态。第 4、5 步 MQTT 收到上报后也会走这里 */
    @PutMapping("/{id}/state")
    public Result<Device> updateState(@PathVariable Long id, @RequestBody DeviceStateUpdateReq req) {
        return Result.ok(deviceService.updateState(id, req));
    }

    /** 注销设备（逻辑删除，历史数据保留） */
    @DeleteMapping("/{id}")
    public Result<Void> remove(@PathVariable Long id) {
        deviceService.remove(id);
        return Result.ok();
    }

    /**
     * 查历史上报记录（大屏画曲线、查某台机器今天跑了哪些阶段）。
     * 时间格式用 ISO：from=2026-11-25T00:00:00
     */
    @GetMapping("/{id}/logs")
    public Result<List<DeviceStatusLog>> logs(
            @PathVariable Long id,
            @RequestParam(required = false) @DateTimeFormat(iso = DateTimeFormat.ISO.DATE_TIME) LocalDateTime from,
            @RequestParam(required = false) @DateTimeFormat(iso = DateTimeFormat.ISO.DATE_TIME) LocalDateTime to,
            @RequestParam(defaultValue = "200") int limit) {
        return Result.ok(deviceService.logs(id, from, to, limit));
    }

    /** 统计某台设备各状态的累计时长（秒），给大屏的「使用率/阶段占比」用 */
    @GetMapping("/{id}/usage")
    public Result<Map<String, Object>> usage(
            @PathVariable Long id,
            @RequestParam(required = false) @DateTimeFormat(iso = DateTimeFormat.ISO.DATE_TIME) LocalDateTime from,
            @RequestParam(required = false) @DateTimeFormat(iso = DateTimeFormat.ISO.DATE_TIME) LocalDateTime to) {
        return Result.ok(deviceService.usage(id, from, to));
    }
}

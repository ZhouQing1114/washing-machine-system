package com.washer.device.service.impl;

import com.baomidou.mybatisplus.core.toolkit.Wrappers;
import com.washer.device.DeviceProperties;
import com.washer.device.dto.DeviceRegisterReq;
import com.washer.device.dto.DeviceStateUpdateReq;
import com.washer.device.entity.Device;
import com.washer.device.entity.DeviceStatusLog;
import com.washer.device.enums.RunState;
import com.washer.device.mapper.DeviceMapper;
import com.washer.device.mapper.DeviceStatusLogMapper;
import com.washer.device.service.DeviceService;
import com.washer.device.state.RunStateMachine;
import com.washer.mqtt.dto.DeviceReportMsg;
import com.washer.ws.DevicePushService;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.util.StringUtils;

import java.math.BigDecimal;
import java.time.Duration;
import java.time.Instant;
import java.time.LocalDateTime;
import java.time.ZoneId;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;

/**
 * 设备业务实现。
 * 规则集中放在这一层，Controller 只做参数接收，不写 if-else 业务判断。
 */
@Slf4j
@Service
@RequiredArgsConstructor
public class DeviceServiceImpl implements DeviceService {

    private final DeviceMapper deviceMapper;
    private final DeviceStatusLogMapper statusLogMapper;
    private final DeviceProperties deviceProperties;
    private final DevicePushService pushService;

    /** 去重用的「最近一次上报时间」表，只存内存：进程重启丢掉也无所谓，最多多存一条 */
    private final Map<String, Long> lastReportMs = new ConcurrentHashMap<>();

    @Override
    @Transactional(rollbackFor = Exception.class)
    public Device register(DeviceRegisterReq req) {
        if (detailByNo(req.getDeviceNo()) != null) {
            throw new IllegalArgumentException("设备编号已存在：" + req.getDeviceNo());
        }

        Device d = new Device();
        d.setDeviceNo(req.getDeviceNo());
        d.setName(req.getName());
        d.setBuilding(nullToEmpty(req.getBuilding()));
        d.setRoom(nullToEmpty(req.getRoom()));
        d.setLocation(nullToEmpty(req.getLocation()));
        d.setBrand(nullToEmpty(req.getBrand()));
        d.setFirmwareVer(nullToEmpty(req.getFirmwareVer()));

        // 新注册的设备一定是「离线 + 空闲」，等它第一次上报或心跳再变成在线
        d.setOnlineStatus(0);
        d.setRunState(RunState.IDLE.getCode());
        d.setRemainingSec(0);
        d.setFaultCode("");
        d.setCurrentUserNo("");
        d.setDeleted(0);

        deviceMapper.insert(d);
        log.info("设备注册成功 deviceNo={} id={}", d.getDeviceNo(), d.getId());
        return d;
    }

    @Override
    public List<Device> list(String building, Integer runState, Integer onlineStatus, String keyword) {
        return deviceMapper.selectList(Wrappers.<Device>lambdaQuery()
                .eq(StringUtils.hasText(building), Device::getBuilding, building)
                .eq(runState != null, Device::getRunState, runState)
                .eq(onlineStatus != null, Device::getOnlineStatus, onlineStatus)
                .and(StringUtils.hasText(keyword), w -> w
                        .like(Device::getDeviceNo, keyword)
                        .or().like(Device::getName, keyword))
                .orderByAsc(Device::getBuilding)
                .orderByAsc(Device::getRoom)
                .orderByAsc(Device::getDeviceNo));
    }

    @Override
    public Device detail(Long id) {
        Device d = deviceMapper.selectById(id);
        if (d == null) {
            throw new IllegalArgumentException("设备不存在，id=" + id);
        }
        return d;
    }

    @Override
    public Device detailByNo(String deviceNo) {
        return deviceMapper.selectOne(Wrappers.<Device>lambdaQuery()
                .eq(Device::getDeviceNo, deviceNo)
                .last("limit 1"));
    }

    @Override
    @Transactional(rollbackFor = Exception.class)
    public Device updateState(Long id, DeviceStateUpdateReq req) {
        Device d = detail(id);

        if (req.getRunState() != null) {
            if (!RunStateMachine.canTransit(d.getRunState(), req.getRunState())) {
                throw new IllegalArgumentException(RunStateMachine.rejectMessage(d.getRunState(), req.getRunState()));
            }
            d.setRunState(req.getRunState());
        }
        if (req.getRemainingSec() != null) {
            d.setRemainingSec(Math.max(req.getRemainingSec(), 0));
        }
        if (req.getCurrentUserNo() != null) {
            d.setCurrentUserNo(req.getCurrentUserNo());
        }
        if (req.getFaultCode() != null) {
            d.setFaultCode(req.getFaultCode());
        }
        if (req.getOnlineStatus() != null) {
            d.setOnlineStatus(req.getOnlineStatus());
        }

        deviceMapper.updateById(d);
        pushService.pushState(d);
        log.info("设备状态更新 id={} runState={} onlineStatus={}", id, d.getRunState(), d.getOnlineStatus());
        return d;
    }

    @Override
    @Transactional(rollbackFor = Exception.class)
    public void remove(Long id) {
        Device d = detail(id);
        deviceMapper.deleteById(d.getId());
        log.info("设备注销 id={} deviceNo={}", d.getId(), d.getDeviceNo());
    }

    @Override
    @Transactional(rollbackFor = Exception.class)
    public Device applyReport(DeviceReportMsg msg) {
        Device d = detailByNo(msg.getDeviceNo());
        if (d == null) {
            log.warn("收到未知设备上报，已忽略 deviceNo={}", msg.getDeviceNo());
            return null;
        }

        LocalDateTime reportTime = msg.getTs() != null
                ? LocalDateTime.ofInstant(Instant.ofEpochMilli(msg.getTs()), ZoneId.systemDefault())
                : LocalDateTime.now();

        // 1) 去重：窗口内的重复上报直接丢弃，避免电流抖动造成大量无意义记录
        long nowMs = System.currentTimeMillis();
        Long lastMs = lastReportMs.get(msg.getDeviceNo());
        if (lastMs != null && nowMs - lastMs < deviceProperties.getDedupeWindowMs()) {
            log.debug("重复上报已忽略 deviceNo={} 间隔={}ms", msg.getDeviceNo(), nowMs - lastMs);
            return d;
        }
        lastReportMs.put(msg.getDeviceNo(), nowMs);

        // 2) 状态机校验：合法才改设备状态，非法只记日志、不动状态
        Integer reportedState = msg.getRunState();
        if (reportedState != null) {
            if (RunStateMachine.canTransit(d.getRunState(), reportedState)) {
                d.setRunState(reportedState);
            } else {
                log.warn("{}，已拒绝修改状态，原始数据仍写入时序 deviceNo={}",
                        RunStateMachine.rejectMessage(d.getRunState(), reportedState), msg.getDeviceNo());
            }
        }
        if (msg.getRemainingSec() != null) {
            d.setRemainingSec(Math.max(msg.getRemainingSec(), 0));
        }
        if (StringUtils.hasText(msg.getFirmwareVer())) {
            d.setFirmwareVer(msg.getFirmwareVer());
        }
        if (msg.getFaultCode() != null) {
            d.setFaultCode(msg.getFaultCode());
        }
        // 能上报就说明设备活着
        d.setOnlineStatus(1);
        d.setLastReport(reportTime);
        deviceMapper.updateById(d);

        DeviceStatusLog row = new DeviceStatusLog();
        row.setDeviceNo(d.getDeviceNo());
        // 时序表记录的是「设备原始上报的状态」，不是被状态机修正后的状态，
        // 这样既能得到干净的业务状态，又保留了原始证据便于复盘。
        row.setRunState(reportedState != null ? reportedState : d.getRunState());
        row.setCurrentA(BigDecimal.valueOf(msg.getCurrentA() == null ? 0D : msg.getCurrentA()));
        row.setPowerW(BigDecimal.valueOf(msg.getPowerW() == null ? 0D : msg.getPowerW()));
        row.setRemainingSec(d.getRemainingSec());
        row.setReportTime(reportTime);
        statusLogMapper.insert(row);
        pushService.pushState(d);

        log.info("设备上报入库 deviceNo={} runState={} currentA={} remainingSec={}",
                d.getDeviceNo(), d.getRunState(), row.getCurrentA(), d.getRemainingSec());
        return d;
    }

    @Override
    @Transactional(rollbackFor = Exception.class)
    public void heartbeat(String deviceNo, LocalDateTime time) {
        Device d = detailByNo(deviceNo);
        if (d == null) {
            log.warn("收到未知设备心跳，已忽略 deviceNo={}", deviceNo);
            return;
        }
        d.setLastHeartbeat(time == null ? LocalDateTime.now() : time);
        d.setOnlineStatus(1);
        deviceMapper.updateById(d);
    }

    @Override
    public List<DeviceStatusLog> logs(Long id, LocalDateTime from, LocalDateTime to, int limit) {
        Device d = detail(id);
        // limit 做硬上限，防止前端一次拉几十万条把内存打爆
        int safeLimit = limit <= 0 ? 200 : Math.min(limit, 1000);
        return statusLogMapper.selectList(Wrappers.<DeviceStatusLog>lambdaQuery()
                .eq(DeviceStatusLog::getDeviceNo, d.getDeviceNo())
                .ge(from != null, DeviceStatusLog::getReportTime, from)
                .le(to != null, DeviceStatusLog::getReportTime, to)
                .orderByDesc(DeviceStatusLog::getReportTime)
                .last("limit " + safeLimit));
    }

    @Override
    public Map<String, Object> usage(Long id, LocalDateTime from, LocalDateTime to) {
        Device d = detail(id);
        LocalDateTime start = from != null ? from : LocalDateTime.now().minusHours(24);
        LocalDateTime end = to != null ? to : LocalDateTime.now();

        List<DeviceStatusLog> rows = statusLogMapper.selectList(Wrappers.<DeviceStatusLog>lambdaQuery()
                .eq(DeviceStatusLog::getDeviceNo, d.getDeviceNo())
                .ge(DeviceStatusLog::getReportTime, start)
                .le(DeviceStatusLog::getReportTime, end)
                .orderByAsc(DeviceStatusLog::getReportTime));

        // 每两条相邻记录的间隔，就是前一条状态的持续时长
        Map<Integer, Long> secondsByState = new LinkedHashMap<>();
        for (int i = 0; i < rows.size(); i++) {
            DeviceStatusLog cur = rows.get(i);
            LocalDateTime nextTime = (i + 1 < rows.size()) ? rows.get(i + 1).getReportTime() : end;
            long sec = Duration.between(cur.getReportTime(), nextTime).getSeconds();
            // 单段最多算 5 分钟：设备断线时相邻记录可能隔几小时，全算成运行时长会严重失真
            sec = Math.max(0, Math.min(sec, 300));
            Integer state = cur.getRunState() == null ? RunState.IDLE.getCode() : cur.getRunState();
            secondsByState.merge(state, sec, Long::sum);
        }

        Map<String, Long> byStateName = new LinkedHashMap<>();
        long total = 0;
        for (Map.Entry<Integer, Long> e : secondsByState.entrySet()) {
            byStateName.put(RunState.of(e.getKey()).getDesc(), e.getValue());
            total += e.getValue();
        }

        Map<String, Object> result = new LinkedHashMap<>();
        result.put("deviceNo", d.getDeviceNo());
        result.put("from", start);
        result.put("to", end);
        result.put("sampleCount", rows.size());
        result.put("byState", byStateName);
        result.put("totalSeconds", total);
        result.put("busySeconds", total - byStateName.getOrDefault(RunState.IDLE.getDesc(), 0L));
        return result;
    }

    /** 取两个时间中较晚的一个，两个都可能为空 */
    private LocalDateTime maxOf(LocalDateTime a, LocalDateTime b) {
        if (a == null) {
            return b;
        }
        if (b == null) {
            return a;
        }
        return a.isAfter(b) ? a : b;
    }

    private String nullToEmpty(String s) {
        return s == null ? "" : s;
    }
}

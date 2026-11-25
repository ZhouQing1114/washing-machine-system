package com.washer.device.service.impl;

import com.washer.device.DeviceProperties;
import com.washer.device.dto.DeviceRegisterReq;
import com.washer.device.entity.Device;
import com.washer.device.entity.DeviceStatusLog;
import com.washer.device.enums.RunState;
import com.washer.device.mapper.DeviceMapper;
import com.washer.device.mapper.DeviceStatusLogMapper;
import com.washer.mqtt.dto.DeviceReportMsg;
import com.washer.ws.DevicePushService;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.ArgumentCaptor;
import org.mockito.Mock;
import org.mockito.junit.jupiter.MockitoExtension;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.never;
import static org.mockito.Mockito.times;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;

/**
 * 设备业务层单元测试。
 * Mapper 用 Mockito 打桩，不起 Spring、不连数据库，`mvn test` 能秒过——
 * 这也是项目能进 CI 的前提（CI 机器上没有 MySQL）。
 */
@ExtendWith(MockitoExtension.class)
class DeviceServiceImplTest {

    @Mock
    private DeviceMapper deviceMapper;

    @Mock
    private DeviceStatusLogMapper statusLogMapper;

    @Mock
    private DevicePushService pushService;

    /** 用真实的配置对象，走代码里的默认值（去重 1 秒） */
    private DeviceProperties properties;

    private DeviceServiceImpl service;

    @BeforeEach
    void setUp() {
        properties = new DeviceProperties();
        service = new DeviceServiceImpl(deviceMapper, statusLogMapper, properties, pushService);
    }

    private Device device(String no, int state) {
        Device d = new Device();
        d.setId(1L);
        d.setDeviceNo(no);
        d.setRunState(state);
        d.setOnlineStatus(0);
        d.setRemainingSec(0);
        d.setFaultCode("");
        d.setCurrentUserNo("");
        return d;
    }

    private DeviceReportMsg report(String no, Integer state) {
        DeviceReportMsg msg = new DeviceReportMsg();
        msg.setDeviceNo(no);
        msg.setRunState(state);
        msg.setCurrentA(5.2);
        msg.setPowerW(1144.0);
        msg.setRemainingSec(600);
        return msg;
    }

    @Test
    @DisplayName("注册成功：新设备默认离线 + 空闲")
    void registerDefaults() {
        when(deviceMapper.selectOne(any())).thenReturn(null);

        DeviceRegisterReq req = new DeviceRegisterReq();
        req.setDeviceNo("WASH-TEST-01");
        req.setName("测试机");

        Device saved = service.register(req);

        assertEquals(0, saved.getOnlineStatus(), "新注册设备应该是离线");
        assertEquals(RunState.IDLE.getCode(), saved.getRunState(), "新注册设备应该是空闲");
        verify(deviceMapper, times(1)).insert(any(Device.class));
    }

    @Test
    @DisplayName("设备编号重复：抛业务异常，不落库")
    void registerDuplicateThrows() {
        when(deviceMapper.selectOne(any())).thenReturn(device("WASH-TEST-01", 0));

        DeviceRegisterReq req = new DeviceRegisterReq();
        req.setDeviceNo("WASH-TEST-01");
        req.setName("重复机");

        IllegalArgumentException ex = assertThrows(IllegalArgumentException.class, () -> service.register(req));
        assertEquals(true, ex.getMessage().contains("已存在"));
        verify(deviceMapper, never()).insert(any(Device.class));
    }

    @Test
    @DisplayName("上报未知设备：返回 null，既不更新也不写时序")
    void reportUnknownDeviceIgnored() {
        when(deviceMapper.selectOne(any())).thenReturn(null);

        Device result = service.applyReport(report("WASH-UNKNOWN", RunState.WASHING.getCode()));

        assertNull(result);
        verify(deviceMapper, never()).updateById(any(Device.class));
        verify(statusLogMapper, never()).insert(any(DeviceStatusLog.class));
    }

    @Test
    @DisplayName("正常上报：更新设备状态、写一条时序、推一次 WebSocket")
    void reportUpdatesDeviceAndLog() {
        Device d = device("WASH-TEST-01", RunState.IDLE.getCode());
        when(deviceMapper.selectOne(any())).thenReturn(d);

        service.applyReport(report("WASH-TEST-01", RunState.WASHING.getCode()));

        assertEquals(RunState.WASHING.getCode(), d.getRunState());
        assertEquals(1, d.getOnlineStatus(), "能上报就应标为在线");
        assertEquals(600, d.getRemainingSec());
        verify(statusLogMapper, times(1)).insert(any(DeviceStatusLog.class));
        verify(pushService, times(1)).pushState(any(Device.class));
    }

    @Test
    @DisplayName("非法跳转：设备状态不变，但原始上报仍然写进时序表")
    void illegalTransitionKeepsStateButLogsRaw() {
        Device d = device("WASH-TEST-01", RunState.IDLE.getCode());
        when(deviceMapper.selectOne(any())).thenReturn(d);

        service.applyReport(report("WASH-TEST-01", RunState.SPINNING.getCode()));

        assertEquals(RunState.IDLE.getCode(), d.getRunState(), "非法跳转不能改设备状态");

        ArgumentCaptor<DeviceStatusLog> captor = ArgumentCaptor.forClass(DeviceStatusLog.class);
        verify(statusLogMapper).insert(captor.capture());
        assertEquals(RunState.SPINNING.getCode(), captor.getValue().getRunState(), "时序表要保留原始上报值");
    }

    @Test
    @DisplayName("去重：1 秒内的重复上报只写一条时序")
    void duplicateReportIsDropped() {
        Device d = device("WASH-TEST-01", RunState.WASHING.getCode());
        when(deviceMapper.selectOne(any())).thenReturn(d);

        service.applyReport(report("WASH-TEST-01", RunState.WASHING.getCode()));
        service.applyReport(report("WASH-TEST-01", RunState.WASHING.getCode()));

        verify(statusLogMapper, times(1)).insert(any(DeviceStatusLog.class));
    }

    @Test
    @DisplayName("心跳：刷新最后心跳并标记在线")
    void heartbeatMarksOnline() {
        Device d = device("WASH-TEST-01", RunState.IDLE.getCode());
        when(deviceMapper.selectOne(any())).thenReturn(d);

        service.heartbeat("WASH-TEST-01", null);

        assertEquals(1, d.getOnlineStatus());
        verify(deviceMapper, times(1)).updateById(d);
    }
}

package com.washer.device.service.impl;

import com.baomidou.mybatisplus.core.toolkit.Wrappers;
import com.washer.device.dto.DeviceRegisterReq;
import com.washer.device.dto.DeviceStateUpdateReq;
import com.washer.device.entity.Device;
import com.washer.device.enums.RunState;
import com.washer.device.mapper.DeviceMapper;
import com.washer.device.service.DeviceService;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.util.StringUtils;

import java.util.List;

/**
 * 设备业务实现。
 * 规则集中放在这一层，Controller 只做参数接收，不写 if-else 业务判断。
 */
@Slf4j
@Service
@RequiredArgsConstructor
public class DeviceServiceImpl implements DeviceService {

    private final DeviceMapper deviceMapper;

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
            RunState.of(req.getRunState());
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

    private String nullToEmpty(String s) {
        return s == null ? "" : s;
    }
}

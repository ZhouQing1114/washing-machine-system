package com.washer.device.task;

import com.baomidou.mybatisplus.core.toolkit.Wrappers;
import com.washer.device.DeviceProperties;
import com.washer.device.entity.Device;
import com.washer.device.enums.RunState;
import com.washer.device.mapper.DeviceMapper;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Component;

import java.time.LocalDateTime;
import java.util.List;

/**
 * 设备状态定时任务：把「结束待取件」太久没人取走的机器自动放回空闲。
 *
 * 为什么必须做？
 * 现实中洗完衣服没人及时取，机器一直挂在「结束待取件」，
 * 排队里的人永远等不到空位，队列会被堵死。
 * 这是一个纯业务兜底，不依赖设备上报——设备断电了也要能自己恢复。
 */
@Slf4j
@Component
@RequiredArgsConstructor
public class DeviceStateTask {

    private final DeviceMapper deviceMapper;
    private final DeviceProperties properties;

    /** 每分钟扫一次，阈值取 washer.device.finish-timeout-minutes */
    @Scheduled(fixedDelay = 60_000)
    public void releaseFinishedDevices() {
        LocalDateTime deadline = LocalDateTime.now().minusMinutes(properties.getFinishTimeoutMinutes());
        List<Device> finished = deviceMapper.selectList(Wrappers.<Device>lambdaQuery()
                .eq(Device::getRunState, RunState.FINISHED.getCode())
                .lt(Device::getLastReport, deadline));

        if (finished.isEmpty()) {
            return;
        }

        for (Device d : finished) {
            d.setRunState(RunState.IDLE.getCode());
            d.setRemainingSec(0);
            deviceMapper.updateById(d);
            log.info("设备结束待取件超时 {} 分钟，自动释放为空闲 deviceNo={}", properties.getFinishTimeoutMinutes(), d.getDeviceNo());
        }
    }
}

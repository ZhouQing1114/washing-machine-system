package com.washer.device.mapper;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import com.washer.device.entity.DeviceStatusLog;
import org.apache.ibatis.annotations.Mapper;

/**
 * 时序表 Mapper。同样继承 BaseMapper，够用就先不写自定义 SQL。
 */
@Mapper
public interface DeviceStatusLogMapper extends BaseMapper<DeviceStatusLog> {
}

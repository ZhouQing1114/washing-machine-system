package com.washer.device.mapper;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import com.washer.device.entity.Device;
import org.apache.ibatis.annotations.Mapper;

/**
 * 设备表 Mapper。继承 BaseMapper 后，
 * 增删改查（insert / selectById / selectList / updateById / deleteById）全部自动具备，
 * 不用自己写 XML，只有复杂统计才另加自定义方法。
 */
@Mapper
public interface DeviceMapper extends BaseMapper<Device> {
}

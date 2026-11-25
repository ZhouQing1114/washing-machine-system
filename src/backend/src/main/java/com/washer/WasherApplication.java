package com.washer;

import org.mybatis.spring.annotation.MapperScan;
import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.scheduling.annotation.EnableScheduling;

/**
 * 后端启动类。
 * <p>
 * 组员1 负责的“设备域”代码都放在 com.washer.device 与 com.washer.mqtt 两个包下：
 * - device：设备信息维护、设备在线状态判定（对外的 REST 接口 + 数据库读写）
 * - mqtt：接收边缘节点上报、解析运行阶段、状态流转、推送给前端
 */
@EnableScheduling
@MapperScan("com.washer.**.mapper")
@SpringBootApplication
public class WasherApplication {

    public static void main(String[] args) {
        SpringApplication.run(WasherApplication.class, args);
    }
}

package com.washer.common;

import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import java.time.LocalDateTime;
import java.util.LinkedHashMap;
import java.util.Map;

/**
 * 健康检查接口。用途只有一个：启动后访问 /api/health 能返回时间，
 * 证明 Spring Boot 已经跑起来、端口没被占用、编码没问题。
 */
@RestController
@RequestMapping("/api")
public class HealthController {

    @GetMapping("/health")
    public Result<Map<String, Object>> health() {
        Map<String, Object> m = new LinkedHashMap<>();
        m.put("status", "up");
        m.put("time", LocalDateTime.now().toString());
        m.put("service", "washer-backend");
        return Result.ok(m);
    }
}

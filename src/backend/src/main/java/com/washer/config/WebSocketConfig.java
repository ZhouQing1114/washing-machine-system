package com.washer.config;

import com.washer.ws.DeviceWebSocketHandler;
import lombok.RequiredArgsConstructor;
import org.springframework.context.annotation.Configuration;
import org.springframework.web.socket.config.annotation.EnableWebSocket;
import org.springframework.web.socket.config.annotation.WebSocketConfigurer;
import org.springframework.web.socket.config.annotation.WebSocketHandlerRegistry;

/**
 * WebSocket 配置：把 /ws/devices 这个地址交给 DeviceWebSocketHandler 处理。
 *
 * 为什么用 WebSocket 而不是轮询？
 * 洗衣机状态变化是「事件驱动」的：大部分时间没变化，一变就要立刻看到。
 * 轮询要么延迟高（间隔长），要么浪费请求（间隔短）。WebSocket 一次连接、服务端主动推，
 * 100 台设备也只需维持 100 条长连接，比每秒 100 次 HTTP 请求省得多。
 */
@Configuration
@EnableWebSocket
@RequiredArgsConstructor
public class WebSocketConfig implements WebSocketConfigurer {

    private final DeviceWebSocketHandler deviceWebSocketHandler;

    @Override
    public void registerWebSocketHandlers(WebSocketHandlerRegistry registry) {
        // setAllowedOriginPatterns("*") 仅便于本地联调；上线要收紧成小程序/前端的真实域名
        registry.addHandler(deviceWebSocketHandler, "/ws/devices")
                .setAllowedOriginPatterns("*");
    }
}

package com.washer.ws;

import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Component;
import org.springframework.web.socket.CloseStatus;
import org.springframework.web.socket.TextMessage;
import org.springframework.web.socket.WebSocketSession;
import org.springframework.web.socket.handler.TextWebSocketHandler;

import java.io.IOException;
import java.util.Set;
import java.util.concurrent.CopyOnWriteArraySet;

/**
 * 设备状态推送的 WebSocket 端点。
 *
 * 要点：
 * 1. 会话集合用 CopyOnWriteArraySet：读多写少（推送频繁、连接建立/断开少），线程安全且无需加锁；
 * 2. 广播时逐个 try-catch：某个前端断线不能影响其他人的推送；
 * 3. 只做「服务端推」，客户端发来的消息一律忽略（这里不承担指令下发职责）。
 */
@Slf4j
@Component
public class DeviceWebSocketHandler extends TextWebSocketHandler {

    private final Set<WebSocketSession> sessions = new CopyOnWriteArraySet<>();

    @Override
    public void afterConnectionEstablished(WebSocketSession session) {
        sessions.add(session);
        log.info("WebSocket 连接建立 id={} 当前连接数={}", session.getId(), sessions.size());
    }

    @Override
    public void afterConnectionClosed(WebSocketSession session, CloseStatus status) {
        sessions.remove(session);
        log.info("WebSocket 连接关闭 id={} 当前连接数={}", session.getId(), sessions.size());
    }

    @Override
    protected void handleTextMessage(WebSocketSession session, TextMessage message) {
        // 客户端只需订阅，不需要发消息；收到内容直接忽略
        log.debug("收到客户端消息（忽略）id={} payload={}", session.getId(), message.getPayload());
    }

    /** 广播给所有在线连接，单条发送失败只影响自己 */
    public void broadcast(String json) {
        for (WebSocketSession session : sessions) {
            if (!session.isOpen()) {
                sessions.remove(session);
                continue;
            }
            try {
                synchronized (session) {
                    session.sendMessage(new TextMessage(json));
                }
            } catch (IOException e) {
                log.warn("推送失败，移除连接 id={} err={}", session.getId(), e.getMessage());
                sessions.remove(session);
            }
        }
    }

    /** 当前在线前端数量，健康检查和大屏调试用 */
    public int onlineCount() {
        return sessions.size();
    }
}

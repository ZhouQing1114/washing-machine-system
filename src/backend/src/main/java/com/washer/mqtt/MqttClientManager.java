package com.washer.mqtt;

import jakarta.annotation.PostConstruct;
import jakarta.annotation.PreDestroy;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.eclipse.paho.client.mqttv3.IMqttDeliveryToken;
import org.eclipse.paho.client.mqttv3.MqttCallbackExtended;
import org.eclipse.paho.client.mqttv3.MqttClient;
import org.eclipse.paho.client.mqttv3.MqttConnectOptions;
import org.eclipse.paho.client.mqttv3.MqttException;
import org.eclipse.paho.client.mqttv3.MqttMessage;
import org.eclipse.paho.client.mqttv3.persist.MemoryPersistence;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Component;
import org.springframework.util.StringUtils;

import java.nio.charset.StandardCharsets;

/**
 * MQTT 客户端管理器：负责连接 broker、订阅主题、断线重连、下发指令。
 *
 * 设计要点：
 * 1. 启动时 broker 没起来也**不能让整个应用启动失败**，所以 connect 包在 try-catch 里；
 * 2. 用一个 30 秒的定时任务兜底重连，防止进程启动后才起 broker 的场景；
 * 3. 重连成功后必须重新订阅——broker 重启会丢掉订阅关系，这是最容易被忽略的一步。
 */
@Slf4j
@Component
@RequiredArgsConstructor
public class MqttClientManager {

    private final MqttProperties properties;
    private final MqttMessageHandler messageHandler;

    private volatile MqttClient client;

    @PostConstruct
    public void init() {
        try {
            connect();
        } catch (Exception e) {
            log.warn("MQTT 首次连接失败（不影响应用启动，30 秒后自动重试）：{}", e.getMessage());
        }
    }

    /** 建立连接并订阅，已连接则直接返回 */
    public synchronized void connect() throws MqttException {
        if (client != null && client.isConnected()) {
            return;
        }
        if (client == null) {
            client = new MqttClient(properties.getBroker(), properties.getClientId(), new MemoryPersistence());
            client.setCallback(new Callback());
        }

        MqttConnectOptions options = new MqttConnectOptions();
        options.setCleanSession(true);
        options.setAutomaticReconnect(true);
        options.setConnectionTimeout(10);
        options.setKeepAliveInterval(30);
        if (StringUtils.hasText(properties.getUsername())) {
            options.setUserName(properties.getUsername());
        }
        if (StringUtils.hasText(properties.getPassword())) {
            options.setPassword(properties.getPassword().toCharArray());
        }

        client.connect(options);
        subscribe();
        log.info("MQTT 已连接 broker={} clientId={}", properties.getBroker(), properties.getClientId());
    }

    /** 订阅上报与心跳两个通配主题：+ 表示只匹配一层，正好对应 {deviceNo} */
    private void subscribe() throws MqttException {
        client.subscribe(properties.getTopicUpPrefix() + "/+", properties.getQos());
        client.subscribe(properties.getTopicHeartbeatPrefix() + "/+", properties.getQos());
        log.info("订阅成功 {} + /+ , {}/+", properties.getTopicUpPrefix(), properties.getTopicHeartbeatPrefix());
    }

    /** 兜底重连：只有真正断开时才重连，避免无意义地刷日志 */
    @Scheduled(fixedDelay = 30_000)
    public void keepAlive() {
        try {
            if (client == null || !client.isConnected()) {
                connect();
            }
        } catch (Exception e) {
            log.warn("MQTT 重连失败，稍后继续：{}", e.getMessage());
        }
    }

    /** 下发指令给设备，如开始/停止/预约 */
    public void publishToDevice(String deviceNo, String json) throws MqttException {
        String topic = properties.getTopicDownPrefix() + "/" + deviceNo;
        MqttMessage message = new MqttMessage(json.getBytes(StandardCharsets.UTF_8));
        message.setQos(properties.getQos());
        client.publish(topic, message);
        log.info("下发指令 topic={} payload={}", topic, json);
    }

    @PreDestroy
    public void shutdown() {
        try {
            if (client != null && client.isConnected()) {
                client.disconnect();
            }
            if (client != null) {
                client.close();
            }
            log.info("MQTT 连接已关闭");
        } catch (MqttException e) {
            log.warn("关闭 MQTT 连接异常：{}", e.getMessage());
        }
    }

    /** Paho 的回调：收到报文转给 handler，断线记日志，重连成功补订阅 */
    private class Callback implements MqttCallbackExtended {

        @Override
        public void connectComplete(boolean reconnect, String serverURI) {
            log.info("MQTT 连接完成 reconnect={} server={}", reconnect, serverURI);
            if (reconnect) {
                try {
                    subscribe();
                } catch (MqttException e) {
                    log.warn("重连后重新订阅失败：{}", e.getMessage());
                }
            }
        }

        @Override
        public void connectionLost(Throwable cause) {
            log.warn("MQTT 连接断开，等待自动重连：{}", cause == null ? "unknown" : cause.getMessage());
        }

        @Override
        public void messageArrived(String topic, MqttMessage message) {
            messageHandler.handle(topic, message.getPayload());
        }

        @Override
        public void deliveryComplete(IMqttDeliveryToken token) {
            // 下发指令的确认，暂不处理
        }
    }
}

package com.washer.mqtt;

import lombok.Data;
import org.springframework.boot.context.properties.ConfigurationProperties;
import org.springframework.stereotype.Component;

/**
 * MQTT 相关配置，对应 application.yml 里的 washer.mqtt.* 节点。
 * 单独抽出来，是为了换 broker（本地 amqtt / EMQX / 阿里云 IoT）时只改配置不改代码。
 */
@Data
@Component
@ConfigurationProperties(prefix = "washer.mqtt")
public class MqttProperties {

    /** broker 地址，如 tcp://127.0.0.1:1883 */
    private String broker = "tcp://127.0.0.1:1883";

    /** 客户端 id，同一个 broker 上不能重复 */
    private String clientId = "washer-backend";

    /** 用户名，可为空 */
    private String username = "";

    /** 密码，可为空 */
    private String password = "";

    /** 上报主题前缀：washer/up/{deviceNo} */
    private String topicUpPrefix = "washer/up";

    /** 心跳主题前缀：washer/heartbeat/{deviceNo} */
    private String topicHeartbeatPrefix = "washer/heartbeat";

    /** 下发主题前缀：washer/down/{deviceNo} */
    private String topicDownPrefix = "washer/down";

    /** QoS 等级 0/1/2 */
    private int qos = 1;
}

#include <WiFi.h>
#include <PubSubClient.h>

const char* ssid = "Wokwi-GUEST";
const char* password = "";
// 我们用公共测试服务器测试格式
const char* mqtt_server = "broker.hivemq.com"; 

WiFiClient espClient;
PubSubClient client(espClient);

void setup() {
  Serial.begin(115200);
  WiFi.begin(ssid, password);
  
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }
  Serial.println("\nWiFi 连上了！");
  
  client.setServer(mqtt_server, 1883);
}

void loop() {
  // 1. 读取 34 引脚的值 (0-4095)
  int sensorValue = analogRead(34); 
  
  // 2. 把 0-4095 的读数，模拟成 0-8A 的电流
  float currentA = (sensorValue / 4095.0) * 8.0;
  float powerW = currentA * 220.0;

  // 3. 简单模拟状态（小于0.5A算空闲，否则算洗涤）
  int runState = (currentA < 0.5) ? 0 : 1; 
  
  // 4. 严格照抄组员1的字段名拼 JSON
  String jsonPayload = "{";
  jsonPayload += "\"deviceNo\":\"WASH-A101-01\",";
  jsonPayload += "\"runState\":" + String(runState) + ",";
  jsonPayload += "\"currentA\":" + String(currentA, 2) + ",";
  jsonPayload += "\"powerW\":" + String(powerW, 1) + ",";
  jsonPayload += "\"remainingSec\":600,";
  jsonPayload += "\"firmwareVer\":\"v1.0-sim\"";
  jsonPayload += "}";

  // 连接并发送
  if (!client.connected()) {
    if (client.connect("Wokwi_Group5_UniqueName")) {
      Serial.println("MQTT 连上了！");
    }
  }
  
  if (client.connected()) {
    client.publish("washer/up/WASH-A101-01", jsonPayload.c_str());
    Serial.println("Sent: " + jsonPayload);
  }

  delay(2000); // 2秒发一次
}
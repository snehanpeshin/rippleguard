/*
  RF Privacy Monitor - ESP32 RSSI Node

  First hardware prototype:
  - Connects ESP32 to Wi-Fi
  - Reads RSSI repeatedly
  - Converts signal changes into a simple motionEnergy proxy
  - Sends JSON over UDP to the Mac bridge

  This is not CSI yet. It is a practical live RF pipeline test.
*/

#include <WiFi.h>
#include <WiFiUdp.h>

const char* WIFI_SSID = "YOUR_WIFI_NAME";
const char* WIFI_PASSWORD = "YOUR_WIFI_PASSWORD";

// Set this to your Mac IP address. In earlier tests it was 10.0.0.174.
IPAddress BRIDGE_IP(10, 0, 0, 174);
const uint16_t BRIDGE_PORT = 5005;

const char* NODE_ID = "esp32-1";
const uint32_t SAMPLE_MS = 250;

WiFiUDP udp;
float rssiBaseline = -60.0;
float previousRssi = -60.0;
float motionEnergy = 0.0;
float breathingProxy = 0.0;
uint32_t lastSample = 0;
uint32_t sampleIndex = 0;
bool baselineReady = false;

void setup() {
  Serial.begin(115200);
  delay(300);

  WiFi.mode(WIFI_STA);
  WiFi.begin(WIFI_SSID, WIFI_PASSWORD);
  Serial.print("Connecting to Wi-Fi");
  while (WiFi.status() != WL_CONNECTED) {
    delay(400);
    Serial.print(".");
  }
  Serial.println();
  Serial.print("ESP32 IP: ");
  Serial.println(WiFi.localIP());
  Serial.print("Bridge: ");
  Serial.print(BRIDGE_IP);
  Serial.print(":");
  Serial.println(BRIDGE_PORT);
}

void loop() {
  if (millis() - lastSample < SAMPLE_MS) return;
  lastSample = millis();
  sampleIndex += 1;

  int rssi = WiFi.RSSI();
  if (!baselineReady) {
    rssiBaseline = rssi;
    previousRssi = rssi;
    baselineReady = true;
  }

  float baselineDelta = abs(rssi - rssiBaseline);
  float quickDelta = abs(rssi - previousRssi);
  previousRssi = rssi;

  // Learn slowly so normal room quiet becomes baseline, while people/doors remain visible.
  rssiBaseline = rssiBaseline * 0.992 + rssi * 0.008;

  // Coarse RF disturbance proxy. Higher means the room's RF pattern changed.
  motionEnergy = constrain(baselineDelta * 9.0 + quickDelta * 7.0, 0.0, 100.0);

  // Placeholder rhythmic proxy from RSSI changes. The Mac/app treats this as non-medical.
  float rhythm = 0.5 + 0.5 * sin(sampleIndex * 0.075);
  breathingProxy = constrain((motionEnergy < 35.0 ? rhythm * 0.35 : rhythm * 0.12), 0.0, 1.0);

  float confidence = constrain(50.0 + min((baselineDelta + quickDelta) * 5.0, 25.0) + (WiFi.status() == WL_CONNECTED ? 20.0 : 0.0), 0.0, 100.0);

  char payload[256];
  snprintf(
    payload,
    sizeof(payload),
    "{\"timestamp\":%lu,\"nodeId\":\"%s\",\"rssi\":%d,\"motionEnergy\":%.1f,\"breathingProxy\":%.3f,\"confidence\":%.1f}",
    millis(),
    NODE_ID,
    rssi,
    motionEnergy,
    breathingProxy,
    confidence
  );

  udp.beginPacket(BRIDGE_IP, BRIDGE_PORT);
  udp.print(payload);
  udp.endPacket();

  Serial.println(payload);
}

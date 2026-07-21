# RF Privacy Monitor Hardware Path

## What this first version does

This uses a generic ESP32 as a simple RF disturbance node:

```text
ESP32 RSSI samples -> UDP :5005 -> Mac bridge -> WebSocket :5006 -> RF Privacy Monitor
```

It is not ultrasound, medical imaging, or true CSI body mapping yet. It is the first live
RF pipeline test.

## 1. Edit the ESP32 sketch

Open:

```text
hardware/esp32-rssi-node/esp32-rssi-node.ino
```

Change:

```cpp
const char* WIFI_SSID = "YOUR_WIFI_NAME";
const char* WIFI_PASSWORD = "YOUR_WIFI_PASSWORD";
IPAddress BRIDGE_IP(10, 0, 0, 174);
```

Use your Mac Wi-Fi IP for `BRIDGE_IP`.

## 2. Flash with Arduino IDE

Use board type close to your module, commonly:

```text
ESP32 Dev Module
```

Install the ESP32 board package if needed, then upload the sketch.

## 3. Start the Mac bridge

From the project folder:

```bash
python3 bridge/rf_bridge.py
```

It listens on:

```text
UDP 5005 from ESP32
WebSocket 5006 from browser
```

## 4. Open the app

Open the RF Privacy Monitor and connect WebSocket:

```text
ws://10.0.0.174:5006
```

Then tap Connect.

## Later upgrade

For stronger sensing, replace this RSSI sketch with ESP-IDF CSI firmware. The browser
contract can stay the same if the bridge emits:

```json
{
  "timestamp": 1720000000,
  "nodeId": "esp32-1",
  "rssi": -54,
  "motionEnergy": 42,
  "breathingProxy": 0.28,
  "confidence": 76
}
```

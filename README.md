# RippleGuard + RippleNode One

Camera-free RF privacy sensing using the low-cost **RippleNode One** device and a local
RippleGuard app dashboard.

RippleGuard watches changes in the wireless signal pattern around a room and turns them into
simple privacy events such as quiet, movement, entry-like change, and still presence. It is built
to be cheap, local-first, and easy to trial with commodity ESP32 hardware.

**RippleGuard** is the app and sensing platform. **RippleNode One** is the first physical device.

## Safety

Experimental privacy monitor. Not a medical device. Not for diagnosis, treatment, safety-critical
alerts, or health decisions.

RippleGuard does not image the body, does not scan inside the body, and does not provide health
measurements. It estimates room-level RF disturbance patterns.

## What It Uses

- RippleNode One ESP32 Wi-Fi RSSI readings
- Local UDP bridge on a Mac or computer
- Browser WebSocket dashboard
- Rolling baseline and noise-floor scoring
- Local CSV logs for tuning

## What It Can Estimate

- Room quiet
- Movement likelihood
- Entry-like wireless pattern change
- Still presence proxy
- Protected-area disturbance
- Placement quality and confidence
- Calibrated likely-zone map after the user captures room fingerprints
- 3D room probability view powered by local Three.js

## Project Structure

```text
.
├── index.html
├── styles.css
├── script.js
├── manifest.webmanifest
├── sw.js
├── icons
│   └── rippleguard-icon.svg
├── docs
│   ├── app
│   │   └── rippleguard-app-blueprint.md
│   └── device
│       ├── device-design.md
│       ├── industrial-design.md
│       ├── ripplenode-one-blueprint.svg
│       └── ripplenode-one-brief.md
├── bridge
│   ├── rf_bridge.py
│   └── analyze_rf_log.py
├── hardware
    ├── README.md
    └── esp32-rssi-node
        └── esp32-rssi-node.ino
└── ios
    └── RippleGuard
        ├── BridgeSettings.swift
        ├── ContentView.swift
        ├── Info.plist
        ├── PrivacyInfo.xcprivacy
        ├── RippleGuardApp.swift
        ├── RippleGuardWebView.swift
        └── README.md
```

## Run The Dashboard

From the project folder:

```bash
python3 -m http.server 5180 --bind 0.0.0.0
```

Open on the same computer:

```text
http://127.0.0.1:5180
```

Open on iPhone using your computer's local IP:

```text
http://YOUR_COMPUTER_IP:5180
```

## Run Live RippleNode One Mode

1. Open `hardware/esp32-rssi-node/esp32-rssi-node.ino`.
2. Enter your Wi-Fi name, Wi-Fi password, and bridge computer IP.
3. Upload the sketch to the RippleNode One prototype using Arduino IDE.
4. Start the bridge:

```bash
python3 bridge/rf_bridge.py
```

5. In the browser app, connect to:

```text
ws://YOUR_COMPUTER_IP:5006
```

## Analyze A Trial

The bridge writes local CSV logs in `logs/`. Analyze one with:

```bash
python3 bridge/analyze_rf_log.py logs/rf-samples-YYYYMMDD-HHMMSS.csv
```

Use the output to tune placement and thresholds.

## Calibrated Zone Map

RippleGuard can approximate where disturbance is happening by comparing the live RF pattern with
captured room fingerprints.

1. Keep the room quiet and reset the baseline.
2. Stand or move in a zone such as Door, Desk, Bed, Cabinet, or Window.
3. Tap Capture Zone.
4. Repeat for a few zones.

The map then shows the most likely disturbed zone. This is not object imaging like LiDAR; it is a
probability estimate from wireless signal changes.

## 3D Room View

The 3D map shows a simple room model with router, RippleNode One, protected-area markers, and live
disturbance columns. Taller/brighter columns mean the current RF pattern is closer to that
calibrated zone.

This is not a 3D object scan. With one RippleNode One device it is best understood as a spatial confidence display.
For more object-like mapping, use multiple nodes around the room.

## Best Placement

For one RippleNode One device, place it near the Wi-Fi router, doorway, desk, cabinet, or protected area edge.
It works best when a person crosses through the signal path between RippleNode One and router.

One node can estimate disturbance intensity. Multiple nodes improve zone confidence.

## Device Design

The first hardware product is named **RippleNode One**.

See:

```text
docs/device/device-design.md
docs/device/industrial-design.md
docs/device/ripplenode-one-blueprint.svg
docs/device/ripplenode-one-brief.md
docs/app/rippleguard-app-blueprint.md
```

Recommended first build: USB-powered ESP32 module, one LED, one calibration button, plastic
enclosure, and careful antenna keepout.

## Product App Blueprint

The app flow is documented in:

```text
docs/app/rippleguard-app-blueprint.md
```

The main experience is already available as the installable browser app at `app.html`, with demo
mode and live RippleNode One bridge mode.

The first native iPhone prototype scaffold is in:

```text
ios/RippleGuard
```

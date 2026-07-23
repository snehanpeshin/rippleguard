# RippleGuard App Blueprint

RippleGuard is the user-facing app for RippleNode One. It should stay simple: place the device, start a room baseline, watch the room state, and review events.

## Primary User Flow

1. **Choose mode**
   - Demo mode for instant testing.
   - Live mode for RippleNode One data through the local bridge.

2. **Place device**
   - Put RippleNode One near the router, entry path, desk, cabinet, or protected area.
   - Keep the room still for 20-30 seconds.

3. **Set baseline**
   - Tap reset baseline.
   - The app records the normal room signal pattern.

4. **Try movement**
   - Walk through the path between the router and RippleNode One.
   - Pause near the protected area.
   - Open and close the door if that is part of the trial.

5. **Read simple outputs**
   - Room state: quiet, movement, entry-like change, or still presence.
   - Confidence: how stable the reading is.
   - Zone estimate: likely area of disturbance after calibration.
   - Event log: what changed and when.

## Current Web App

The current app is a browser/PWA dashboard:

- `app.html` is the installable app shell.
- `script.js` handles simulation, live WebSocket input, scoring, charts, and the 3D room view.
- `bridge/rf_bridge.py` receives ESP32 UDP samples and streams them to the app.

## iPhone App Direction

The fastest native iPhone app can be a SwiftUI shell around the same local dashboard:

- SwiftUI onboarding screen.
- Local network permission explanation.
- WKWebView pointing to `https://ripplenode.one/app.html` or a local bridge URL.
- Saved bridge address.
- A status page explaining whether the app is in demo mode or live RippleNode mode.

The deeper native version can replace the web socket layer with:

- CoreBluetooth setup for future BLE configuration of RippleNode One.
- Network framework browser for local bridge discovery.
- Local event storage.
- CSV export through the iOS share sheet.

## Data Contract

The app expects one sample stream:

```csv
timestamp,nodeId,rssi,noise,delta,energy,confidence,zone
```

Recommended JSON message:

```json
{
  "timestamp": 1784820000.12,
  "nodeId": "ripple-01",
  "rssi": -58,
  "noise": 2.4,
  "delta": 6.8,
  "energy": 42,
  "confidence": 0.76,
  "zone": "Door"
}
```

## App Screens

- **Start**: choose Demo or Live.
- **Connect**: enter bridge address or auto-detect later.
- **Baseline**: quiet-room countdown and baseline quality.
- **Monitor**: room state, confidence, 3D map, live chart.
- **Calibrate Zones**: capture fingerprints for Door, Desk, Cabinet, Bed, Window, Custom.
- **History**: event timeline and CSV export.
- **Device Help**: placement, LED states, and troubleshooting.

## Safety Language

RippleGuard is a privacy and room-awareness prototype. It does not see through walls with body detail, does not identify people, and does not provide medical or safety-critical alerts.

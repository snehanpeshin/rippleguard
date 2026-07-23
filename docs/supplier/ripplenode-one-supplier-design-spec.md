# RippleNode One Supplier Design Specification

**Product:** RippleGuard camera-free room privacy monitor  
**Device:** RippleNode One  
**Document purpose:** Supplier design brief, quotation package, and pilot-manufacturing checklist  
**Revision:** v0.1 prototype supplier draft  
**Date:** July 23, 2026  
**Prepared for:** Prototype hardware supplier, PCB assembly partner, enclosure supplier, or industrial design partner

## 1. Product Summary

RippleGuard is a camera-free room privacy monitoring product. RippleNode One is the first hardware device for RippleGuard. It is a small USB-powered ESP32-based wireless disturbance node that sits near an existing Wi-Fi router, doorway, desk, cabinet, or protected area.

The device does not use a camera or microphone. It does not identify people, record conversations, or create medical or safety-critical alerts. It reads wireless signal changes and sends room-level signal samples to the RippleGuard app through a local bridge.

## 2. Supplier Objective

The supplier is asked to support a low-cost pilot-ready device design for RippleNode One.

The first supplier deliverable should include:

- PCB schematic and layout review
- Prototype PCB fabrication and assembly
- Plastic enclosure concept suitable for pilot units
- BOM with part numbers, alternates, and lead times
- Basic firmware flashing support
- Assembly and test process proposal
- Unit cost estimate at 10, 50, 200, 500, and 1,000 units
- Notes on RF layout, manufacturability, and compliance risk

## 3. Product Requirements

### 3.1 Functional Requirements

- Use one pre-certified ESP32 Wi-Fi/BLE module.
- Connect to a configured Wi-Fi network.
- Sample RSSI or equivalent Wi-Fi signal strength data.
- Send local sample packets to a bridge computer or gateway over the local network.
- Support a future firmware path for ESP32 CSI or richer signal features if the selected module and firmware stack allow it.
- Provide one visible status LED.
- Provide one recessed setup/calibration button.
- Support USB-powered operation.
- Use a plastic enclosure with a clear antenna keepout area.

### 3.2 Non-Functional Requirements

- Low-cost first build.
- Simple assembly.
- No battery in v1.
- No camera.
- No microphone.
- No display.
- No speaker.
- No cellular module.
- No user-accessible high voltage.
- No medical claims or safety-critical claims on labeling or packaging.

## 4. Preferred Hardware Architecture

```text
USB-C 5V input
  -> input protection / ESD protection
  -> 3.3V regulator
  -> ESP32 module
  -> status LED
  -> setup/calibration button
  -> programming/test pads
```

## 5. Recommended Main Components

| Block | Requirement | Supplier Notes |
|---|---|---|
| MCU/radio | ESP32-WROOM, ESP32-C3, or ESP32-S3 module | Prefer a pre-certified module with integrated antenna. Supplier should recommend best option for cost, availability, and Wi-Fi RSSI/CSI feasibility. |
| Power input | USB-C power-only | No data required for normal use. Add ESD protection near connector. |
| Regulator | 5V to 3.3V regulator | Must handle ESP32 Wi-Fi current peaks with margin. |
| LED | One RGB LED or one single-color LED | RGB preferred for better setup feedback, but single-color acceptable for cost reduction. |
| Button | One tactile switch | Recessed or flush enclosure access. Used for baseline, setup mode, and factory reset. |
| Test pads | 3.3V, GND, EN, IO0/BOOT, TX, RX | Needed for programming, debug, and production test. |
| Enclosure | Matte ABS or PC/ABS plastic | No metal around antenna. No lens-like opening. |

## 6. PCB Requirements

### 6.1 Board Target

Recommended prototype board:

- Size target: 50 mm x 35 mm
- Layer count: 2-layer acceptable if RF module layout rules are followed
- USB-C connector on one short edge
- ESP32 module at opposite edge
- Antenna facing outward toward plastic enclosure wall
- Button and LED on top face
- Mounting holes optional for pilot enclosure

### 6.2 Antenna Keepout

The antenna area is critical. Supplier must follow the module vendor reference layout exactly.

Avoid near the antenna:

- Copper pour
- Ground plane where vendor disallows it
- Screws
- Metalized labels
- Battery
- Tall metal components
- Shield cans
- USB connector
- Dense wiring or cable loops

Supplier should clearly mark the antenna keepout in PCB drawings and enclosure drawings.

### 6.3 Test and Programming

The board should expose:

- 3.3V
- GND
- EN / reset
- IO0 / boot
- TX
- RX

Supplier should propose a basic flashing jig or pogo-pin method for pilot production.

## 7. Enclosure Requirements

### 7.1 Form Factor

Preferred first form:

- Rounded rectangle or small puck
- Width: 52-58 mm
- Height: 42-48 mm
- Depth: 18-24 mm
- Corner radius: 10-14 mm
- Matte ABS or PC/ABS
- Color: charcoal, graphite, or soft white

### 7.2 External Features

- USB-C port opening
- One small LED window or light pipe
- One recessed setup button
- Optional embossed RippleNode One mark
- Optional adhesive pad zone on rear or bottom
- Optional keyhole mount for wall placement

### 7.3 Visual Restrictions

The enclosure should not look like a camera, microphone, speaker, medical device, or alarm siren.

Avoid:

- Lens-like circles
- Microphone-hole patterns
- Speaker grille patterns
- Bright red alarm styling
- Medical-device styling
- Metal faceplate near antenna

## 8. LED and Button Behavior

| State | LED Behavior |
|---|---|
| Booting | Slow blue pulse |
| Ready / quiet | Soft green |
| Calibration | Amber pulse |
| Event noticed | Brief amber flash |
| Bridge disconnected | Slow blue blink |
| Error | Red double blink |

Button behavior:

- Short press: mark current room as quiet baseline
- Long press 5 seconds: setup mode
- Long press 12 seconds: factory reset

Supplier should confirm whether selected LED and button placement supports easy user visibility and access.

## 9. Firmware and Data Contract

For the first pilot, firmware can be simple. The device should connect to Wi-Fi and transmit signal samples locally.

Recommended sample payload:

```json
{
  "timestamp": 1720000000,
  "nodeId": "ripplenode-one",
  "rssi": -54,
  "noise": 2.4,
  "delta": 6.8,
  "motionEnergy": 42,
  "confidence": 76
}
```

Future firmware may add:

```json
{
  "amplitudeProxy": 0.42,
  "phaseProxy": 0.19,
  "subcarrierEnergy": 0.73
}
```

Supplier should not design the app protocol as a closed system. Keep room for additional RF signal fields in future firmware.

## 10. Manufacturing Plan

### Phase 1: Bench Prototype

- Quantity: 5-10 units
- ESP32 dev board or simple custom PCB
- Off-the-shelf or 3D-printed enclosure
- Goal: verify Wi-Fi connection, RSSI sampling, bridge streaming, and user placement workflow

### Phase 2: Pilot Prototype

- Quantity: 25-50 units
- Custom PCB
- 3D-printed or low-cost molded enclosure
- Basic programming jig
- Basic packaging
- Goal: test placement in multiple rooms and collect performance logs

### Phase 3: Pre-Production

- Quantity: 200-500 units
- DFM review
- Compliance pre-scan
- Improved enclosure tooling
- Production test process
- Goal: validate cost, assembly time, RF performance, and support workflow

## 11. Quality Control Tests

Supplier should propose a production test process covering:

- Visual inspection
- USB power-on test
- 3.3V regulator output test
- ESP32 programming success
- Wi-Fi connection success
- RSSI sample output success
- UDP or network packet transmission success
- LED state test
- Button short-press and long-press test
- Antenna area visual inspection
- Enclosure fit and USB-C alignment

Recommended acceptance checks:

| Test | Acceptance Criteria |
|---|---|
| Power | Device boots reliably from standard USB 5V source |
| Wi-Fi | Connects to configured test SSID |
| Sample output | Emits valid sample packet within 10 seconds of connection |
| LED | Shows boot, ready, calibration, and error states |
| Button | Detects short press and long press |
| Enclosure | USB-C fits cleanly; button accessible; LED visible |
| RF layout | Antenna keepout matches module vendor guidance |

## 12. Compliance and Labeling Notes

Supplier should recommend the compliance path based on region and production volume.

Important notes:

- Use a pre-certified ESP32 module where possible.
- Final product testing may still be needed.
- Any antenna changes may affect certification path.
- Avoid medical, safety, surveillance, or emergency claims.
- Label as a privacy-monitoring prototype or room-awareness device.

Suggested pilot label language:

```text
RippleNode One
Camera-free room privacy monitor node
USB 5V
No camera. No microphone.
Prototype / pilot unit
```

## 13. Packaging Concept

Pilot package should include:

- RippleNode One device
- USB-C cable
- Quick start card
- QR code to RippleGuard app
- Basic placement guide
- Privacy promise: No camera. No microphone. Local-first.

Quick start card should say:

1. Place RippleNode One near router, doorway, desk, cabinet, or protected area.
2. Power with USB-C.
3. Open the RippleGuard dashboard.
4. Keep the room still and set baseline.
5. Walk through the room to test movement and zone response.

## 14. Supplier Questions for Quote

Please answer:

1. Which ESP32 module do you recommend for cost, availability, RF stability, and future CSI feasibility?
2. Can you provide schematic, PCB layout, assembly, and enclosure support?
3. What is the expected unit cost at 10, 50, 200, 500, and 1,000 units?
4. What is the lead time for prototype PCB assembly?
5. Can you support pre-flashing firmware?
6. Can you create a simple programming/test jig?
7. Can you provide 3D enclosure CAD and prototype prints?
8. What compliance risks should be addressed before paid pilot sales?
9. What enclosure material and antenna orientation do you recommend?
10. Can you provide alternate BOM parts for supply chain flexibility?

## 15. Non-Negotiable Design Boundaries

- Keep the first device USB-powered.
- Keep the device camera-free and microphone-free.
- Use a pre-certified ESP32 module unless there is a strong cost or performance reason not to.
- Preserve antenna keepout rules.
- Keep the enclosure plastic near the antenna.
- Keep the design low cost and easy to assemble.
- Do not add battery, display, speaker, cellular module, or extra sensors in v1 unless explicitly approved.

## 16. Open Items

Items supplier should help finalize:

- Exact ESP32 module selection
- USB-C connector model
- Regulator model
- LED type and light-pipe method
- Button position and mechanical access
- PCB dimensions after enclosure fit check
- Enclosure manufacturing path for 10, 50, and 500 units
- Compliance path and labeling requirements
- Production flashing method
- Production test fixture

## 17. Reference Links

- Product site: https://ripplenode.one/
- App dashboard: https://ripplenode.one/app.html
- GitHub repository: https://github.com/snehanpeshin/rippleguard
- MicroCD Labs product page: https://www.microcdlabs.com/rippleguard.html

## 18. Supplier Response Checklist

Supplier should return:

- Recommended architecture
- BOM estimate
- PCB quote
- Assembly quote
- Enclosure quote
- Prototype timeline
- Pilot timeline
- Compliance notes
- Risk notes
- Required files from MicroCD Labs

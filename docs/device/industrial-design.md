# RippleNode One Industrial Design

## Design Intent

RippleNode One should look like a privacy-first room sensor, not a camera, speaker, medical device,
or security camera. The object should feel calm, small, and trustworthy.

## Recommended First Form

Small USB-powered puck or rounded rectangle.

```text
Width: 52-58 mm
Height: 42-48 mm
Depth: 18-24 mm
Corner radius: 10-14 mm
Material: matte ABS or PC/ABS plastic
Color: charcoal, graphite, or soft white
```

## Front Face

- No lens-like shapes
- One subtle ripple mark
- One tiny status light
- Optional embossed `RippleNode One`
- No visible screw heads on the front

## Back/Bottom

- USB-C power port
- Recessed setup/reset button
- Regulatory label area
- Optional wall-mount adhesive pad zone
- Optional keyhole mount for pilot enclosure

## Antenna Rules

The ESP32 module antenna side should face outward through plastic.

Avoid:

- Metal near the antenna
- Screws in the antenna path
- Copper pour under the antenna keepout
- Battery or dense components under the antenna
- Metallic label stickers near the antenna

## Light Behavior

| State | LED |
| --- | --- |
| Booting | slow blue pulse |
| Ready/quiet | soft green |
| Calibration | amber pulse |
| Event noticed | brief amber flash |
| Bridge disconnected | slow blue blink |
| Error | red double blink |

## Setup Button

Single button behavior:

- Short press: mark current room quiet baseline
- Long press 5 seconds: setup mode
- Long press 12 seconds: factory reset

## Pilot Enclosure Path

1. Use a standard off-the-shelf plastic enclosure for bench units.
2. 3D print 10-25 pilot enclosures after board dimensions stabilize.
3. Test antenna performance in the printed enclosure.
4. Move to injection molding only after user placement and RF performance are proven.

## Visual Brand System

Use the ripple motif:

- One central dot = room node
- Expanding rings = RF pattern
- Green = quiet/ready
- Blue = connected/learning
- Amber = activity/event
- Red = error only

## Packaging Concept

Simple pilot box:

- RippleNode One device
- USB-C cable
- Quick start card
- QR code to `ripplenode.one/app.html`
- Privacy promise printed clearly: `No camera. No microphone. Local-first.`

## First Manufacturing Target

For the first paid/pilot version, keep the BOM simple:

- ESP32 module
- USB-C power
- One LED
- One button
- No battery
- No display
- No microphone
- No camera

This keeps the device cheap and reduces compliance, support, and manufacturing risk.

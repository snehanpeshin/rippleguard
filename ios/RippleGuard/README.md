# RippleGuard iOS Prototype

This folder contains a minimal SwiftUI wrapper for the RippleGuard dashboard.

Use it as the first native iPhone app path:

1. Create a new iOS App project in Xcode named `RippleGuard`.
2. Replace the generated Swift files with the files in this folder.
3. Add the `Info.plist` values to the app target.
4. Run on iPhone.

Default app URL:

```text
https://ripplenode.one/app.html
```

For local testing, set the dashboard URL to:

```text
http://YOUR_MAC_IP:5180/app.html
```

The ESP32 data still reaches the dashboard through the local bridge:

```text
ws://YOUR_MAC_IP:5006
```

RippleGuard is a room-awareness privacy prototype. It does not identify people, image bodies, or provide safety-critical alerts.

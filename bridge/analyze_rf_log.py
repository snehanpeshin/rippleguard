#!/usr/bin/env python3
"""
Analyze RF Privacy Monitor CSV logs.

Use after a trial session:
  python3 bridge/analyze_rf_log.py logs/rf-samples-YYYYMMDD-HHMMSS.csv
"""

from __future__ import annotations

import csv
import math
import statistics
import sys
from collections import defaultdict


def number(value: str, fallback: float = 0.0) -> float:
    try:
        return float(value)
    except (TypeError, ValueError):
        return fallback


def percentile(values: list[float], pct: float) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    index = min(len(ordered) - 1, max(0, round((pct / 100) * (len(ordered) - 1))))
    return ordered[index]


def describe_node(node_id: str, rows: list[dict]) -> None:
    motion = [number(row.get("motionEnergy")) for row in rows]
    rssi = [number(row.get("rssi"), math.nan) for row in rows]
    rssi = [value for value in rssi if math.isfinite(value)]
    confidence = [number(row.get("confidence")) for row in rows]

    quiet_floor = percentile(motion, 30)
    noisy_floor = percentile(motion, 80)
    strong_event = max(45.0, quiet_floor + max(12.0, statistics.pstdev(motion) * 2.4))
    entry_event = max(65.0, quiet_floor + max(22.0, statistics.pstdev(motion) * 3.8))
    rssi_swing = max(rssi) - min(rssi) if rssi else 0.0
    mean_confidence = statistics.fmean(confidence) if confidence else 0.0

    print(f"\nNode: {node_id}")
    print(f"Samples: {len(rows)}")
    print(f"Quiet floor: {quiet_floor:.1f}/100")
    print(f"Busy floor: {noisy_floor:.1f}/100")
    print(f"Suggested movement threshold: {strong_event:.1f}/100")
    print(f"Suggested entry threshold: {entry_event:.1f}/100")
    print(f"RSSI swing: {rssi_swing:.1f} dB")
    print(f"Average confidence: {mean_confidence:.1f}%")

    if len(rows) < 120:
        print("Recommendation: collect at least 2 minutes for better tuning.")
    elif rssi_swing < 4:
        print("Recommendation: move the ESP32 so people cross between it and the Wi-Fi router.")
    elif quiet_floor > 35:
        print("Recommendation: the room baseline is noisy. Recalibrate when the room is still.")
    else:
        print("Recommendation: placement looks usable for privacy monitoring.")


def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: python3 bridge/analyze_rf_log.py logs/rf-samples-YYYYMMDD-HHMMSS.csv")
        return 2

    path = sys.argv[1]
    by_node: dict[str, list[dict]] = defaultdict(list)
    with open(path, newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            by_node[row.get("nodeId") or "unknown"].append(row)

    total = sum(len(rows) for rows in by_node.values())
    print(f"RF Privacy Monitor Analysis: {path}")
    print(f"Total samples: {total}")
    print(f"Nodes seen: {len(by_node)}")

    for node_id, rows in sorted(by_node.items()):
        describe_node(node_id, rows)

    if len(by_node) == 1:
        print("\nMap note: one ESP32 can show intensity changes, not accurate room location.")
    elif len(by_node) < 3:
        print("\nMap note: two ESP32 nodes can compare zones, but location confidence is still limited.")
    else:
        print("\nMap note: three or more nodes can support stronger zone-level privacy monitoring.")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())

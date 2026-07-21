#!/usr/bin/env python3
"""
RF Privacy Monitor bridge.

Receives JSON samples from ESP32 over UDP on port 5005 and broadcasts them to
browser clients over WebSocket on port 5006.

No external Python packages required.
"""

from __future__ import annotations

import argparse
import asyncio
import base64
import csv
import hashlib
import json
import os
import socket
import struct
import time
from datetime import datetime
from typing import Set


clients: Set[asyncio.StreamWriter] = set()
log_writer = None
log_file = None
latest_sample = {
    "timestamp": int(time.time() * 1000),
    "nodeId": "bridge",
    "rssi": None,
    "motionEnergy": 0,
    "breathingProxy": 0,
    "confidence": 0,
}

LOG_FIELDS = [
    "receivedAt",
    "timestamp",
    "nodeId",
    "rssi",
    "motionEnergy",
    "breathingProxy",
    "confidence",
]


def websocket_accept_key(key: str) -> str:
    magic = "258EAFA5-E914-47DA-95CA-C5AB0DC85B11"
    digest = hashlib.sha1((key + magic).encode("ascii")).digest()
    return base64.b64encode(digest).decode("ascii")


def encode_ws_text(message: str) -> bytes:
    payload = message.encode("utf-8")
    length = len(payload)
    if length < 126:
        header = struct.pack("!BB", 0x81, length)
    elif length < 65536:
        header = struct.pack("!BBH", 0x81, 126, length)
    else:
        header = struct.pack("!BBQ", 0x81, 127, length)
    return header + payload


async def send_json(writer: asyncio.StreamWriter, sample: dict) -> None:
    writer.write(encode_ws_text(json.dumps(sample, separators=(",", ":"))))
    await writer.drain()


async def broadcast(sample: dict) -> None:
    dead = []
    for writer in list(clients):
        try:
            await send_json(writer, sample)
        except Exception:
            dead.append(writer)
    for writer in dead:
        clients.discard(writer)
        writer.close()


def open_log(log_dir: str) -> None:
    global log_writer, log_file
    os.makedirs(log_dir, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    path = os.path.join(log_dir, f"rf-samples-{stamp}.csv")
    log_file = open(path, "w", newline="", encoding="utf-8")
    log_writer = csv.DictWriter(log_file, fieldnames=LOG_FIELDS)
    log_writer.writeheader()
    log_file.flush()
    print(f"Logging samples to {path}")


def log_sample(sample: dict) -> None:
    if not log_writer:
        return
    row = {
        "receivedAt": int(time.time() * 1000),
        "timestamp": sample.get("timestamp"),
        "nodeId": sample.get("nodeId"),
        "rssi": sample.get("rssi"),
        "motionEnergy": sample.get("motionEnergy"),
        "breathingProxy": sample.get("breathingProxy"),
        "confidence": sample.get("confidence"),
    }
    log_writer.writerow(row)
    log_file.flush()


async def websocket_handler(reader: asyncio.StreamReader, writer: asyncio.StreamWriter) -> None:
    try:
        request = await reader.readuntil(b"\r\n\r\n")
        headers = request.decode("latin1").split("\r\n")
        key = ""
        for line in headers:
            if line.lower().startswith("sec-websocket-key:"):
                key = line.split(":", 1)[1].strip()
                break
        if not key:
            writer.close()
            return

        response = (
            "HTTP/1.1 101 Switching Protocols\r\n"
            "Upgrade: websocket\r\n"
            "Connection: Upgrade\r\n"
            f"Sec-WebSocket-Accept: {websocket_accept_key(key)}\r\n"
            "\r\n"
        )
        writer.write(response.encode("ascii"))
        await writer.drain()

        clients.add(writer)
        await send_json(writer, latest_sample)
        print(f"WebSocket client connected ({len(clients)} total)")

        while not reader.at_eof():
            await reader.read(1024)
    except Exception:
        pass
    finally:
        clients.discard(writer)
        writer.close()
        print(f"WebSocket client disconnected ({len(clients)} total)")


async def udp_listener(host: str, port: int) -> None:
    global latest_sample
    loop = asyncio.get_running_loop()
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.setblocking(False)
    sock.bind((host, port))
    print(f"UDP listening on {host}:{port}")

    while True:
        data, address = await loop.sock_recvfrom(sock, 4096)
        try:
            sample = json.loads(data.decode("utf-8"))
            sample.setdefault("timestamp", int(time.time() * 1000))
            sample.setdefault("nodeId", f"{address[0]}:{address[1]}")
            latest_sample = sample
            log_sample(sample)
            await broadcast(sample)
            print(f"sample {sample.get('nodeId')} rssi={sample.get('rssi')} motion={sample.get('motionEnergy')}")
        except Exception as exc:
            print(f"bad UDP sample from {address}: {exc}")


async def heartbeat() -> None:
    while True:
        await asyncio.sleep(2)
        if latest_sample.get("nodeId") == "bridge":
            await broadcast(latest_sample)


async def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--udp-host", default="0.0.0.0")
    parser.add_argument("--udp-port", type=int, default=5005)
    parser.add_argument("--ws-host", default="0.0.0.0")
    parser.add_argument("--ws-port", type=int, default=5006)
    parser.add_argument("--log-dir", default="logs")
    args = parser.parse_args()

    open_log(args.log_dir)
    ws_server = await asyncio.start_server(websocket_handler, args.ws_host, args.ws_port)
    print(f"WebSocket listening on {args.ws_host}:{args.ws_port}")
    async with ws_server:
        await asyncio.gather(
            ws_server.serve_forever(),
            udp_listener(args.udp_host, args.udp_port),
            heartbeat(),
        )


if __name__ == "__main__":
    asyncio.run(main())

#!/usr/bin/env python3
"""
Deterministic headless Chrome CDP screenshot capture (zero external dependencies!).
Reuses ONE Chrome instance with SwiftShader WebGL and polls document.body.dataset.scReady === '1'
before calling Page.captureScreenshot — eliminating blank/flaky SwiftShader frames!
"""

import base64
import hashlib
import json
import os
import socket
import struct
import subprocess
import time
import urllib.request
from pathlib import Path
from urllib.parse import urlparse

CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"


class SimpleWS:
    """Minimal RFC-6455 client for local Chrome DevTools Protocol."""
    def __init__(self, ws_url, timeout=25):
        u = urlparse(ws_url)
        self.sock = socket.create_connection((u.hostname, u.port), timeout=timeout)
        self.sock.settimeout(timeout)
        key = base64.b64encode(os.urandom(16)).decode()
        path = u.path + (f"?{u.query}" if u.query else "")
        req = (
            f"GET {path} HTTP/1.1\r\n"
            f"Host: {u.hostname}:{u.port}\r\n"
            f"Upgrade: websocket\r\n"
            f"Connection: Upgrade\r\n"
            f"Sec-WebSocket-Key: {key}\r\n"
            f"Sec-WebSocket-Version: 13\r\n\r\n"
        )
        self.sock.sendall(req.encode("ascii"))
        buf = b""
        while b"\r\n\r\n" not in buf:
            chunk = self.sock.recv(4096)
            if not chunk:
                raise ConnectionError("WebSocket handshake failed")
            buf += chunk
        self._buf = buf.split(b"\r\n\r\n", 1)[1]
        self._id = 0

    def _recv_exact(self, n):
        while len(self._buf) < n:
            chunk = self.sock.recv(65536)
            if not chunk:
                raise ConnectionError("WebSocket closed")
            self._buf += chunk
        data, self._buf = self._buf[:n], self._buf[n:]
        return data

    def send_text(self, text):
        payload = text.encode("utf-8")
        mask = os.urandom(4)
        hdr = bytearray([0x81])
        ln = len(payload)
        if ln < 126:
            hdr.append(0x80 | ln)
        elif ln < 65536:
            hdr.append(0x80 | 126)
            hdr.extend(struct.pack("!H", ln))
        else:
            hdr.append(0x80 | 127)
            hdr.extend(struct.pack("!Q", ln))
        hdr.extend(mask)
        masked = bytes(b ^ mask[i % 4] for i, b in enumerate(payload))
        self.sock.sendall(bytes(hdr) + masked)

    def recv_text(self):
        chunks = []
        while True:
            b1, b2 = self._recv_exact(2)
            fin = (b1 & 0x80) != 0
            opcode = b1 & 0x0F
            ln = b2 & 0x7F
            if ln == 126:
                ln = struct.unpack("!H", self._recv_exact(2))[0]
            elif ln == 127:
                ln = struct.unpack("!Q", self._recv_exact(8))[0]
            if b2 & 0x80:
                mask = self._recv_exact(4)
                data = bytes(b ^ mask[i % 4] for i, b in enumerate(self._recv_exact(ln)))
            else:
                data = self._recv_exact(ln)
            if opcode == 0x8:
                raise ConnectionError("WS close frame")
            if opcode == 0x9:  # ping
                continue
            chunks.append(data)
            if fin:
                return b"".join(chunks).decode("utf-8", errors="replace")

    def call(self, method, params=None):
        self._id += 1
        cid = self._id
        self.send_text(json.dumps({"id": cid, "method": method, "params": params or {}}))
        while True:
            msg = json.loads(self.recv_text())
            if msg.get("id") == cid:
                if "error" in msg:
                    raise RuntimeError(f"CDP {method} error: {msg['error']}")
                return msg.get("result", {})

    def close(self):
        try:
            self.sock.close()
        except Exception:
            pass


def capture_batch(jobs, width=960, height=620, debug_port=9233):
    """jobs: list of (url, out_png_path, wait_expr_or_none, settle_sec)"""
    proc = subprocess.Popen(
        [
            CHROME, "--headless=new", "--no-sandbox", "--disable-gpu-sandbox",
            "--enable-webgl", "--use-gl=angle", "--use-angle=swiftshader",
            "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist",
            f"--remote-debugging-port={debug_port}",
            f"--window-size={width},{height}",
            "about:blank",
        ],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    ws = None
    results = []
    try:
        # Wait for DevTools HTTP endpoint
        target_ws = None
        for _ in range(50):
            try:
                data = json.loads(urllib.request.urlopen(f"http://127.0.0.1:{debug_port}/json/list", timeout=2).read().decode())
                pages = [x for x in data if x.get("type") == "page" and x.get("webSocketDebuggerUrl")]
                if pages:
                    target_ws = pages[0]["webSocketDebuggerUrl"]
                    break
            except Exception:
                time.sleep(0.2)
        if not target_ws:
            raise RuntimeError("Chrome DevTools endpoint failed to start")

        ws = SimpleWS(target_ws, timeout=30)
        ws.call("Page.enable")
        ws.call("Runtime.enable")
        ws.call("Emulation.setDeviceMetricsOverride", {"width": width, "height": height, "deviceScaleFactor": 1, "mobile": False})

        for url, out_path, wait_expr, settle in jobs:
            out_path = Path(out_path)
            out_path.parent.mkdir(parents=True, exist_ok=True)
            ws.call("Page.navigate", {"url": url})
            deadline = time.time() + 18.0
            if wait_expr:
                while time.time() < deadline:
                    try:
                        r = ws.call("Runtime.evaluate", {"expression": wait_expr, "returnByValue": True})
                        if r.get("result", {}).get("value") is True:
                            break
                    except Exception:
                        pass
                    time.sleep(0.15)
            time.sleep(settle)
            shot = ws.call("Page.captureScreenshot", {"format": "png", "fromSurface": True})
            blob = base64.b64decode(shot["data"])
            out_path.write_bytes(blob)
            results.append((out_path.name, len(blob)))
    finally:
        if ws:
            ws.close()
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except Exception:
            proc.kill()
    return results

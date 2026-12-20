"""Codex Toolkit • local proxy diagnostics. No settings are changed."""
import argparse
import base64
import hashlib
import json
import os
from pathlib import Path
import re
import socket
import subprocess
import urllib.parse
import urllib.request


def detect():
    proxies = urllib.request.getproxies()
    raw = proxies.get("https") or proxies.get("http") or proxies.get("all", "")
    url = urllib.parse.urlsplit(raw if "://" in raw else "http://" + raw)
    if url.hostname not in ("localhost", "127.0.0.1") or url.username is not None:
        raise ValueError
    if url.scheme not in ("http", "socks5", "socks5h"):
        raise ValueError
    return url.port, url.scheme.removesuffix("h")


def probe(proxy, protocol, ws=None):
    cmd = ["curl", "-q", "--silent", "--max-time", "8", "--proxy", proxy,
           "--noproxy", "", "--http1.1", "--output", os.devnull]
    if ws:
        key = base64.b64encode(os.urandom(16)).decode()
        cmd += ["--dump-header", "-", "-H", "Connection: Upgrade", "-H", "Upgrade: websocket",
                "-H", "Sec-WebSocket-Version: 13", "-H", "Sec-WebSocket-Key: " + key,
                "https://" + ws]
    else:
        cmd += ["--head", "--write-out", "%{http_code}", protocol + "://chatgpt.com/"]
    try:
        result = subprocess.run(cmd, capture_output=True, timeout=11)
    except (OSError, subprocess.TimeoutExpired):
        return "curl unavailable or timeout"
    if ws:
        digest = hashlib.sha1((key + "258EAFA5-E914-47DA-95CA-C5AB0DC85B11").encode()).digest()
        headers = result.stdout.split(b"\r\n\r\n")
        for block in headers:
            if block.startswith(b"HTTP/1.1 101 "):
                fields = {k.lower(): v.strip() for k, _, v in
                          (line.partition(b":") for line in block.splitlines()[1:])}
                if (fields.get(b"sec-websocket-accept") == base64.b64encode(digest)
                        and fields.get(b"upgrade", b"").lower() == b"websocket"
                        and b"upgrade" in fields.get(b"connection", b"").lower().split(b", ")):
                    return "101"
        return "upgrade not confirmed"
    if result.returncode or not re.fullmatch(rb"[1-5][0-9]{2}", result.stdout):
        return "transport error"
    return result.stdout.decode()


def diagnose(args, report):
    port, mode = (args.port, args.proxy or "http") if args.port is not None else detect()
    if not port or not 1 <= port <= 65535:
        return 2
    report["proxy"] = mode
    try:
        with socket.create_connection(("127.0.0.1", port), timeout=4):
            report["TCP"] = "OK"
    except OSError:
        report["TCP"] = "failed"
        return 3
    proxy = ("socks5h" if mode == "socks5" else "http") + "://127.0.0.1:" + str(port)
    if args.online:
        report["HTTPS"] = probe(proxy, "https")
    if args.http:
        report["HTTP"] = probe(proxy, "http")
    if args.ws:
        report["WSS"] = probe(proxy, "https", args.ws)
    if any(not report[k].isdigit() for k in ("HTTP", "HTTPS", "WSS") if k in report):
        return 4
    return 0


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--port", type=int)
    p.add_argument("--proxy", choices=["http", "socks5"])
    p.add_argument("--online", action="store_true", help="HTTPS HEAD to chatgpt.com")
    p.add_argument("--http", action="store_true", help="Unencrypted HTTP HEAD to chatgpt.com")
    p.add_argument("--ws", help="WSS host/path without scheme or credentials")
    p.add_argument("--report", type=Path, help="Write a new redacted JSON file")
    args = p.parse_args()
    if args.proxy and args.port is None:
        p.error("--proxy requires --port")
    if args.ws is not None and not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9.-]+/[A-Za-z0-9_./-]*", args.ws):
        p.error("Expected host/path")
    data = {}
    try:
        status = diagnose(args, data)
    except ValueError:
        status = 2
    data["exit"] = status
    print(json.dumps(data, indent=2))
    print(["检查完成，请核对响应码", "", "请指定本机代理端口", "本机连接失败", "在线检查失败，请核对代理协议和目标服务"][status])
    if args.report:
        try:
            with args.report.open("x", encoding="utf8") as f:
                json.dump(data, f, indent=2)
        except OSError:
            raise SystemExit("Cannot create report. Choose a new writable path.")
    raise SystemExit(status)

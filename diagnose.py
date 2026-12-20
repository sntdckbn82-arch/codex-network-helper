"""Diagnose a local HTTP proxy without changing settings. Python 3.9+."""
import argparse
import http.client
import os
import socket
import ssl
import urllib.parse
import urllib.request


def diagnose(port, online=False):
    for key in ("HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY", "NO_PROXY"):
        print(key, "set" if os.getenv(key) or os.getenv(key.lower()) else "unset")
    if port is None:
        proxies = urllib.request.getproxies()
        raw = proxies.get("https") or proxies.get("http") or ""
        try:
            url = urllib.parse.urlsplit(raw if "://" in raw else "http://" + raw)
            if url.scheme != "http" or url.hostname not in ("127.0.0.1", "localhost"):
                return 2
            port = url.port or 80
        except ValueError:
            return 2
    if not 1 <= port <= 65535:
        return 2
    try:
        with socket.create_connection(("127.0.0.1", port), timeout=4):
            print("Loopback TCP OK")
    except OSError:
        return 3
    if not online:
        return 0
    conn = http.client.HTTPSConnection("127.0.0.1", port, timeout=6,
                                       context=ssl.create_default_context())
    try:
        conn.set_tunnel("chatgpt.com", 443)
        conn.request("HEAD", "/", headers={"Host": "chatgpt.com"})
        print("HTTPS response", conn.getresponse().status)
        return 0
    except (OSError, http.client.HTTPException):
        return 4
    finally:
        conn.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, help="Local HTTP proxy port")
    parser.add_argument("--online", action="store_true", help="Send HEAD to chatgpt.com via proxy")
    result = diagnose(**vars(parser.parse_args()))
    print({0: "Selected checks passed", 2: "Specify a valid local HTTP proxy port",
           3: "Local TCP unavailable", 4: "CONNECT, TLS or HTTP failed"}[result])
    raise SystemExit(result)

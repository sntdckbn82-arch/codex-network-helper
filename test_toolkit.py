"""Local smoke tests. Run without Python optimization."""
from pathlib import Path
import tempfile

if not __debug__:
    raise SystemExit("Run without -O")


def reject(kind, fn, *args):
    try:
        fn(*args)
    except kind:
        return
    raise AssertionError("Expected rejection")


def run(root):
    import socket
    from argparse import Namespace
    from unittest.mock import patch
    import diagnose

    with socket.socket() as server:
        server.bind(("127.0.0.1", 0))
        args = Namespace(port=server.getsockname()[1], proxy="socks5", online=False, http=False, ws=None)
        assert diagnose.diagnose(args, {}) == 3
        server.listen()
        data = {}
        assert diagnose.diagnose(args, data) == 0
        assert data == {"proxy": "socks5", "TCP": "OK"}
        print("PASS  Local TCP and redacted fields")
        args.online = args.http = True
        args.ws = "example.org/socket"
        with patch("diagnose.probe", side_effect=["403", "200", "101"]) as mock:
            assert diagnose.diagnose(args, data) == 0
            assert mock.call_count == 3 and data["HTTPS"] == "403"
            assert mock.call_args.args[0].startswith("socks5h://")
        print("PASS  HTTP / HTTPS / WSS routing (mock)")
        with patch("diagnose.probe", return_value="transport error"):
            assert diagnose.diagnose(args, {}) == 4
        print("PASS  Simulated upstream failure")
    with patch("diagnose.urllib.request.getproxies", return_value={"https": "http://localhost:8181"}):
        assert diagnose.detect() == (8181, "http")
    print("PASS  Automatic proxy detection (mock)")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as temp:
        run(Path(temp))

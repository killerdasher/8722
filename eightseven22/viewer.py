"""Serve a single pre-rendered report on loopback in the foreground."""

import secrets
import time
from http.server import BaseHTTPRequestHandler, HTTPServer


def view(report: str, seconds: int) -> None:
    if not 1 <= seconds <= 3600:
        raise ValueError("invalid viewing duration")
    route = "/" + secrets.token_urlsafe(24)
    content = report.encode("utf-8")

    class Handler(BaseHTTPRequestHandler):
        timeout = 2

        def do_GET(self) -> None:
            if self.path != route:
                self.send_error(404)
                return
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Referrer-Policy", "no-referrer")
            self.send_header("X-Frame-Options", "DENY")
            self.send_header("Content-Length", str(len(content)))
            self.end_headers()
            self.wfile.write(content)

        def log_message(self, format: str, *args: object) -> None:
            pass

    with HTTPServer(("127.0.0.1", 0), Handler) as server:
        server.timeout = 0.25
        print(f"http://127.0.0.1:{server.server_port}{route}", flush=True)
        end = time.monotonic() + seconds
        while time.monotonic() < end:
            server.handle_request()

"""Tiny fictional status API for a DevOps intern assessment. No external services."""
import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit


def readiness():
    environment = os.environ.get("APP_ENV", "development")
    if environment not in ("development", "production"):
        return False, "invalid environment"
    if environment == "production" and not os.environ.get("SERVICE_TOKEN", "").strip():
        return False, "required configuration missing"
    return True, "ready"


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        path = urlsplit(self.path).path
        if path == "/":
            code, body = 200, {"service": "orbit-status", "version": "1.0"}
        elif path == "/health":
            code, body = 200, {"status": "ok"}
        elif path == "/ready":
            ready, reason = readiness()
            code, body = (200 if ready else 503), {"status": reason}
        else:
            code, body = 404, {"error": "not found"}
        payload = json.dumps(body).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def log_message(self, format, *args):
        # Avoid logging arbitrary URL query strings or configuration values.
        print(f'{self.client_address[0]} {self.command} {urlsplit(self.path).path}', flush=True)


def main():
    host = os.environ.get("APP_HOST", "0.0.0.0")
    port = int(os.environ.get("APP_PORT", "8080"))
    with ThreadingHTTPServer((host, port), Handler) as server:
        print(f"orbit-status listening on {host}:{port}", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()

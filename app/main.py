import json
import os
import socket
from http.server import BaseHTTPRequestHandler, HTTPServer

MESSAGE = os.getenv("MESSAGE", "hello")


class Handler(BaseHTTPRequestHandler):
    def _send(self, code, payload):
        body = json.dumps(payload).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path in ("/healthz", "/readyz"):
            self._send(200, {"status": "ok"})
        elif self.path == "/":
            self._send(200, {"message": MESSAGE, "pod": socket.gethostname(), "secret_loaded": bool(os.getenv("API_KEY"))})
        else:
            self._send(404, {"error": "not found"})


if __name__ == "__main__":
    HTTPServer(("0.0.0.0", 8080), Handler).serve_forever()

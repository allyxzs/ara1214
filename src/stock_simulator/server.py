import json
from http.server import BaseHTTPRequestHandler, HTTPServer

from .core import analyze, demo_scenarios
from .web import PAGE


class Handler(BaseHTTPRequestHandler):
    def _json(self, code, obj):
        body = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/api/health":
            self._json(200, {"ok": True, "agente": "ara1214", "porta": 12140})
        elif self.path == "/api/demo":
            self._json(200, analyze(demo_scenarios()))
        elif self.path in ("/", "/index.html"):
            body = PAGE.encode()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        else:
            self._json(404, {"error": "not found"})

    def do_POST(self):
        if self.path != "/api/simulate":
            self._json(404, {"error": "not found"})
            return
        try:
            length = int(self.headers.get("Content-Length", 0))
            data = json.loads(self.rfile.read(length) or b"{}")
            scenarios = data["scenarios"] if isinstance(data, dict) else data
            self._json(200, analyze(scenarios))
        except Exception as e:  # noqa: BLE001 - report as 400 to the client
            self._json(400, {"error": str(e)})

    def log_message(self, *a):
        pass


def serve():
    print("ARA 1214 Stock Simulator at http://127.0.0.1:12140")
    HTTPServer(("127.0.0.1", 12140), Handler).serve_forever()

"""StrukLens local server (Python stdlib only).

Serves the web UI and POST /api/extract. The VisionPsy2 model runs in a
separate local llama.cpp server; this process only forwards the image to
127.0.0.1 and post-processes the answer. No cloud, no account, no upload.
"""
import base64
import json
import os
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from model_client import extract_receipt  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MIME = {".html": "text/html", ".js": "text/javascript", ".css": "text/css",
        ".png": "image/png", ".jpg": "image/jpeg", ".svg": "image/svg+xml"}


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def _send(self, code, body, ctype="application/json"):
        if isinstance(body, (dict, list)):
            body = json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path = self.path.split("?")[0]
        if path == "/":
            path = "/web/index.html"
        full = os.path.normpath(os.path.join(ROOT, path.lstrip("/")))
        if not full.startswith(ROOT) or not os.path.isfile(full):
            return self._send(404, {"error": "not found"})
        with open(full, "rb") as f:
            self._send(200, f.read(), MIME.get(os.path.splitext(full)[1], "text/plain"))

    def do_POST(self):
        if self.path != "/api/extract":
            return self._send(404, {"error": "not found"})
        try:
            length = int(self.headers.get("Content-Length", 0))
            payload = json.loads(self.rfile.read(length))
            image = base64.b64decode(payload["image_base64"])
            mime = payload.get("mime", "image/png")
        except Exception as e:
            return self._send(400, {"error": f"bad request: {e}"})
        try:
            self._send(200, extract_receipt(image, mime))
        except Exception as e:
            self._send(502, {"error": f"VisionPsy2 server unreachable or failed: {e}. "
                                      "Start llama-server first (see README)."})


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8090"))
    print(f"StrukLens on http://127.0.0.1:{port} (model server: "
          f"{os.environ.get('VISIONPSY_SERVER', 'http://127.0.0.1:8080')})")
    ThreadingHTTPServer(("127.0.0.1", port), Handler).serve_forever()

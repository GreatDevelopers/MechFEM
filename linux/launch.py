"""Private local browser host for the shared MechFEM UI (no remote service)."""
import argparse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import hmac
import hashlib
import json
import mimetypes
import os
from pathlib import Path
import secrets
import subprocess
import sys
import tempfile
import threading
import webbrowser

ROOT = Path(__file__).resolve().parents[1]
os.environ["OPENBLAS_NUM_THREADS"] = "1"
if not getattr(sys, "frozen", False):
    sys.path.insert(0, str(ROOT / "src"))
from mechfem._bridge import Engine, OFFLINE_ACTIONS
from mechfem.project import validate_project, solve_project, MAX_FILE_BYTES, _unique_object
from mechfem.analysis import run_analysis, describe_api

MAX_BODY = 6_000_000


def compose(output):
    subprocess.run([sys.executable, str(ROOT / "windows/compose.py"),
                    "--output", str(output)], check=True)
    for name in ("studio.html", "english.html"):
        p = output / name
        html = p.read_text(encoding="utf-8")
        html = html.replace('<title>MechFEM</title>', '<title>MechFEM — private local web candidate</title>')
        html = html.replace('<script src="appearance.js"></script>',
                            '<link rel="manifest" href="/manifest.webmanifest"><meta name="theme-color" content="#102d41">'
                            '<script src="linux-bridge.js"></script>'
                            '<script src="appearance.js"></script>', 1)
        html = html.replace('</body>', '<script src="linux-ui.js"></script><script src="pwa-ui.js"></script></body>', 1)
        p.write_text(html, encoding="utf-8")
    updates = output / "updates.js"
    text = updates.read_text(encoding="utf-8").replace(
        "if(bridge&&!checking&&auto.checked)setTimeout(request,500);",
        "// The local browser candidate has no native updater.")
    updates.write_text(text, encoding="utf-8")
    guide = output / "help-data.js"
    manual = json.loads(guide.read_text(encoding="utf-8").removeprefix("const HELP_DATA=").rstrip().removesuffix(";"))
    manual["en"].insert(0, {"title": "Private Linux browser candidate",
        "body": "The original desktop guide is included for shared features. Linux uses your browser for files and PDF printing. Native OCR, online vision and automatic installation updates are unavailable. Once the offline shell is ready, planar work runs without the local host. Advanced Python analyses need the local terminal. Verify downloaded files."})
    manual["fa"].insert(0, {"title": "نسخه آزمایشی خصوصی لینوکس",
        "body": "این راهنما قابلیت‌های مشترک دسکتاپ را توضیح می‌دهد. در لینوکس فایل‌ها و چاپ PDF با مرورگر انجام می‌شوند. تشخیص عکس، تحلیل تصویری آنلاین و به‌روزرسانی خودکار فعال نیستند. بعد از آماده شدن پوسته آفلاین، تحلیل دوبعدی بدون میزبان کار می‌کند. تحلیل پیشرفته Python به ترمینال نیاز دارد. ذخیره فایل‌ها را بررسی کنید."})
    guide.write_text("const HELP_DATA=" + json.dumps(manual, ensure_ascii=False) + ";\n", encoding="utf-8")
    for name in ("linux-bridge.js", "linux-ui.js", "pwa-ui.js", "pwa.css",
                 "manifest.webmanifest", "mechfem-192.png", "mechfem-512.png"):
        (output / name).write_bytes((ROOT / "linux" / name).read_bytes())
    for name in ("studio.html", "english.html"):
        p = output / name
        p.write_text(p.read_text(encoding="utf-8").replace("</head>", '<link rel="stylesheet" href="/pwa.css"></head>'), encoding="utf-8")
    # Hash *all* cacheable bytes. One immutable shell cache per content revision.
    assets = sorted(p for p in output.iterdir() if p.is_file())
    revision = hashlib.sha256()
    for path in assets:
        revision.update(path.name.encode())
        revision.update(hashlib.sha256(path.read_bytes()).digest())
    worker = (ROOT / "linux" / "service-worker.js").read_text(encoding="utf-8")
    revision.update(worker.encode())
    worker = worker.replace("__CACHE_REVISION__", revision.hexdigest()[:24])
    worker = worker.replace("__PRECACHE_ASSETS__", json.dumps(["/" + p.name for p in assets]))
    (output / "service-worker.js").write_text(worker, encoding="utf-8")


class LocalServer(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = os.name != "nt"

    def __init__(self, port, ui):
        self.token = secrets.token_urlsafe(32)
        self.engine = Engine()
        self.lock = threading.Lock()
        self.assets = {"/" + p.name: p for p in ui.iterdir()
                       if p.is_file() and p.suffix in (".html", ".js", ".css", ".webmanifest", ".png")}
        super().__init__(("127.0.0.1", port), Handler)
        self.origin = f"http://127.0.0.1:{self.server_port}"


class Handler(BaseHTTPRequestHandler):
    def setup(self):
        super().setup()
        self.connection.settimeout(15)

    def log_message(self, *_):
        # Do not log model data, headers or access tokens.
        pass

    def send_bytes(self, status, content, mime):
        self.send_response(status)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(content)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Cross-Origin-Resource-Policy", "same-origin")
        self.send_header("Content-Security-Policy",
                         "default-src 'self'; script-src 'self' 'unsafe-inline'; "
                         "style-src 'self' 'unsafe-inline'; img-src 'self' data: blob:; "
                         "connect-src 'self'; font-src 'self' data:; "
                         "object-src 'none'; base-uri 'none'; frame-ancestors 'none'; form-action 'none'")
        self.end_headers()
        self.wfile.write(content)

    def fail(self, status, error="invalid"):
        self.send_bytes(status, json.dumps({"error": error}).encode(), "application/json")

    def local(self):
        # Exact Host prevents DNS rebinding; refuse cross-site subresource requests.
        return (self.headers.get_all("Host") == [self.server.origin.split("://", 1)[1]]
                and self.headers.get("Sec-Fetch-Site") not in ("cross-site", "same-site")
                and self.headers.get("Origin", self.server.origin) == self.server.origin)

    def do_GET(self):
        if not self.local():
            return self.fail(403)
        if self.path == "/api/session":
            # Require a same-origin custom request header (no CORS preflight allowed).
            if self.headers.get("X-MechFEM-Session") != "1":
                return self.fail(403)
            return self.send_bytes(200, json.dumps({"apiVersion": 1, "token": self.server.token,
                "capabilities": sorted(OFFLINE_ACTIONS), "projectEndpoints": ["validate","solve"], "analysisEndpoint":"/api/analysis", "analysisCapabilities":describe_api()}).encode(), "application/json")
        if self.path == "/":
            name = "/studio.html"
        else:
            name = self.path.split("?", 1)[0]
        path = self.server.assets.get(name)
        if path is None:
            return self.fail(404)
        value = path.read_bytes()
        mime = {".webmanifest":"application/manifest+json", ".js":"application/javascript",
                ".png":"image/png"}.get(path.suffix) or mimetypes.guess_type(path.name)[0] or "application/octet-stream"
        self.send_bytes(200, value, mime if path.suffix == ".png" else mime + "; charset=utf-8")

    def do_POST(self):
        if not self.local() or self.headers.get("Origin") != self.server.origin:
            return self.fail(403)
        if not hmac.compare_digest(self.headers.get("X-MechFEM-Token", "").encode(),
                                   self.server.token.encode()):
            return self.fail(403)
        if self.path not in ("/api/solve", "/api/project/validate", "/api/project/solve", "/api/analysis"):
            return self.fail(404)
        project = self.path.startswith("/api/project/")
        analysis = self.path == "/api/analysis"
        body_limit = MAX_FILE_BYTES if project or analysis else MAX_BODY
        if self.headers.get("Transfer-Encoding") is not None or self.headers.get_content_type() != "application/json":
            return self.fail(415)
        try:
            lengths = self.headers.get_all("Content-Length", [])
            if len(lengths) != 1:
                return self.fail(400)
            length = int(lengths[0])
            if not 0 < length <= body_limit:
                return self.fail(413)
            raw = self.rfile.read(length)
            if len(raw) != length:
                return self.fail(400)
            request = json.loads(raw, object_pairs_hook=_unique_object)
            if project:
                validate_project(request)
            elif analysis:
                if not isinstance(request,dict):return self.fail(400)
            elif not isinstance(request, dict) or request.get("action") not in OFFLINE_ACTIONS:
                return self.fail(400)
        except (ValueError, TypeError, RecursionError, TimeoutError):
            return self.fail(400)
        if not self.server.lock.acquire(blocking=False):
            return self.fail(429)
        try:
            if self.path == "/api/project/validate":
                result = json.dumps({"valid":True,"scope":"input schema only","kind":request["kind"],
                    "nodes":len(request["nodes"]),"members":len(request["edges"]),"apiVersion":1})
            elif analysis:
                try:
                    result = json.dumps(run_analysis(request), allow_nan=False)
                except (ValueError,TypeError,ArithmeticError,RuntimeError,KeyError,IndexError):
                    return self.fail(422,"unsupported_or_invalid_analysis")
                except Exception:
                    return self.fail(500)
            elif self.path == "/api/project/solve":
                try:
                    result = json.dumps(solve_project(request), allow_nan=False)
                except (ValueError, TypeError, ArithmeticError, RuntimeError):
                    return self.fail(422)
                except Exception:
                    # Internal calculation errors never masquerade as solved results.
                    return self.fail(500)
            else:
                result = self.server.engine.respond(raw)
        finally:
            self.server.lock.release()
        self.send_bytes(200, result.encode(), "application/json")


def verified_ui(directory, manifest):
    """Reject incomplete or corrupted portable resources before listening."""
    directory = Path(directory)
    expected = json.loads(Path(manifest).read_text(encoding="utf-8"))
    actual = {p.name:hashlib.sha256(p.read_bytes()).hexdigest()
              for p in directory.iterdir() if p.is_file()}
    if expected != actual:
        raise ValueError("Portable UI integrity check failed; re-extract the original archive.")
    return directory


def open_default_browser(url):
    # Frozen Linux programs change their loader search path. Do not pass the
    # bundled Python libraries to a separately installed system browser.
    current=os.environ.get("LD_LIBRARY_PATH")
    try:
        if getattr(sys,"frozen",False):
            original=os.environ.get("LD_LIBRARY_PATH_ORIG")
            if original is None:
                os.environ.pop("LD_LIBRARY_PATH",None)
            else:
                os.environ["LD_LIBRARY_PATH"]=original
        webbrowser.open(url)
    finally:
        if current is None:os.environ.pop("LD_LIBRARY_PATH",None)
        else:os.environ["LD_LIBRARY_PATH"]=current


def serve(ui,args):
    with LocalServer(args.port, ui) as host:
        url=host.origin + "/studio.html"
        print("MechFEM local Linux host: " + url, flush=True)
        print("Press Ctrl+C to stop the local server. No network service is exposed.", flush=True)
        if not args.no_browser:
            open_default_browser(url)
        try:
            host.serve_forever()
        except KeyboardInterrupt:
            pass


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv[:1] == ["--cli"]:
        from mechfem.__main__ import main as cli
        return cli(argv[1:])
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8765, help="Local port (0 selects a free port; changes browser storage origin).")
    parser.add_argument("--no-browser", action="store_true", help="Print address without opening the default browser.")
    args = parser.parse_args(argv)
    if not 0 <= args.port <= 65535:
        parser.error("port must be 0–65535")
    try:
        if getattr(sys,"frozen",False):
            bundle=Path(sys._MEIPASS)
            serve(verified_ui(bundle/"ui",bundle/"ui-integrity.json"),args)
        else:
            with tempfile.TemporaryDirectory(prefix="mechfem-linux-") as directory:
                ui=Path(directory)
                compose(ui)
                serve(ui,args)
    except (OSError,ValueError,subprocess.CalledProcessError) as exc:
        print(f"Cannot start local server: {exc}",file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())

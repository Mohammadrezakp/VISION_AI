import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import tempfile
import threading
import time
import unittest
import urllib.error
import urllib.request

import uvicorn

PROJECT_ROOT = Path(__file__).resolve().parents[1]
CSS_PATH = PROJECT_ROOT / "app" / "static" / "css" / "style.css"
JS_PATH = PROJECT_ROOT / "app" / "static" / "js" / "main.js"
LOGO_PATH = PROJECT_ROOT / "app" / "static" / "images" / "university-logo.png"

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.main import app  # noqa: E402


def _free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def _http_get(url: str):
    try:
        with urllib.request.urlopen(url, timeout=5) as resp:
            headers = {k.lower(): v for k, v in resp.headers.items()}
            return resp.status, headers, resp.read()
    except urllib.error.HTTPError as exc:
        headers = {k.lower(): v for k, v in exc.headers.items()}
        return exc.code, headers, exc.read()


class StaticAssetsTestCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.port = _free_port()
        cls.base_url = f"http://127.0.0.1:{cls.port}"
        config = uvicorn.Config(
            app,
            host="127.0.0.1",
            port=cls.port,
            log_level="warning",
        )
        cls.server = uvicorn.Server(config)
        cls.thread = threading.Thread(
            target=cls.server.run,
            kwargs={"sockets": None},
            daemon=True,
        )
        cls.thread.start()

        deadline = time.time() + 15
        while not cls.server.started:
            if time.time() > deadline:
                raise RuntimeError("Local Uvicorn server did not start in time.")
            time.sleep(0.05)

    @classmethod
    def tearDownClass(cls):
        cls.server.should_exit = True
        cls.thread.join(timeout=10)

    def test_homepage_references_assets_paths(self):
        status, headers, body = _http_get(f"{self.base_url}/")
        self.assertEqual(status, 200)
        self.assertIn("text/html", headers.get("content-type", ""))
        html = body.decode("utf-8")
        self.assertIn('href="/assets/css/style.css"', html)
        self.assertIn('src="/assets/js/main.js"', html)
        self.assertNotIn("/static/css/style.css", html)
        self.assertNotIn("/static/js/main.js", html)

    def test_assets_css_served_with_css_content_type(self):
        status, headers, body = _http_get(f"{self.base_url}/assets/css/style.css")
        self.assertEqual(status, 200)
        self.assertIn("text/css", headers.get("content-type", ""))
        self.assertEqual(body, CSS_PATH.read_bytes())

    def test_assets_js_served_with_javascript_content_type(self):
        status, headers, body = _http_get(f"{self.base_url}/assets/js/main.js")
        self.assertEqual(status, 200)
        self.assertIn("javascript", headers.get("content-type", ""))
        self.assertEqual(body, JS_PATH.read_bytes())

    def test_university_logo_and_navbar_content_served(self):
        status, headers, body = _http_get(
            f"{self.base_url}/assets/images/university-logo.png"
        )
        self.assertEqual(status, 200)
        self.assertIn("image/png", headers.get("content-type", ""))
        self.assertEqual(body, LOGO_PATH.read_bytes())

        status, _, body = _http_get(f"{self.base_url}/")
        self.assertEqual(status, 200)
        html = body.decode("utf-8")
        self.assertIn('src="/assets/images/university-logo.png"', html)
        self.assertIn('data-en="Arak University of Technology"', html)
        self.assertIn('data-fa="دانشگاه صنعتی اراک"', html)
        self.assertIn('id="languageBtn"', html)
        self.assertIn('<span>VISION</span> AI', html)

    def test_legacy_static_mount_still_works_locally(self):
        for prefix in ("/static",):
            status, _, body = _http_get(f"{self.base_url}{prefix}/css/style.css")
            self.assertEqual(status, 200)
            self.assertEqual(body, CSS_PATH.read_bytes())

            status, _, body = _http_get(f"{self.base_url}{prefix}/js/main.js")
            self.assertEqual(status, 200)
            self.assertEqual(body, JS_PATH.read_bytes())

    def test_missing_asset_returns_fastapi_json_404(self):
        status, headers, body = _http_get(f"{self.base_url}/assets/does-not-exist.css")
        self.assertEqual(status, 404)
        self.assertIn("application/json", headers.get("content-type", ""))
        self.assertEqual(json.loads(body), {"detail": "Not Found"})

    def test_health_endpoint_unchanged(self):
        status, headers, body = _http_get(f"{self.base_url}/health")
        self.assertEqual(status, 200)
        self.assertIn("application/json", headers.get("content-type", ""))
        self.assertEqual(json.loads(body), {"status": "healthy", "project": "VISION AI"})

    def test_assets_and_home_serve_from_different_working_directory(self):
        port = _free_port()
        base_url = f"http://127.0.0.1:{port}"
        env = os.environ.copy()
        env["PYTHONPATH"] = str(PROJECT_ROOT) + (
            os.pathsep + env["PYTHONPATH"] if env.get("PYTHONPATH") else ""
        )

        with tempfile.TemporaryDirectory() as tmp_dir:
            proc = subprocess.Popen(
                [
                    sys.executable,
                    "-m",
                    "uvicorn",
                    "main:app",
                    "--host",
                    "127.0.0.1",
                    "--port",
                    str(port),
                    "--log-level",
                    "warning",
                ],
                cwd=tmp_dir,
                env=env,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
            )
            try:
                deadline = time.time() + 30
                while True:
                    try:
                        status, _, _ = _http_get(f"{base_url}/health")
                        if status == 200:
                            break
                    except Exception:
                        pass
                    if time.time() > deadline:
                        self.fail("Server did not start from alternate working directory.")
                    time.sleep(0.2)

                status, _, body = _http_get(f"{base_url}/")
                self.assertEqual(status, 200)
                self.assertIn(b"/assets/css/style.css", body)

                status, headers, body = _http_get(f"{base_url}/assets/css/style.css")
                self.assertEqual(status, 200)
                self.assertIn("text/css", headers.get("content-type", ""))
                self.assertEqual(body, CSS_PATH.read_bytes())

                status, headers, body = _http_get(f"{base_url}/assets/js/main.js")
                self.assertEqual(status, 200)
                self.assertIn("javascript", headers.get("content-type", ""))
                self.assertEqual(body, JS_PATH.read_bytes())
            finally:
                proc.terminate()
                try:
                    proc.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    proc.kill()
                    proc.wait(timeout=5)
                if proc.stdout is not None:
                    proc.stdout.close()
                if proc.stderr is not None:
                    proc.stderr.close()


if __name__ == "__main__":
    unittest.main()

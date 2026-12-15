import json
import logging
import os
import signal
import socket
import subprocess
from contextlib import closing, contextmanager, suppress
from http.server import BaseHTTPRequestHandler
from pathlib import Path
from socketserver import UnixStreamServer
from tempfile import TemporaryDirectory
from time import monotonic, sleep
from urllib.parse import parse_qs, urlencode, urlsplit
from urllib.request import urlopen

from websocket import create_connection


ORIGIN = "https://ozon.by"
COMPOSER_PATH = "/api/composer-api.bx/page/json/v2"
CHROMIUM = os.environ.get("OZON_CHROMIUM_BINARY", "chromium")
BROWSER_SOCKET = Path(__file__).with_name("browser.sock")


@contextmanager
def browser(url):
    with TemporaryDirectory(prefix="ozon-chromium-", ignore_cleanup_errors=True) as profile:
        with socket.socket() as listener:
            listener.bind(("127.0.0.1", 0))
            port = listener.getsockname()[1]
        with subprocess.Popen(
            [
                "xvfb-run", "-a", CHROMIUM, "--disable-setuid-sandbox",
                "--no-first-run", "--no-default-browser-check",
                f"--remote-debugging-port={port}", f"--user-data-dir={profile}", url,
            ],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            start_new_session=True,
        ) as process:
            try:
                yield process, port
            finally:
                if process.poll() is None:
                    try:
                        process.wait(timeout=2)
                    except subprocess.TimeoutExpired:
                        os.killpg(process.pid, signal.SIGTERM)
                        try:
                            process.wait(timeout=2)
                        except subprocess.TimeoutExpired:
                            os.killpg(process.pid, signal.SIGKILL)


def ozon_tab(process, port, deadline):
    while monotonic() < deadline and process.poll() is None:
        try:
            with urlopen(f"http://127.0.0.1:{port}/json/list", timeout=1) as response:
                tabs = json.load(response)
            for tab in tabs:
                if tab["type"] == "page" and urlsplit(tab["url"]).hostname in {"ozon.by", "www.ozon.by"}:
                    return tab["webSocketDebuggerUrl"]
        except OSError:
            pass
        sleep(0.2)
    if process.returncode is not None:
        raise RuntimeError(f"Chromium exited before opening Ozon (status {process.returncode})")
    raise TimeoutError("Chromium did not open the Ozon storefront")


def evaluate(debugger, expression, request_id):
    debugger.send(json.dumps({
        "id": request_id,
        "method": "Runtime.evaluate",
        "params": {"expression": expression, "returnByValue": True, "awaitPromise": True},
    }))
    reply = json.loads(debugger.recv())
    return reply.get("result", {}).get("result", {}).get("value")


def fetch_widgets(query):
    search_path = "/search/?" + urlencode({"text": query})
    composer_path = COMPOSER_PATH + "?" + urlencode({"url": search_path})
    fetch = """
        (async () => {
            const response = await fetch(%s, {
                headers: {Accept: 'application/json', 'x-o3-app-name': 'dweb_client'},
                signal: AbortSignal.timeout(6000),
            });
            if (!response.ok) return {status: response.status};
            const {widgetStates} = await response.json();
            if (!widgetStates) return {status: response.status};
            return {status: response.status, widgetStates: Object.fromEntries(
                Object.entries(widgetStates).filter(([name]) => name.startsWith('tileGrid'))
            )};
        })()
    """ % json.dumps(composer_path)
    with browser(ORIGIN + search_path) as (process, port):
        deadline = monotonic() + 16
        tab = ozon_tab(process, port, deadline)
        with closing(create_connection(tab, timeout=7, suppress_origin=True)) as debugger:
            try:
                while monotonic() < deadline:
                    ready = evaluate(debugger, """
                        ['https://ozon.by', 'https://www.ozon.by'].includes(location.origin)
                        && document.readyState !== 'loading'
                        && !!document.querySelector('[data-widget]')
                    """, 1)
                    if ready:
                        result = evaluate(debugger, fetch, 2)
                        if not result or "widgetStates" not in result:
                            status = result["status"] if result else "unavailable"
                            raise RuntimeError(f"Ozon Composer did not return widgets (HTTP {status})")
                        return {"widgetStates": result["widgetStates"]}
                    sleep(0.25)
            finally:
                with suppress(OSError):
                    debugger.send('{"id":3,"method":"Browser.close"}')
    raise TimeoutError("Ozon storefront did not finish loading")


class SearchHandler(BaseHTTPRequestHandler):
    def address_string(self):
        return "backend"

    def do_GET(self):
        path = urlsplit(self.path)
        query = parse_qs(path.query).get("query", [""])[0].strip()
        if path.path != "/search":
            self.send_error(404)
            return
        if not query:
            self.send_error(400)
            return

        try:
            payload = json.dumps(fetch_widgets(query)).encode()
        except Exception:
            logging.exception("Ozon search failed")
            self.send_error(502, "Ozon Composer is unavailable")
            return
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)


if __name__ == "__main__":
    if BROWSER_SOCKET.is_socket():
        with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as existing:
            try:
                existing.connect(str(BROWSER_SOCKET))
            except ConnectionRefusedError:
                BROWSER_SOCKET.unlink()
            else:
                raise SystemExit("Ozon browser service is already running")
    os.umask(0o077)
    with UnixStreamServer(str(BROWSER_SOCKET), SearchHandler) as server:
        try:
            server.serve_forever()
        finally:
            BROWSER_SOCKET.unlink(missing_ok=True)

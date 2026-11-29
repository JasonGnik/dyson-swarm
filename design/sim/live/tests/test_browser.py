from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import subprocess
import threading
import sys


def replay(*options):
    tests = Path(__file__).resolve().parent

    class Quiet(SimpleHTTPRequestHandler):
        def log_message(self, *args):
            pass

    handler = partial(Quiet, directory=tests.parents[3])
    with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            address = f"http://127.0.0.1:{server.server_port}/web/sim/"
            subprocess.run(["node", str(tests / "browser.cjs"), address, *options],
                           check=True, timeout=300)
        finally:
            server.shutdown()
            thread.join()


def test_chromium():
    replay()


if __name__ == "__main__":
    replay("--capture", *sys.argv[1:])

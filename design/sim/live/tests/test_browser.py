from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import subprocess
import sys
import threading

import pytest


def replay(script, *options):
    tests=Path(__file__).resolve().parent
    class Quiet(SimpleHTTPRequestHandler):
        def log_message(self,*args):
            pass
    with ThreadingHTTPServer(("127.0.0.1",0),partial(Quiet,directory=tests.parents[3])) as server:
        thread=threading.Thread(target=server.serve_forever,daemon=True)
        thread.start()
        try:
            address=f"http://127.0.0.1:{server.server_port}/web/sim/"
            subprocess.run(["node",str(tests/script),address,*options],check=True,timeout=180)
        finally:
            server.shutdown()
            thread.join()

@pytest.mark.parametrize("script", ["browser.cjs", "visual.cjs"])
def test_chromium(script):
    replay(script)


if __name__ == "__main__":
    option = next((key for key in ("--benchmark", "--capture-v2") if key in sys.argv), "--capture")
    replay("visual.cjs", option)

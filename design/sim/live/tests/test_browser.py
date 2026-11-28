from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import subprocess
import threading


def test_chromium():
    tests=Path(__file__).resolve().parent
    class Quiet(SimpleHTTPRequestHandler):
        def log_message(self,*args):
            pass
    with ThreadingHTTPServer(("127.0.0.1",0),partial(Quiet,directory=tests.parents[3])) as server:
        thread=threading.Thread(target=server.serve_forever,daemon=True)
        thread.start()
        try:
            address=f"http://127.0.0.1:{server.server_port}/web/sim/"
            subprocess.run(["node",str(tests/"browser.cjs"),address],check=True,timeout=180)
        finally:
            server.shutdown()
            thread.join()

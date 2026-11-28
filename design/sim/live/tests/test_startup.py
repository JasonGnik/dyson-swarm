"""Cold clone and isolated faults, served exactly like the public exhibit."""
from contextlib import contextmanager
from pathlib import Path
import re
import subprocess
import tempfile

import pytest


TESTS = Path(__file__).resolve().parent
ROOT = TESTS.parents[3]


@contextmanager
def serve(directory):
    with subprocess.Popen(
        ["python3", "-u", "-m", "http.server", "0", "--bind", "127.0.0.1"],
        cwd=directory, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True,
    ) as server:
        try:
            line = server.stdout.readline()
            match = re.search(r"port (\d+)", line)
            assert match, f"Could not start http.server: {line}"
            yield f"http://localhost:{match[1]}/web/sim/"
        finally:
            server.terminate()


def replay(url, *cases):
    subprocess.run(["node", str(TESTS / "startup.cjs"), url, *cases],
                   check=True, timeout=180)


def test_fresh_head():
    with tempfile.TemporaryDirectory(dir="/tmp") as temp:
        clone = Path(temp) / "fresh"
        subprocess.run(["git", "clone", "--quiet", str(ROOT), str(clone)], check=True)
        head = ["git", "rev-parse", "HEAD"]
        assert subprocess.check_output(head, cwd=ROOT) == subprocess.check_output(head, cwd=clone)
        with serve(clone) as url:
            replay(url, "clean")


@pytest.fixture(scope="module")
def exhibit():
    with serve(ROOT) as url:
        yield url


@pytest.mark.parametrize("scenario", ["stale", "delay", "late", "model", "worker", "draw", "webgl1"])
def test_startup_fault(exhibit, scenario):
    replay(exhibit, scenario)

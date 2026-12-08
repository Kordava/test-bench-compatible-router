"""Verify test-bench-compatible-router through its installed CLI."""
import json
import subprocess
import tempfile
import unittest
from pathlib import Path
import select
from urllib.error import HTTPError
from urllib.request import urlopen


def command(*args, expected=0, input=None, cwd=None):
    """Run the installed command and require the expected exit status."""
    result = subprocess.run(["test-bench-compatible-router", *args], input=input, text=True, cwd=cwd,
                            capture_output=True, timeout=12)
    if result.returncode != expected:
        raise AssertionError(f"status {result.returncode}: {result.stderr}")
    return result


class CommandTests(unittest.TestCase):
    """Exercise the external command and its resulting state."""


    def test_compatibility_freshness_and_load(self):
        """Submit different firmware requests through the installed API."""
        path = Path(__file__).resolve().parents[1] / "examples/benches.json"
        request = json.loads(path.read_text())
        with subprocess.Popen(["test-bench-compatible-router", "--port", "0"],
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True) as server:
            try:
                ready, _, _ = select.select([server.stdout], [], [], 5)
                self.assertTrue(ready)
                endpoint = server.stdout.readline().strip()
                self.assertTrue(endpoint.startswith("http://127.0.0.1:"))
                with urlopen(endpoint, json.dumps(request).encode(), timeout=3) as reply:
                    self.assertEqual(reply.status, 200)
                    self.assertEqual(json.load(reply), {"bench": "ready", "score": 10,
                                                       "eligible_scores": {"busy": 27, "ready": 10}})
                for changes, error in (({"version": "v3"}, "no compatible firmware"),
                                       ({"now": 260}, "no fresh compatible report")):
                    with self.assertRaises(HTTPError) as caught:
                        urlopen(endpoint, json.dumps(request | changes).encode(), timeout=3)
                    with caught.exception as reply:
                        self.assertEqual(reply.code, 409)
                        self.assertEqual(json.load(reply), {"error": error})
            finally:
                server.terminate()
                server.wait(timeout=4)


if __name__ == "__main__":
    unittest.main()

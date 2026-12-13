"""Integration checks using an isolated database. Run python -m unittest discover -s tests."""
import os
import subprocess
import sys
import tempfile
import time
import socket
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
import json

ROOT = Path(__file__).resolve().parents[1]

class WorkspaceTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.database = str(Path(temp.name) / "test.sqlite3")
        self.start_api()

    def start_api(self):
        with socket.socket() as sock:
            sock.bind(("127.0.0.1", 0))
            port = sock.getsockname()[1]
        self.base = f"http://127.0.0.1:{port}"
        self.process = subprocess.Popen(
            [sys.executable, "-m", "uvicorn", "app:app", "--port", str(port), "--log-level", "warning"],
            cwd=ROOT, env={**os.environ, "STILL_WAITING_DB": self.database})
        self.addCleanup(self.stop_api)
        for _ in range(100):
            try:
                with urlopen(self.base + "/", timeout=1):
                    return
            except URLError:
                time.sleep(.1)
        self.fail("Server did not start")

    def stop_api(self):
        if self.process.poll() is None:
            self.process.terminate()
            self.process.wait(timeout=10)

    def request(self, path, payload=None):
        request = Request(self.base + path)
        if payload is not None:
            request = Request(self.base+path, data=json.dumps(payload).encode(),
                              method="PUT", headers={"Content-Type":"application/json"})
        try:
            with urlopen(request, timeout=10) as result:
                return result.status, json.load(result)
        except HTTPError as err:
            return err.code, json.load(err)

    def test_snapshot(self):
        _, workspace = self.request("/api/workspace")
        self.assertEqual(len(workspace["daily"]), 168)
        self.assertEqual(len(workspace["queue"]), 17)
        self.assertEqual(sum(r["open_at_end"] for r in workspace["daily"] if r["day"]=="2026-11-29"), 24)
        self.assertEqual(self.request("/api/tickets/99999")[0], 404)

    def test_plan_race_and_restart(self):
        path = "/api/tickets/1119/plan"
        payload = {"owner":"Maya Shah", "note":"Check the payment reference before replying.", "revision":0}
        self.assertEqual(self.request(path, {**payload, "note":"   "})[0], 422)
        with ThreadPoolExecutor(max_workers=2) as pool:
            results = list(pool.map(lambda _: self.request(path,payload)[0], range(2)))
        self.assertEqual(sorted(results), [200,409])
        self.stop_api()
        self.start_api()
        _, ticket = self.request("/api/tickets/1119")
        self.assertEqual(ticket["plan"]["note"],payload["note"])
        self.assertEqual(len(ticket["activity"]),1)
        self.assertEqual(self.request(path,{**payload,"owner":"Ishan Rao","revision":1})[1]["plan"]["revision"],2)

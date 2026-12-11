import json
import queue
import tempfile
import threading
import unittest
from pathlib import Path
from unittest.mock import patch

from website_downloader import app as web
from website_downloader.capture import CaptureOptions, capture_site
from test_downloader import FakeAdapter, FakeValidator


class CaptureProgressTests(unittest.TestCase):
    def test_pipeline_logs_before_browser_returns_and_before_validation(self):
        messages = []
        options = CaptureOptions("https://example.com", max_states=0)

        class Adapter(FakeAdapter):
            def capture(self, *args):
                self_test.assertTrue(any("Capturando página" in line for line in messages))
                return super().capture(*args)

        class Validator(FakeValidator):
            def validate(self, *args):
                self_test.assertTrue(any("Validando" in line for line in messages))
                return super().validate(*args)

        self_test = self
        with tempfile.TemporaryDirectory() as tmp:
            result = capture_site(options, sites_dir=Path(tmp) / "sites",
                                  adapter=Adapter(options), validator=Validator(),
                                  log_callback=messages.append)
            self.assertIsNotNone(result.output_dir)
            self.assertTrue(any("Preparando arquivos offline" in line for line in messages))
            self.assertTrue(any("Salvo em:" in line for line in messages))

    def test_worker_exposes_logs_and_progress_before_completion(self):
        entered, release, finished = threading.Event(), threading.Event(), threading.Event()
        web.download_results.clear()
        web.message_queues.clear()

        def capture(options, log_callback, **kwargs):
            try:
                log_callback("Aguardando imagem de referência")
                entered.set()
                release.wait(10)
                raise RuntimeError("fim controlado do teste")
            finally:
                finished.set()

        client = web.app.test_client()
        with patch.object(web, "capture_with_options", side_effect=capture), patch("builtins.print"):
            response = client.post("/start-download", json={"url": "https://example.com"})
            session = response.json["session_id"]
            try:
                self.assertTrue(entered.wait(3))
                status = client.get("/status/" + session).json
                self.assertEqual(status["status"], "processing")
                self.assertEqual(status["stage"], "Aguardando imagem de referência")
                self.assertGreaterEqual(status["elapsed_seconds"], 0)
                stream = client.get("/stream/" + session, buffered=False)
                try:
                    chunks = iter(stream.response)
                    self.assertIn(b"event: progress", next(chunks))
                    self.assertIn("Download iniciado", next(chunks).decode())
                    self.assertIn("Aguardando imagem", next(chunks).decode())
                    self.assertEqual(client.get("/status/" + session).json["status"], "processing")
                finally:
                    stream.close()
            finally:
                release.set()
                self.assertTrue(finished.wait(3))
        # Wait for the actual worker bookkeeping, not merely its capture callback.
        for worker in threading.enumerate():
            if worker.name.startswith("capture-" + session):
                worker.join(3)
        self.assertEqual(client.get("/status/" + session).json["status"], "error")

    def test_heartbeat_does_not_claim_new_browser_activity(self):
        session = "heartbeat-test"
        web.message_queues[session] = queue.Queue()
        web.download_results[session] = {
            "status": "processing", "started_at": 100, "last_activity_at": 110,
            "stage": "Aguardando recurso", "options": {"timeout_seconds": 600}}
        client = web.app.test_client()
        now = [155]
        with patch.object(web.time, "time", side_effect=lambda: now[0]), patch.object(
                web.message_queues[session], "get", side_effect=queue.Empty):
            response = client.get("/stream/" + session, buffered=False)
            try:
                chunks = iter(response.response)
                first = next(chunks).decode()
                payload = json.loads(first.split("data: ", 1)[1])
                self.assertEqual(payload["elapsed_seconds"], 55)
                self.assertEqual(payload["last_activity_seconds"], 45)
                now[0] = 160
                heartbeat = json.loads(next(chunks).decode().split("data: ", 1)[1])
                self.assertEqual(heartbeat["elapsed_seconds"], 60)
                self.assertEqual(heartbeat["last_activity_seconds"], 50)
                self.assertEqual(web.download_results[session]["last_activity_at"], 110)
            finally:
                response.close()
        web.download_results.pop(session)
        web.message_queues.pop(session)

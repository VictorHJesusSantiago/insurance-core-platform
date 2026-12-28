"""HTTP adapter checks for loopback host enforcement, headers, auth, and replay."""

from __future__ import annotations

import http.client
import io
import json
import tempfile
import threading
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from insurance_core.main import main
from insurance_core.server import LocalServer
from tests.support import ApplicationCase


class ServerHttpTests(ApplicationCase, unittest.TestCase):
    def setUp(self) -> None:
        super().setUp()
        (self.static / "index.html").write_text("<!doctype html><h1>Local console</h1>", encoding="utf-8")
        self.http = LocalServer("127.0.0.1", 0, self.app)
        self.port = self.http.server_address[1]
        self.thread = threading.Thread(target=self.http.serve_forever, daemon=True)
        self.thread.start()

    def tearDown(self) -> None:
        self.http.shutdown()
        self.http.server_close()
        self.thread.join(timeout=2)
        super().tearDown()

    def send(self, path: str, token: str | None = None, method: str = "GET",
             body: dict | None = None, key: str | None = None):
        headers = {}
        payload = None
        if token:
            headers["Authorization"] = f"Bearer {token}"
        if body is not None:
            payload = json.dumps(body).encode("utf-8")
            headers["Content-Type"] = "application/json"
            headers["Content-Length"] = str(len(payload))
        if key:
            headers["Idempotency-Key"] = key
        request = Request(f"http://127.0.0.1:{self.port}{path}", data=payload,
                          headers=headers, method=method)
        try:
            response = urlopen(request, timeout=3)
        except HTTPError as error:
            response = error
        return response.status, response.headers, response.read()

    def test_console_and_health_are_local_and_send_security_headers(self) -> None:
        status, headers, content = self.send("/")
        self.assertEqual(status, 200)
        self.assertIn(b"Local console", content)
        self.assertEqual(headers.get("X-Content-Type-Options"), "nosniff")
        self.assertEqual(headers.get("X-Frame-Options"), "DENY")
        self.assertIn("frame-ancestors 'none'", headers.get("Content-Security-Policy", ""))
        self.assertEqual(headers.get("Cache-Control"), "no-store")
        self.assertIsNone(headers.get("Access-Control-Allow-Origin"))
        health_status, _, health_body = self.send("/health")
        self.assertEqual(health_status, 200)
        self.assertEqual(json.loads(health_body)["mode"], "local-simulator")

    def test_api_requires_bearer_token_and_returns_structured_errors(self) -> None:
        status, _, body = self.send("/api/products")
        self.assertEqual(status, 401)
        error = json.loads(body)
        self.assertEqual(error["error"], "authentication_required")
        self.assertTrue(error["request_id"])
        status, _, body = self.send("/api/products", token="operator-demo")
        self.assertEqual(status, 200)
        product_list = json.loads(body)
        self.assertEqual(product_list[0]["id"], "home-basic")

    def test_http_mutation_replay_returns_original_response_and_one_audit_event(self) -> None:
        key = "http-quote-replay-0001"
        first_status, first_headers, first_body = self.send(
            "/api/proposals/prop_demo_draft/quote", token="operator-demo", method="POST", body={}, key=key
        )
        self.assertEqual(first_status, 201)
        first_quote = json.loads(first_body)
        self.assertNotEqual(first_headers.get("Idempotent-Replay"), "true")
        second_status, second_headers, second_body = self.send(
            "/api/proposals/prop_demo_draft/quote", token="operator-demo", method="POST", body={}, key=key
        )
        self.assertEqual(second_status, 201)
        self.assertEqual(second_headers.get("Idempotent-Replay"), "true")
        self.assertEqual(json.loads(second_body)["id"], first_quote["id"])
        with self.database.read() as connection:
            records = connection.execute(
                "SELECT COUNT(*) FROM quotes WHERE proposal_id='prop_demo_draft'"
            ).fetchone()[0]
            audit_records = connection.execute(
                "SELECT COUNT(*) FROM audit_events WHERE action='quote.created'"
            ).fetchone()[0]
        self.assertEqual(records, 1)
        self.assertEqual(audit_records, 1)

    def test_host_header_rejects_non_loopback_names(self) -> None:
        connection = http.client.HTTPConnection("127.0.0.1", self.port, timeout=3)
        connection.request("GET", "/api/products", headers={
            "Host": "attacker.invalid", "Authorization": "Bearer operator-demo"
        })
        response = connection.getresponse()
        body = json.loads(response.read())
        connection.close()
        self.assertEqual(response.status, 400)
        self.assertEqual(body["error"], "invalid_host")

    def test_wrong_content_type_and_oversized_request_are_rejected(self) -> None:
        connection = http.client.HTTPConnection("127.0.0.1", self.port, timeout=3)
        connection.request("POST", "/api/proposals/prop_demo_draft/quote", body="{}", headers={
            "Host": f"127.0.0.1:{self.port}", "Authorization": "Bearer operator-demo",
            "Content-Type": "text/plain", "Content-Length": "2", "Idempotency-Key": "wrong-media-key-01",
        })
        media_response = connection.getresponse()
        self.assertEqual(media_response.status, 415)
        media_response.read()
        connection.close()
        body_length = 70 * 1024
        connection = http.client.HTTPConnection("127.0.0.1", self.port, timeout=3)
        connection.request("POST", "/api/proposals", body=b" " * body_length, headers={
            "Host": f"127.0.0.1:{self.port}", "Authorization": "Bearer operator-demo",
            "Content-Type": "application/json", "Content-Length": str(body_length),
            "Idempotency-Key": "oversized-request-key-01",
        })
        large_response = connection.getresponse()
        large_body = json.loads(large_response.read())
        connection.close()
        self.assertEqual(large_response.status, 413)
        self.assertEqual(large_body["error"], "body_too_large")

    def test_cli_check_runs_integrity_without_requiring_a_seed(self) -> None:
        with tempfile.TemporaryDirectory(prefix="insurance-cli-check-") as folder:
            database_path = Path(folder) / "check.sqlite"
            output = io.StringIO()
            with redirect_stdout(output):
                return_code = main(["check", "--db", str(database_path)])
            self.assertEqual(return_code, 0)
            report = json.loads(output.getvalue())
            self.assertTrue(report["ok"])
            self.assertEqual(report["integrity"], ["ok"])
            self.assertEqual(report["journal_mode"].lower(), "wal")
            self.assertEqual(report["table_counts"]["products"], 0)

    def test_cli_diagnostics_reports_local_safety_and_profile_catalog(self) -> None:
        with tempfile.TemporaryDirectory(prefix="insurance-cli-diagnostics-") as folder:
            database_path = Path(folder) / "diagnostics.sqlite"
            output = io.StringIO()
            with redirect_stdout(output):
                return_code = main(["diagnostics", "--db", str(database_path)])
            report = json.loads(output.getvalue())
            self.assertEqual(return_code, 0)
            self.assertTrue(report["database"]["ok"])
            self.assertTrue(report["listener"]["loopback_only"])
            self.assertEqual(report["profile_catalog"]["count"], 969)
            self.assertFalse(report["safety"]["real_payment_transfer"])
            self.assertFalse(report["safety"]["actuarial_advice"])
            self.assertEqual(report["external_services"]["payments"], "simulated")

    def test_cli_rejects_remote_listener_names_and_bad_ports(self) -> None:
        with tempfile.TemporaryDirectory(prefix="insurance-cli-invalid-") as folder:
            database_path = Path(folder) / "unused.sqlite"
            with self.assertRaises(SystemExit) as host_error:
                main(["serve", "--db", str(database_path), "--host", "0.0.0.0"])
            self.assertIn("localhost", str(host_error.exception))
            with self.assertRaises(SystemExit) as port_error:
                main(["serve", "--db", str(database_path), "--port", "70000"])
            self.assertIn("65535", str(port_error.exception))


if __name__ == "__main__":
    unittest.main()

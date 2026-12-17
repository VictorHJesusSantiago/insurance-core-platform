"""Loopback-only HTTP adapter with strict request bounds and safe response headers."""

from __future__ import annotations

import json
import logging
import secrets
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any
from urllib.parse import urlsplit

from .access import authenticate
from .api import OperationsApplication
from .models import DomainError
from .validation import MAX_JSON_BYTES, object_payload

LOGGER = logging.getLogger("insurance_core.http")
MIME_TYPES = {"/": "text/html; charset=utf-8", "/app.js": "text/javascript; charset=utf-8",
              "/styles.css": "text/css; charset=utf-8"}


class LocalServer(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = True

    def __init__(self, host: str, port: int, app: OperationsApplication) -> None:
        self.app = app
        super().__init__((host, port), LocalHandler)


class LocalHandler(BaseHTTPRequestHandler):
    server: LocalServer
    protocol_version = "HTTP/1.1"
    server_version = "InsuranceCoreDemo/0.1"

    def do_GET(self) -> None:
        request_id = secrets.token_hex(8)
        path = urlsplit(self.path).path
        if path in MIME_TYPES:
            self._serve_asset(path)
            return
        if path == "/health":
            self._send_json(200, {"status": "ok", "mode": "local-simulator", "request_id": request_id})
            return
        self._dispatch("GET", request_id)

    def do_POST(self) -> None:
        self._dispatch("POST", secrets.token_hex(8))

    def do_PATCH(self) -> None:
        self._dispatch("PATCH", secrets.token_hex(8))

    def do_PUT(self) -> None:
        self._dispatch("PUT", secrets.token_hex(8))

    def do_DELETE(self) -> None:
        self._send_json(405, {"error": "method_not_allowed", "message": "Deletion is not supported.",
                              "request_id": secrets.token_hex(8)})

    def _dispatch(self, method: str, request_id: str) -> None:
        try:
            self._check_host()
            principal = authenticate(self.headers.get("Authorization"))
            payload = self._read_body()
            path = urlsplit(self.path).path.rstrip("/") or "/"
            if method in {"POST", "PATCH", "PUT"}:
                status, result, replayed = self.server.app.mutate(
                    principal,
                    path,
                    self.headers.get("Idempotency-Key"),
                    payload,
                    lambda connection: self.server.app.handle(method, self.path, principal, payload, connection),
                )
                self._send_json(status, result, {"Idempotent-Replay": "true"} if replayed else {})
                LOGGER.info("request_id=%s actor=%s role=%s method=%s path=%s status=%s replay=%s",
                            request_id, principal.subject, principal.role, method, path, status, replayed)
            else:
                status, result = self.server.app.handle(method, self.path, principal, payload)
                self._send_json(status, result)
                LOGGER.info("request_id=%s actor=%s role=%s method=%s path=%s status=%s",
                            request_id, principal.subject, principal.role, method, path, status)
        except DomainError as error:
            self.close_connection = True
            self._send_json(error.status, {"error": error.code, "message": error.message, "request_id": request_id})
            LOGGER.info("request_id=%s method=%s path=%s status=%s code=%s",
                        request_id, method, urlsplit(self.path).path, error.status, error.code)
        except (json.JSONDecodeError, UnicodeDecodeError):
            self.close_connection = True
            self._send_json(400, {"error": "invalid_json", "message": "Request body is not valid UTF-8 JSON.",
                                  "request_id": request_id})
        except Exception:
            self.close_connection = True
            LOGGER.exception("request_id=%s method=%s path=%s", request_id, method, urlsplit(self.path).path)
            self._send_json(500, {"error": "internal_error", "message": "Request could not be completed.",
                                  "request_id": request_id})

    def _read_body(self) -> dict[str, Any]:
        raw_length = self.headers.get("Content-Length", "0")
        try:
            length = int(raw_length)
        except ValueError as exc:
            raise DomainError("Content-Length is invalid.", 400, "invalid_length") from exc
        if length < 0 or length > MAX_JSON_BYTES:
            raise DomainError(f"Request body must be at most {MAX_JSON_BYTES} bytes.", 413, "body_too_large")
        if length == 0:
            return {}
        content_type = self.headers.get("Content-Type", "").split(";", 1)[0].strip().lower()
        if content_type != "application/json":
            raise DomainError("Mutations must use application/json.", 415, "unsupported_media")
        raw = self.rfile.read(length)
        return object_payload(json.loads(raw.decode("utf-8")))

    def _check_host(self) -> None:
        raw_host = self.headers.get("Host", "")
        host = urlsplit("http://" + raw_host).hostname
        if host not in {"127.0.0.1", "localhost"}:
            raise DomainError("This demonstration server only accepts loopback Host headers.", 400,
                              "invalid_host")

    def _serve_asset(self, route: str) -> None:
        app = self.server.app
        filename = "index.html" if route == "/" else route.lstrip("/")
        target = (app.static_root / filename).resolve()
        if target.parent != app.static_root.resolve() or not target.is_file():
            self._send_json(404, {"error": "not_found", "message": "Resource was not found."})
            return
        content = target.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", MIME_TYPES[route])
        self.send_header("Content-Length", str(len(content)))
        self._security_headers()
        self.end_headers()
        self.wfile.write(content)

    def _send_json(self, status: int, payload: Any, extra: dict[str, str] | None = None) -> None:
        content = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(content)))
        if self.close_connection:
            self.send_header("Connection", "close")
        self._security_headers()
        for key, value in (extra or {}).items():
            self.send_header(key, value)
        self.end_headers()
        self.wfile.write(content)

    def _security_headers(self) -> None:
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Security-Policy",
                         "default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; "
                         "connect-src 'self'; base-uri 'none'; frame-ancestors 'none'; form-action 'self'")
        self.send_header("X-Frame-Options", "DENY")

    def log_message(self, format_string: str, *args: Any) -> None:
        LOGGER.debug("http method=%s status=%s", self.command, args[1] if len(args) > 1 else "unknown")


def serve(host: str, port: int, app: OperationsApplication) -> None:
    if host not in {"127.0.0.1", "localhost"}:
        raise ValueError("The demo server can bind only to localhost or 127.0.0.1.")
    server = LocalServer(host, port, app)
    LOGGER.info("Insurance Core local simulator listening at http://%s:%s", host, port)
    try:
        server.serve_forever(poll_interval=0.25)
    except KeyboardInterrupt:
        LOGGER.info("Server shutdown requested")
    finally:
        server.server_close()

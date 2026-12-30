import json
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

import pytest
from anthropic import RateLimitError

from bank_agent.graph import MAX_RETRIES, build_chat_model

MODEL = "anthropic:claude-haiku-5-5"


@pytest.fixture
def api(monkeypatch):
    """A fake Anthropic API that returns 429 `failures` times, then succeeds."""

    class Handler(BaseHTTPRequestHandler):
        failures = 0
        calls = 0

        def do_POST(self):
            self.rfile.read(int(self.headers["content-length"]))
            Handler.calls += 1
            limited = Handler.calls <= Handler.failures
            body = json.dumps(
                {
                    "type": "error",
                    "error": {"type": "rate_limit_error", "message": "slow down"},
                }
                if limited
                else {
                    "id": "msg_1",
                    "type": "message",
                    "role": "assistant",
                    "model": "claude-haiku-5-5",
                    "content": [{"type": "text", "text": "ok"}],
                    "stop_reason": "end_turn",
                    "stop_sequence": None,
                    "usage": {"input_tokens": 1, "output_tokens": 1},
                }
            ).encode()
            self.send_response(429 if limited else 200)
            if limited:
                self.send_header("retry-after-ms", "10")
            self.send_header("content-type", "application/json")
            self.send_header("content-length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *args):
            pass

    server = HTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test")
    monkeypatch.setenv(
        "ANTHROPIC_BASE_URL", f"http://127.0.0.1:{server.server_port}"
    )
    yield Handler
    server.shutdown()
    server.server_close()


def test_rate_limited_call_recovers(api):
    api.failures = MAX_RETRIES
    assert build_chat_model([], MODEL).invoke("hi").content == "ok"
    assert api.calls == MAX_RETRIES + 1


def test_gives_up_after_max_retries(api):
    api.failures = MAX_RETRIES + 5
    with pytest.raises(RateLimitError):
        build_chat_model([], MODEL).invoke("hi")
    assert api.calls == MAX_RETRIES + 1

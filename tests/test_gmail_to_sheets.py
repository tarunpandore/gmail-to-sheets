import base64
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import email_parser
import state_manager


def _b64(text: str) -> str:
    return base64.urlsafe_b64encode(text.encode("utf-8")).decode("ascii")


def test_parse_email_single_part():
    msg = {
        "payload": {
            "headers": [
                {"name": "From", "value": "alice@example.com"},
                {"name": "Subject", "value": "Invoice #42"},
                {"name": "Date", "value": "Mon, 1 Dec 2026 10:00:00 +0000"},
            ],
            "body": {"data": _b64("  Hello from single part  ")},
        }
    }
    parsed = email_parser.parse_email(msg)
    assert parsed == {
        "from": "alice@example.com",
        "subject": "Invoice #42",
        "date": "Mon, 1 Dec 2026 10:00:00 +0000",
        "content": "Hello from single part",
    }


def test_parse_email_multipart_prefers_plain_text():
    msg = {
        "payload": {
            "headers": [
                {"name": "from", "value": "bob@example.com"},
                {"name": "subject", "value": "Multipart Test"},
            ],
            "parts": [
                {"mimeType": "text/html", "body": {"data": _b64("<p>HTML</p>")}},
                {"mimeType": "text/plain", "body": {"data": _b64("Plain body")}},
            ],
        }
    }
    parsed = email_parser.parse_email(msg)
    assert parsed["from"] == "bob@example.com"
    assert parsed["subject"] == "Multipart Test"
    assert parsed["date"] == ""
    assert parsed["content"] == "Plain body"


def test_state_manager_roundtrip(tmp_path, monkeypatch):
    state_file = tmp_path / "processed_ids.txt"
    monkeypatch.setattr(state_manager, "STATE_FILE", str(state_file))

    assert state_manager.load_processed_ids() == set()

    state_manager.save_processed_id("msg-001")
    state_manager.save_processed_id("msg-002")
    state_file.write_text(state_file.read_text() + "\n", encoding="utf-8")

    assert state_manager.load_processed_ids() == {"msg-001", "msg-002"}

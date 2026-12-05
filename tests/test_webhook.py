import hashlib
import hmac
import json
import time

from mgram_sdk import parse_event, verify_signature


def sign(secret, ts, body):
    return "sha256=" + hmac.new(secret.encode(), ts.encode() + b"." + body, hashlib.sha256).hexdigest()


def test_signature_ok_and_tampered():
    body = json.dumps({"event": "task.completed", "user_id": 5, "skip": True, "timestamp": 1,
                       "task": {"id": 3, "type": "channel", "title": "t", "status": "completed", "payout": "paid"}}).encode()
    ts = str(int(time.time()))
    s = sign("sec", ts, body)
    assert verify_signature("sec", ts, body, s)
    assert not verify_signature("sec", ts, body + b" ", s)
    assert not verify_signature("other", ts, body, s)
    assert not verify_signature("sec", "1000", body, sign("sec", "1000", body))  # too old
    ev = parse_event(body)
    assert ev.completed and ev.skip and ev.task.id == 3 and ev.task.done

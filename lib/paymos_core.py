"""Pure-Python Paymos webhook verification and snippet helpers (zero external deps)."""

from __future__ import annotations

import hashlib
import hmac
import re
import time

HEX64_RE = re.compile(r"^[0-9a-fA-F]{64}$")


def sign_webhook(raw_body: str, secret: str, timestamp: int | None = None) -> str:
    """Create a Paymos X-Webhook-Signature header (`t=<unix>,v1=<hex>`)."""
    ts = int(time.time()) if timestamp is None else int(timestamp)
    payload = f"{ts}.{raw_body}".encode("utf-8")
    digest = hmac.new(secret.encode("utf-8"), payload, hashlib.sha256).hexdigest()
    return f"t={ts},v1={digest}"


def verify_webhook(
    raw_body: str,
    signature_header: str,
    secret: str,
    tolerance_seconds: int = 300,
    now: int | None = None,
) -> bool:
    """Verify a Paymos X-Webhook-Signature header with dual-v1 secret rotation."""
    clean_secret = (secret or "").strip()
    clean_header = (signature_header or "").strip()
    if not clean_secret or not clean_header:
        return False

    ts = None
    sigs: list[str] = []
    for part in clean_header.split(","):
        if "=" not in part:
            continue
        k, v = part.split("=", 1)
        k = k.strip()
        v = v.strip()
        if k == "t" and v.isdigit():
            ts = int(v)
        elif k == "v1" and HEX64_RE.match(v):
            sigs.append(v.lower())

    if ts is None or not sigs:
        return False

    current = int(time.time()) if now is None else int(now)
    if tolerance_seconds > 0 and abs(current - ts) > tolerance_seconds:
        return False

    expected = hmac.new(
        clean_secret.encode("utf-8"),
        f"{ts}.{raw_body}".encode("utf-8"),
        hashlib.sha256,
    ).hexdigest()
    return any(hmac.compare_digest(expected, cand) for cand in sigs)

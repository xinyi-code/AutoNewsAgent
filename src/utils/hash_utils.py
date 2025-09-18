from __future__ import annotations

import hashlib


def hash_text_to_hex(text: str) -> str:
    normalized = (text or "").strip().encode("utf-8")
    return hashlib.sha256(normalized).hexdigest()

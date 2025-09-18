from __future__ import annotations

import os
import json
from typing import Dict, List
from datetime import datetime
from dateutil import tz


DEFAULT_STATE_PATH = os.getenv("STATE_PATH", os.path.join("data", "state.json"))


def _ensure_dir_exists(path: str) -> None:
    directory = os.path.dirname(path)
    if directory and not os.path.exists(directory):
        os.makedirs(directory, exist_ok=True)


def _load_raw(path: str = DEFAULT_STATE_PATH) -> Dict:
    if not os.path.exists(path):
        return {"seen_urls_by_date": {}, "published_fingerprints_by_date": {}}
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {"seen_urls_by_date": {}, "published_fingerprints_by_date": {}}


def _save_raw(state: Dict, path: str = DEFAULT_STATE_PATH) -> None:
    _ensure_dir_exists(path)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False, indent=2)


def today_str() -> str:
    now = datetime.now(tz=tz.tzlocal())
    return now.strftime("%Y-%m-%d")


def get_seen_urls(date_str: str | None = None, path: str = DEFAULT_STATE_PATH) -> List[str]:
    date_key = date_str or today_str()
    state = _load_raw(path)
    return state.get("seen_urls_by_date", {}).get(date_key, [])


def mark_seen_urls(urls: List[str], date_str: str | None = None, path: str = DEFAULT_STATE_PATH) -> None:
    if not urls:
        return
    date_key = date_str or today_str()
    state = _load_raw(path)
    seen_map = state.setdefault("seen_urls_by_date", {})
    existing = set(seen_map.get(date_key, []))
    for u in urls:
        existing.add(u)
    seen_map[date_key] = list(existing)
    # _save_raw(state, path)


def is_published_fingerprint(fp_hex: str, date_str: str | None = None, path: str = DEFAULT_STATE_PATH) -> bool:
    if not fp_hex:
        return False
    date_key = date_str or today_str()
    state = _load_raw(path)
    fps = state.get("published_fingerprints_by_date", {}).get(date_key, [])
    return fp_hex in set(fps)


def mark_published_fingerprint(fp_hex: str, date_str: str | None = None, path: str = DEFAULT_STATE_PATH) -> None:
    if not fp_hex:
        return
    date_key = date_str or today_str()
    state = _load_raw(path)
    pub_map = state.setdefault("published_fingerprints_by_date", {})
    fps = set(pub_map.get(date_key, []))
    fps.add(fp_hex)
    pub_map[date_key] = list(fps)
    _save_raw(state, path)

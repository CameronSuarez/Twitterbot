import json
from pathlib import Path

STATE_FILE = Path(__file__).parent.parent / ".state.json"

def _read() -> dict:
    if STATE_FILE.exists():
        try:
            return json.loads(STATE_FILE.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {}

def _write(d: dict):
    STATE_FILE.write_text(json.dumps(d, indent=2), encoding="utf-8")

def get_last_mention_id() -> str | None:
    return _read().get("last_mention_id")

def set_last_mention_id(tweet_id: str):
    d = _read()
    d["last_mention_id"] = tweet_id
    _write(d)
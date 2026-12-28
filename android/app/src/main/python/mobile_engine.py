"""Android JSON adapter for the shared MechFEM numerical bridge."""
import json
import os

os.environ["OPENBLAS_NUM_THREADS"] = "1"
from mechfem._bridge import Engine, OFFLINE_ACTIONS

_engine = Engine()
_ALLOWED = OFFLINE_ACTIONS

def respond(raw):
    if not isinstance(raw, str) or len(raw) > 6_000_000:
        return '{"error":"invalid"}'
    try:
        payload = json.loads(raw)
        if not isinstance(payload, dict) or payload.get("action") not in _ALLOWED:
            return '{"error":"invalid"}'
        return _engine.respond(raw)
    except (ValueError, TypeError):
        return '{"error":"invalid"}'

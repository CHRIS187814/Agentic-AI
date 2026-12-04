"""Shared helpers: every function passes data on as a JSON string.

Semantic Kernel functions exchange simple values (strings), so each step
returns a JSON "payload" and the next step parses it:

    {"stage": "cleaned", "records": [ {...}, {...} ], "meta": { ... }}
"""
import json
from typing import Any, Dict, List, Optional


def pack(stage: str, records: List[Dict[str, Any]], meta: Optional[Dict[str, Any]] = None) -> str:
    return json.dumps({"stage": stage, "records": records, "meta": meta or {}}, default=str)


def unpack(payload: str) -> Dict[str, Any]:
    """Parse and validate a payload produced by a previous step."""
    if not isinstance(payload, str) or not payload.strip():
        raise ValueError("Input is empty. Expected the JSON output of the previous step.")
    try:
        obj = json.loads(payload)
    except json.JSONDecodeError as exc:
        raise ValueError(f"Input is not valid JSON: {exc}") from exc
    if not isinstance(obj, dict) or not isinstance(obj.get("records"), list):
        raise ValueError("Input must be a JSON object containing a 'records' list.")
    if not obj["records"]:
        raise ValueError("Input contains no records.")
    obj.setdefault("meta", {})
    return obj

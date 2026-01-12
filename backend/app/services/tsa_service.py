import json
from pathlib import Path
from functools import lru_cache

class TsaApiError(Exception):
    """Raised when TSA data cannot be retrieved (mock or real)."""
    pass

MOCK_DATA_PATH = Path(__file__).resolve().parents[1] / "mock_data" / "tsa_wait_times.json"


@lru_cache(maxsize=1)
def _load_mock_data() -> dict:
    """
    Loads mock TSA data from disk ONCE per process.
    During Flask debug reloads, the process restarts, so it reloads naturally.
    """
    try:
        raw = MOCK_DATA_PATH.read_text(encoding="utf-8")
        return json.loads(raw)
    except FileNotFoundError as e:
        raise TsaApiError(f"Mock data file not found at {MOCK_DATA_PATH}") from e
    except json.JSONDecodeError as e:
        raise TsaApiError("Mock data file contains invalid JSON") from e


def _parse_wait_range(wait_minutes_range: str) -> tuple[int, int]:
    """
    Converts "15-30" -> (15, 30).
    """
    try:
        left, right = wait_minutes_range.split("-", 1)
        return int(left.strip()), int(right.strip())
    except Exception as e:
        raise TsaApiError(f"Invalid wait_minutes_range: '{wait_minutes_range}'") from e


def _summarize_checkpoints(checkpoints: list[dict]) -> dict:
    """
    Returns min/max summary for overall, standard, precheck.
    """
    overall_ranges: list[tuple[int, int]] = []
    standard_ranges: list[tuple[int, int]] = []
    precheck_ranges: list[tuple[int, int]] = []

    for cp in checkpoints:
        r = _parse_wait_range(cp.get("wait_minutes_range", ""))
        overall_ranges.append(r)

        line_type = (cp.get("line_type") or "").lower()
        if line_type == "standard":
            standard_ranges.append(r)
        elif line_type == "precheck":
            precheck_ranges.append(r)

    def combine(ranges: list[tuple[int, int]]) -> dict | None:
        if not ranges:
            return None
        mins = [mn for mn, _ in ranges]
        maxs = [mx for _, mx in ranges]
        return {"min": min(mins), "max": max(maxs)}

    return {
        "overall": combine(overall_ranges),
        "standard": combine(standard_ranges),
        "precheck": combine(precheck_ranges),
    }


def fetch_confirmed_wait_times(airport_code: str) -> dict:
    """
    Mock-backed: returns the raw airport object from the mock dataset.
    """
    airport_code = airport_code.strip().upper()
    if not airport_code:
        raise TsaApiError("Airport code is required")

    all_data = _load_mock_data()
    airport_data = all_data.get(airport_code)

    if not airport_data:
        raise TsaApiError(f"No mock data found for airport '{airport_code}'")

    return airport_data


def fetch_normalized_wait_times(airport_code: str) -> dict:
    """
    Returns normalized output with a summary.
    """
    airport_data = fetch_confirmed_wait_times(airport_code)

    checkpoints = airport_data.get("checkpoints", [])
    if not isinstance(checkpoints, list):
        raise TsaApiError("Mock data 'checkpoints' must be a list")

    summary = _summarize_checkpoints(checkpoints)

    return {
        "airport": airport_data.get("airport"),
        "updated_at": airport_data.get("updated_at"),
        "summary": summary,
        "checkpoints": checkpoints,
    }

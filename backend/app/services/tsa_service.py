import json
from pathlib import Path

class TsaApiError(Exception):
    """Raised when TSA data cannot be retrieved (mock or real)."""
    pass

# Path to: backend/app/mock_data/tsa_wait_times.json
MOCK_DATA_PATH = Path(__file__).resolve().parents[1] / "mock_data" / "tsa_wait_times.json"


def fetch_confirmed_wait_times(airport_code: str) -> dict:
    """
    Mock implementation: reads from a local JSON file and returns the airport's data.
    Later, you can swap the internals to call the real TSA API without changing routes.
    """
    airport_code = airport_code.strip().upper()
    if not airport_code:
        raise TsaApiError("Airport code is required")

    try:
        raw = MOCK_DATA_PATH.read_text(encoding="utf-8")
        all_data = json.loads(raw)
    except FileNotFoundError as e:
        raise TsaApiError(f"Mock data file not found at {MOCK_DATA_PATH}") from e
    except json.JSONDecodeError as e:
        raise TsaApiError("Mock data file contains invalid JSON") from e

    airport_data = all_data.get(airport_code)
    if not airport_data:
        raise TsaApiError(f"No mock data found for airport '{airport_code}'")

    return airport_data

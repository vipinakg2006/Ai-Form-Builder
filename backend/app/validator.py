from typing import Dict, Any


REQUIRED_KEYS = [
    "title",
    "type",
    "display",
    "components"
]


def validate_formio_schema(data: Dict[str, Any]) -> bool:
    if not isinstance(data, dict):
        return False

    for key in REQUIRED_KEYS:
        if key not in data:
            return False

    if data["type"] != "form":
        return False

    if not isinstance(data["components"], list):
        return False

    return True
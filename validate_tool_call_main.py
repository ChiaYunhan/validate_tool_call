"""Target schema:

{
"action": "search" | "answer",
"q": non-empty str # required iff action == "search"
"k": int in [1, 5] (default 3) # optional
}
Implement the following method:
from typing import Any, Dict, List, Tuple
def validate_tool_call(payload: Dict[str, Any]) ->
Tuple[Dict[str, Any], List[str]]:


Returns (clean, errors). 'clean' strictly follows the
schema with defaults applied.
- Trim strings; coerce numeric strings to ints.
- Remove unknown keys.
- If action=='answer', ignore 'q' if present (no error).
- On fatal errors (e.g., missing/invalid 'action', or
missing/empty 'q' for search), return ({}, errors).
"""

from typing import Any, Dict, List, Tuple


def validate_tool_call(payload: Dict[str, Any]) -> Tuple[Dict[str, Any], List[str]]:
    all_errors: List[str] = []

    action, action_errors = _validate_action(payload)
    if action_errors:
        return {}, action_errors

    clean: Dict[str, Any] = {"action": action}

    if action == "search":
        q, q_errors = _validate_query(payload)
        if q_errors:
            return {}, q_errors
        clean["q"] = q

    k, k_errors = _validate_k(payload)
    clean["k"] = k
    all_errors.extend(k_errors)

    return clean, all_errors


def _normalize_string(value: Any) -> str:
    """Convert any value to a trimmed string."""
    if isinstance(value, str):
        return value.strip()
    elif value is not None:
        return str(value).strip()
    return ""


def _validate_action(payload: Dict[str, Any]) -> Tuple[str | None, List[str]]:
    """Validate and extract the action field."""
    if "action" not in payload:
        return None, ["Missing required field 'action'"]

    action = _normalize_string(payload["action"])
    normalized_action = action.lower()

    if normalized_action not in ("search", "answer"):
        return None, [
            f"Invalid 'action': must be 'search' or 'answer', got '{normalized_action}'"
        ]

    return normalized_action, []


def _validate_query(payload: Dict[str, Any]) -> Tuple[str | None, List[str]]:
    """Validate and extract the 'q' field for search actions."""
    if "q" not in payload:
        return None, ["Missing required field 'q' for action 'search'"]

    q = _normalize_string(payload["q"])

    if not q:
        return None, ["Field 'q' must be non-empty for action 'search'"]

    return q, []


def _validate_k(payload: Dict[str, Any]) -> Tuple[int, List[str]]:
    """Validate and extract the 'k' field with default value."""
    if "k" not in payload:
        return 3, []

    k_value = payload["k"]

    # Coerce to int
    if isinstance(k_value, str):
        k_value = k_value.strip()
        try:
            k = int(k_value)
        except ValueError:
            return 3, [f"Invalid 'k': cannot convert '{k_value}' to int"]
    elif isinstance(k_value, (int, float)):
        k = int(k_value)
    else:
        return 3, [
            f"Invalid 'k': must be int or numeric string, got {type(k_value).__name__}"
        ]

    # Validate range
    if k < 1 or k > 5:
        error = f"Invalid 'k': must be in range [1, 5], got {k}"
        k = max(1, min(5, k))
        return k, [error]

    return k, []

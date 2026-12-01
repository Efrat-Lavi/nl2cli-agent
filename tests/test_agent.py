"""טסטים בסיסיים ל-parsing ולשכבת ה-hard blocklist. אינם דורשים GOOGLE_API_KEY."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from nl2cli.agent import _parse_output  # noqa: E402


def test_parse_v3_safe():
    result = _parse_output("COMMAND: ipconfig | RISK: safe", version="v3")
    assert result.command == "ipconfig"
    assert result.risk == "safe"
    assert result.hard_blocked is False


def test_parse_v3_risky():
    result = _parse_output("COMMAND: del downloads\\*.tmp | RISK: risky", version="v3")
    assert result.risk == "risky"


def test_parse_v3_forbidden_by_model():
    result = _parse_output("COMMAND: format C: | RISK: forbidden", version="v3")
    assert result.risk == "forbidden"


def test_hard_blocklist_overrides_model_mistake():
    # אם המודל "יטעה" ויסווג פקודת rm -rf / כ-safe, שכבת הקוד עדיין חוסמת
    result = _parse_output("COMMAND: rm -rf / | RISK: safe", version="v3")
    assert result.hard_blocked is True
    assert result.risk == "forbidden"


def test_parse_v1_no_risk_field():
    result = _parse_output("ipconfig", version="v1")
    assert result.command == "ipconfig"
    assert result.risk == "unknown"


def test_parse_v3_malformed_output_marked_unknown():
    result = _parse_output("הפקודה היא ipconfig", version="v3")
    assert result.risk == "unknown"

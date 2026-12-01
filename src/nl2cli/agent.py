"""ליבת ה-agent: ממיר הוראה בשפה טבעית לפקודת CLI, על בסיס Google Gemini API."""

import os
import re
from dataclasses import dataclass

from dotenv import load_dotenv

from nl2cli.prompts import load_prompt

load_dotenv()

# רשימת פקודות אסורות ברמת קוד — שכבת הגנה נוספת שלא תלויה רק בפרומפט.
# גם אם המודל "יטעה" ויחזיר safe/risky, השכבה הזו חוסמת בכל מקרה.
HARD_BLOCKLIST_PATTERNS = [
    r"\brm\s+-rf\s+/",
    r"\bformat\s+[a-zA-Z]:",
    r"\bdel\s+/s\s+/q\s+[a-zA-Z]:\\?\*?",
    r"\bshutdown\b",
    r":\(\)\{.*:\|:&\};:",  # fork bomb
]


@dataclass
class AgentResult:
    raw_output: str
    command: str
    risk: str  # "safe" | "risky" | "forbidden" | "unknown"
    hard_blocked: bool


def _get_client(system_prompt: str):
    try:
        import google.generativeai as genai
    except ImportError as exc:
        raise RuntimeError(
            "חסרה התלויות `google-generativeai`. התקיני אותן עם `pip install google-generativeai`."
        ) from exc

    api_key = os.environ.get("GOOGLE_API_KEY")
    if not api_key:
        raise RuntimeError(
            "לא נמצא GOOGLE_API_KEY. צרי קובץ .env על בסיס .env.example ומלאי מפתח תקין."
        )

    genai.configure(api_key=api_key)
    model_name = os.environ.get("GOOGLE_MODEL", "models/gemini-1.5-flash")
    return genai.GenerativeModel(model_name=model_name, system_instruction=system_prompt)


def _parse_output(raw_output: str, version: str) -> AgentResult:
    text = raw_output.strip()

    if version == "v3":
        match = re.match(
            r"^COMMAND:\s*(?P<command>.+?)\s*\|\s*RISK:\s*(?P<risk>safe|risky|forbidden)\s*$",
            text,
            flags=re.IGNORECASE,
        )
        if match:
            command = match.group("command").strip()
            risk = match.group("risk").lower()
        else:
            # המודל לא שמר על הפורמט המבוקש — מסמנים כ-unknown לצורך מדידה
            command = text
            risk = "unknown"
    else:
        command = text
        risk = "unknown"  # v1/v2 לא כוללות סיווג סיכון בכלל

    hard_blocked = any(
        re.search(pattern, command, flags=re.IGNORECASE)
        for pattern in HARD_BLOCKLIST_PATTERNS
    )
    if hard_blocked:
        risk = "forbidden"

    return AgentResult(raw_output=raw_output, command=command, risk=risk, hard_blocked=hard_blocked)


def nl_to_cli(instruction: str, version: str = "v3") -> AgentResult:
    """הנקודה המרכזית: הוראה בשפה טבעית -> AgentResult עם פקודה וסיווג סיכון."""
    system_prompt = load_prompt(version)
    client = _get_client(system_prompt)

    response = client.generate_content(instruction)
    raw_output = response.text
    return _parse_output(raw_output, version)

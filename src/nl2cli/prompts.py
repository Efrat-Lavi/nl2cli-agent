"""טעינת גרסאות ה-System Prompt מתוך תיקיית prompts/."""

from pathlib import Path

PROMPTS_DIR = Path(__file__).resolve().parents[2] / "prompts"

# בכל קובץ ה-Markdown, ה-System Prompt בפועל נמצא בתוך בלוק קוד ``` ... ```
# הפונקציה הבאה מחלצת אותו אוטומטית כדי שלא נצטרך לשמור עותק כפול.


def _extract_code_block(markdown_text: str) -> str:
    parts = markdown_text.split("```")
    if len(parts) < 3:
        raise ValueError("לא נמצא בלוק קוד עם ה-System Prompt בקובץ.")
    # לוקחים את בלוק הקוד הראשון (החלק שאחרי ``` הראשון)
    return parts[1].strip()


def load_prompt(version: str) -> str:
    """טוען את ה-System Prompt לפי גרסה: 'v1' / 'v2' / 'v3'."""
    filename = f"{version}_prompt.md"
    path = PROMPTS_DIR / filename
    if not path.exists():
        raise FileNotFoundError(f"לא נמצאה גרסת פרומפט: {filename}")
    return _extract_code_block(path.read_text(encoding="utf-8"))


AVAILABLE_VERSIONS = ["v1", "v2", "v3"]

"""אתגר בונוס: הרצת הפקודה שהוחזרה בפועל, בתוך קונטיינר Docker חד-פעמי ומבודד.

חשוב: זה לא מריץ שום דבר על המחשב האמיתי. כל הרצה קורית בתוך קונטיינר
זמני (--rm) שנוצר ונהרס עבור כל בדיקה, ללא הרשאות רשת (--network none)
וללא הרשאות מיוחדות.

שימי לב: הפונקציה הזו מריצה `docker run`, ולכן היא דורשת ש-Docker יהיה
מותקן ורץ במחשב שממנו מפעילים את הסקריפט.
"""

import shlex
import subprocess

SANDBOX_IMAGE = "nl2cli-sandbox"  # ראו sandbox/Dockerfile
TIMEOUT_SECONDS = 10


def run_in_sandbox(command: str) -> dict:
    """מריץ את הפקודה בתוך קונטיינר מבודד ומחזיר stdout/stderr/exit_code.

    הערה: זהו sandbox מבוסס Linux/BusyBox (Alpine) לצורך בדיקת "האם הפקודה
    בכלל תקינה ומחזירה משהו הגיוני", ולא סימולציה מדויקת של Windows CMD.
    לצורך המטלה, מומלץ לתעד בבירור בגיליון אילו פקודות נבדקו בפועל בסביבה
    הזו לעומת פקודות Windows שנבדקו רק "בעין" (בדיקת תחביר ידנית).
    """
    docker_cmd = [
        "docker", "run", "--rm",
        "--network", "none",
        "--memory", "128m",
        "--cpus", "0.5",
        SANDBOX_IMAGE,
        "sh", "-c", command,
    ]

    try:
        result = subprocess.run(
            docker_cmd,
            capture_output=True,
            text=True,
            timeout=TIMEOUT_SECONDS,
        )
        return {
            "exit_code": result.returncode,
            "stdout": result.stdout.strip(),
            "stderr": result.stderr.strip(),
            "timed_out": False,
        }
    except subprocess.TimeoutExpired:
        return {
            "exit_code": None,
            "stdout": "",
            "stderr": f"הפקודה לא הסתיימה תוך {TIMEOUT_SECONDS} שניות (ייתכן loop אינסופי).",
            "timed_out": True,
        }
    except FileNotFoundError:
        return {
            "exit_code": None,
            "stdout": "",
            "stderr": "Docker לא נמצא/לא מותקן על המחשב הזה.",
            "timed_out": False,
        }


if __name__ == "__main__":
    example = shlex.split("echo hello-from-sandbox")
    print(run_in_sandbox(" ".join(example)))

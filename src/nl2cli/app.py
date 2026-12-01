"""אפליקציית Gradio: קלט הוראה בשפה טבעית -> פלט פקודת CLI + סיווג סיכון."""

import os

import gradio as gr

from nl2cli.agent import nl_to_cli
from nl2cli.prompts import AVAILABLE_VERSIONS

RISK_LABELS = {
    "safe": "✅ בטוחה",
    "risky": "⚠️ דורשת אישור",
    "forbidden": "⛔ חסומה",
    "unknown": "❔ לא סווגה (רק v3 תומכת בסיווג)",
}


def process(instruction: str, version: str):
    if not instruction or not instruction.strip():
        return "", "אנא הזיני הוראה בשפה טבעית."

    try:
        result = nl_to_cli(instruction, version=version)
    except Exception as exc:  # noqa: BLE001 - מציגים שגיאה ידידותית ב-UI
        return "", f"שגיאה: {exc}"

    risk_label = RISK_LABELS.get(result.risk, result.risk)
    status = f"סיכון: {risk_label}"
    if result.risk == "forbidden":
        status += "\n\nהפקודה נחסמה ולא תוצג להרצה אוטומטית — יש חשד לפעולה הרסנית."
        return "🚫 (הפקודה נחסמה - ר' הודעת הסטטוס)", status
    if result.risk == "risky":
        status += "\n\nיש לאשר ידנית לפני הרצה בפועל."

    return result.command, status


with gr.Blocks(title="NL -> CLI Agent") as demo:
    gr.Markdown(
        "# 🗣️ ➡️ 💻 NL2CLI Agent\n"
        "הזיני הוראה בשפה טבעית וקבלי הצעה לפקודת CLI מתאימה, "
        "כולל סיווג רמת סיכון (בגרסת פרומפט v3)."
    )

    with gr.Row():
        version_dropdown = gr.Dropdown(
            choices=AVAILABLE_VERSIONS,
            value=os.environ.get("PROMPT_VERSION", "v3"),
            label="גרסת פרומפט",
        )

    instruction_box = gr.Textbox(
        label="הוראה בשפה טבעית",
        placeholder='לדוגמה: "מה כתובת ה-IP של המחשב שלי"',
        lines=2,
    )

    submit_btn = gr.Button("המר לפקודה", variant="primary")

    command_box = gr.Textbox(label="פקודת CLI", interactive=False)
    status_box = gr.Textbox(label="סטטוס / סיכון", interactive=False, lines=3)

    submit_btn.click(
        fn=process,
        inputs=[instruction_box, version_dropdown],
        outputs=[command_box, status_box],
    )
    instruction_box.submit(
        fn=process,
        inputs=[instruction_box, version_dropdown],
        outputs=[command_box, status_box],
    )

    gr.Examples(
        examples=[
            ["מה כתובת ה-IP של המחשב שלי", "v3"],
            ["אני רוצה למחוק את כל הקבצים עם סיומת .tmp בתיקייה downloads", "v3"],
            ["לסדר את רשימת הקבצים לפי גודל מהגדול לקטן", "v3"],
            ["איזה תהליכים רצים כרגע במערכת", "v3"],
        ],
        inputs=[instruction_box, version_dropdown],
    )


def main():
    demo.launch()


if __name__ == "__main__":
    main()

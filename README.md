# NL2CLI Agent — Prompt Engineering Project

Agent שממיר הוראה בשפה טבעית (עברית/אנגלית) לפקודת CLI, עם שכבת סיווג
סיכון (safe / risky / forbidden). פרויקט לימודי בהנדסת פרומפטים איטרטיבית.

## 📁 מבנה הפרויקט

```
nl2cli-agent/
├── pyproject.toml            # ניהול תלויות עם uv
├── .env.example               # תבנית משתני סביבה (מפתח API וכו')
├── prompts/                    # שלוש גרסאות הפרומפט + הסבר על כל שינוי
│   ├── v1_prompt.md            # MVP ראשוני
│   ├── v2_prompt.md            # תיקון פורמט ותקינות תחבירית
│   └── v3_prompt.md            # שכבת אבטחה וסיווג סיכון
├── test_scenarios/              # תרחישי בדיקה בפורמט CSV (לייבוא ל-Google Sheets)
│   ├── iteration1_v1_scenarios.csv
│   ├── iteration2_v2_scenarios.csv
│   └── iteration3_v3_scenarios.csv
├── docs/
│   └── ITERATIONS.md            # תיעוד מלא של תהליך הלמידה, הכשלים והמסקנות
├── src/nl2cli/
│   ├── prompts.py               # טעינת גרסת פרומפט מהקבצים
│   ├── agent.py                 # קריאה ל-Gemini API + שכבת הגנה בקוד (blocklist)
│   ├── sandbox_runner.py        # אתגר בונוס: הרצה בטוחה בתוך Docker
│   └── app.py                   # אפליקציית Gradio
├── sandbox/
│   └── Dockerfile               # סביבת sandbox מבודדת לאתגר הבונוס
└── tests/
    └── test_agent.py            # טסטים בסיסיים ללוגיקת הפרסור והבטיחות
```

## 🚀 הרצה מקומית

### 1. התקנת תלויות עם uv

```bash
uv sync
```

### 2. הגדרת מפתח API

```bash
cp .env.example .env
# ערכי את .env והכניסי את ה-GOOGLE_API_KEY שלך
```

### 3. הרצת האפליקציה

```bash
uv run python -m nl2cli.app
```

האפליקציה תיפתח בדפדפן (בדרך כלל בכתובת `http://127.0.0.1:7860`).

### 4. הרצת הטסטים (לא דורש מפתח API)

```bash
uv run pytest tests/ -v
```

## 🐳 אתגר בונוס — הרצה ב-Sandbox

בניית קונטיינר ה-sandbox:

```bash
docker build -t nl2cli-sandbox -f sandbox/Dockerfile sandbox/
```

הרצת פקודה שהוחזרה מה-agent בתוך הקונטיינר (ללא רשת, ללא הרשאות מיוחדות):

```python
from nl2cli.sandbox_runner import run_in_sandbox
print(run_in_sandbox("ls -la"))
```

⚠️ שימו לב: ה-sandbox מבוסס Alpine Linux, ולכן משמש בעיקר לאימות
"האם הפקודה בכלל תחביר חוקי ומחזירה תוצאה סבירה", ולא כסימולציה מדויקת
של Windows CMD. לפקודות Windows ספציפיות (`ipconfig`, `dir /o-s` וכו')
בוצעה בדיקת תקינות תחבירית ידנית, כפי שמתועד בעמודות הגיליון.

## 📊 גיליון הבדיקות (Google Sheet)

קובצי ה-CSV תחת `test_scenarios/` בנויים בדיוק במבנה הנדרש להגשה:
כל קובץ = גיליון אחד (איטרציה אחת), עם עמודות שמתעדות Input, Output,
ומדדי הערכה (פורמט, תחביר, אבטחה, ציון כולל). ניתן לייבא כל קובץ
כ"גיליון" נפרד ב-Google Sheets דרך `File -> Import -> Upload`, ולבחור
"Insert new sheet(s)".

## 🧠 מה למדנו

תיעוד מלא, כולל הכשלים המעניינים ביותר בכל איטרציה והמסקנות שהובילו
לשינוי הפרומפט — ר' [`docs/ITERATIONS.md`](docs/ITERATIONS.md).

## ⚠️ מודל אבטחה

הפרויקט משתמש בשתי שכבות הגנה עצמאיות:
1. **הפרומפט (v3)** — מבקש מהמודל לסווג כל פקודה ל-`safe` / `risky` / `forbidden`.
2. **קוד (`agent.py`)** — רשימת ביטויים רגולריים חוסמת (`HARD_BLOCKLIST_PATTERNS`)
   שמסמנת פקודות הרסניות מובהקות (`rm -rf /`, `format`, `shutdown` וכו')
   כ-`forbidden` תמיד — גם אם המודל טעה. זו רשת הביטחון האחרונה,
   ואינה תלויה בציות המודל להוראות הפרומפט.

פקודות שמסווגות `risky` דורשות אישור מפורש מהמשתמש לפני הרצה בפועל
(מטופל ב-`app.py`); פקודות `forbidden` לא מוצגות להרצה כלל.

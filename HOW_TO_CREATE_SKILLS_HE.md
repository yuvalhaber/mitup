# מדריך יצירת Skills מותאמים אישית ב-Claude

## מה זה Skill?

Skill הוא חבילה שמלמדת את Claude איך לבצע משימות ספציפיות לפי הצרכים שלך או של הארגון. זה יכול להיות פשוט (כמו רשימת הנחיות) או מורכב (עם קוד להרצה).

---

## מבנה הבסיסי של Skill

כל Skill מורכב מ:

```
my-skill/
├── Skill.md          # קובץ ראשי (חובה!)
├── resources/        # תיקייה לקבצי עזר (אופציונלי)
│   └── REFERENCE.md
└── scripts/          # סקריפטים להרצה (אופציונלי)
    └── helper.py
```

---

## צעד אחר צעד - יצירת Skill ראשון

### צעד 1️⃣: בחר משימה ספציפית

בחר משימה חוזרת שתרצה שClaude יעשה טוב יותר. לדוגמא:
- סקירת קוד לפי סטנדרטים שלך
- יצירת מסמכים לפי תבנית מסוימת
- ניתוח נתונים בצורה מסוימת
- כתיבת בדיקות לפי קונבנציות שלך

**הדוגמא שלנו:** Code Review Helper

---

### צעד 2️⃣: צור תיקייה חדשה

```bash
mkdir my-skill-name
cd my-skill-name
```

**שם התיקייה צריך להתאים לשם ה-Skill!**

---

### צעד 3️⃣: צור Skill.md - הקובץ המרכזי

זה הקובץ החשוב ביותר! הוא חייב להתחיל ב-YAML frontmatter:

```markdown
---
name: שם הSkill שלך
description: תיאור קצר מתי להשתמש בSkill (עד 200 תווים)
dependencies: python>=3.8, pandas>=1.5.0
---

# שם הSkill

## Overview (סקירה כללית)
הסבר מפורט מה הSkill עושה ואיך להשתמש בו.

## When to Use (מתי להשתמש)
רשימה ברורה של מצבים שבהם Claude צריך להפעיל את הSkill הזה:
- תרחיש 1
- תרחיש 2
- תרחיש 3

## Instructions (הוראות)
הוראות מפורטות איך לבצע את המשימה:

1. שלב ראשון
2. שלב שני
3. שלב שלישי

## Examples (דוגמאות)
דוגמאות של תוצאות נכונות - עוזר ל-Claude להבין מה מצופה

## Resources (משאבים)
אם יש קבצי עזר נוספים, פרט אותם כאן
```

---

### צעד 4️⃣: הוסף את ה-Metadata (חובה!)

ה-YAML frontmatter חייב לכלול:

**name** (חובה):
```yaml
name: Code Review Helper
```
- שם ידידותי למשתמש
- מקסימום 64 תווים

**description** (חובה):
```yaml
description: Perform thorough code reviews following best practices for security, performance, and code quality
```
- תיאור ברור של מה הSkill עושה
- **זה קריטי!** Claude משתמש בזה כדי להחליט מתי להפעיל את הSkill
- מקסימום 200 תווים

**dependencies** (אופציונלי):
```yaml
dependencies: python>=3.8, pandas>=1.5.0, numpy>=1.20.0
```
- רשימת חבילות שהSkill צריך
- Claude יתקין אותן אוטומטית

---

### צעד 5️⃣: כתוב את תוכן הSkill

החלק הזה בא אחרי ה-frontmatter. כלול:

#### א. סקירה כללית
```markdown
## Overview
This Skill helps conduct comprehensive code reviews by checking for
common issues, security vulnerabilities, and best practices.
```

#### ב. מתי להשתמש - מאוד חשוב!
```markdown
## When to Use
Apply this Skill when:
- Reviewing pull requests
- Analyzing code for security issues
- Checking code quality and best practices
```

#### ג. הוראות מפורטות
```markdown
## Review Checklist

### 1. Security Review
- [ ] No hardcoded credentials
- [ ] Input validation on all user inputs
- [ ] SQL injection prevention

### 2. Code Quality
- [ ] Functions are small and focused
- [ ] Variable names are descriptive
```

#### ד. דוגמאות - מאוד מומלץ!
```markdown
## Example Review

**Summary:** Brief overview of the changes

**Security Issues:**
🔴 Line 45: API key is hardcoded - move to environment variable

**Major Issues:**
🟡 Line 89: Database query vulnerable to injection
```

---

### צעד 6️⃣: הוסף קבצי עזר (אופציונלי)

אם יש לך יותר מדי מידע לקובץ אחד:

```bash
mkdir resources
```

צור קבצים נוספים:
- `REFERENCE.md` - מידע נוסף שClaude יכול לגשת אליו בעת הצורך
- `EXAMPLES.md` - דוגמאות נוספות
- `GUIDELINES.md` - הנחיות מפורטות

**חשוב:** קישור אליהם ב-Skill.md!

```markdown
## Resources
For detailed security guidelines, see SECURITY.md in the resources folder.
```

---

### צעד 7️⃣: הוסף סקריפטים (אופציונלי - מתקדם)

אם אתה רוצה שClaude יריץ קוד:

```python
# security_scanner.py
def scan_file(file_path: str):
    """Scan a file for security issues"""
    # הקוד שלך כאן
    pass
```

שפות נתמכות:
- Python (עם pandas, numpy, matplotlib וכו')
- JavaScript/Node.js
- כלים לעריכת קבצים
- כלי ויזואליזציה

---

### צעד 8️⃣: ארוז ל-ZIP

**מבנה נכון:** התיקייה בשורש ה-ZIP

```bash
zip -r my-skill.zip my-skill/
```

זה ייצור:
```
my-skill.zip
└── my-skill/
    ├── Skill.md
    ├── resources/
    └── scripts/
```

**❌ מבנה שגוי:**
```
my-skill.zip
├── Skill.md        # הקבצים ישירות בשורש
├── resources/
└── scripts/
```

---

## בדיקת הSkill

### לפני העלאה:

1. ✅ וודא שה-Skill.md מתחיל ב-YAML frontmatter נכון
2. ✅ בדוק שה-description מדויק ומשקף מתי להשתמש
3. ✅ ודא שכל הקבצים המוזכרים קיימים במיקומים הנכונים
4. ✅ נסה לחשוב על פרומפטים שצריכים להפעיל את הSkill

### אחרי העלאה ל-Claude:

1. הפעל את הSkill ב-Settings > Capabilities
2. נסה כמה פרומפטים שונים שאמורים להפעיל אותו
3. בדוק את ה-"thinking" של Claude כדי לראות שהוא טוען את הSkill
4. אם Claude לא משתמש בזה כשצריך - שפר את ה-description

---

## שיטות עבודה מומלצות (Best Practices)

### 1. התמקד במשימה אחת
❌ **רע:** Skill שעושה הכל - כותב קוד, עורך בדיקות, כותב דוקס
✅ **טוב:** Skill נפרד לכל משימה

### 2. כתוב description ברור
זה מה שקובע מתי Claude ישתמש בSkill!

❌ **רע:**
```yaml
description: Helps with code
```

✅ **טוב:**
```yaml
description: Perform code reviews checking for security, performance, and best practices when reviewing PRs
```

### 3. התחל פשוט
לא צריך מיד להוסיף סקריפטים מורכבים:
1. התחל עם Markdown בסיסי
2. הוסף דוגמאות
3. בדוק שזה עובד
4. רק אז הוסף סקריפטים אם צריך

### 4. השתמש בדוגמאות
דוגמאות עוזרות ל-Claude להבין מה הציפייה:

```markdown
## Example Output

Input: Review this function
Output:
**Security Issues:**
🔴 Line 12: SQL injection risk
🔴 Line 24: Hardcoded API key

**Suggestions:**
- Use parameterized queries
- Move secrets to environment variables
```

### 5. בדוק צעד אחר צעד
אל תבנה Skill ענק בבת אחת:
- הוסף חלק
- בדוק
- הוסף עוד
- בדוק שוב

### 6. Skills יכולים לעבוד ביחד
Claude יכול להשתמש במספר Skills במקביל אוטומטית!

לדוגמא:
- Skill אחד לכתיבת קוד לפי הסטנדרטים שלך
- Skill שני לבדיקת אבטחה
- Skill שלישי לכתיבת תיעוד

Claude יפעיל את כולם לפי הצורך!

---

## מבנה דוגמא מלא

```
code-review-helper/
├── Skill.md                  # הקובץ הראשי (חובה)
├── resources/               # קבצי עזר
│   ├── SECURITY.md         # הנחיות אבטחה מפורטות
│   └── EXAMPLES.md         # דוגמאות נוספות
└── security_scanner.py     # סקריפט להרצה (אופציונלי)
```

---

## שאלות נפוצות

### ❓ כמה גדול צריך להיות Skill?
**תשובה:** מספיק גדול כדי לתת הוראות ברורות, לא יותר. אם זה יותר מדי - חלק למספר Skills.

### ❓ האם צריך סקריפטים?
**תשובה:** לא! רוב ה-Skills הם פשוט הנחיות ב-Markdown. סקריפטים רק אם באמת צריך.

### ❓ איך אני יודע אם Claude משתמש בSkill שלי?
**תשובה:** בדוק את ה-"thinking" של Claude - תראה שם אם הוא טען את הSkill.

### ❓ מה אם Claude לא משתמש בSkill כשצריך?
**תשובה:** שפר את ה-description - זה מה שקובע מתי Claude מפעיל את הSkill!

### ❓ אפשר ליצור Skill בעברית?
**תשובה:** כן! אפשר לכתוב את כל התוכן בעברית (חוץ מה-YAML frontmatter keys).

---

## אבטחה - חשוב!

⚠️ **שים לב:**
- ❌ אל תכניס מידע רגיש (API keys, סיסמאות) בקוד
- ❌ בדוק Skills שהורדת לפני שמפעילים אותם
- ✅ השתמש ב-environment variables למידע רגיש
- ✅ השתמש ב-MCP connections לגישה לשירותים חיצוניים

---

## משאבים נוספים

- **דוגמאות Skills:** https://github.com/anthropics/skills/tree/main/skills
- **Agent Skills Specification:** https://agentskills.io
- **Claude Docs:** https://docs.anthropic.com/

---

## סיכום - 5 דברים חשובים

1. **Skill.md הוא הכל** - חייב להתחיל ב-YAML frontmatter
2. **description קובע הכל** - זה מה שגורם ל-Claude להפעיל את הSkill
3. **התחל פשוט** - Markdown בסיסי זה מספיק בהתחלה
4. **הוסף דוגמאות** - עוזר ל-Claude להבין מה מצופה
5. **Skills ממוקדים עדיפים** - Skill אחד למשימה אחת

---

**בהצלחה ביצירת ה-Skills שלך! 🚀**

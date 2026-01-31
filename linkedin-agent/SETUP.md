# LinkedIn Auto Posting Agent - מדריך התקנה

## סקירה כללית

סוכן זה מאפשר לך לפרסם פוסטים בלינקדאין באופן אוטומטי באמצעות ה-API הרשמי.

## שלב 1: יצירת אפליקציית LinkedIn

1. היכנס ל-[LinkedIn Developer Portal](https://www.linkedin.com/developers/)
2. לחץ על **Create App**
3. מלא את הפרטים:
   - **App name**: LinkedIn Auto Agent (או שם אחר)
   - **LinkedIn Page**: בחר עמוד חברה (אם אין לך, צור אחד)
   - **App logo**: העלה לוגו
   - **Legal agreement**: סמן את התיבה
4. לחץ **Create app**

## שלב 2: הגדרת ההרשאות

1. בעמוד האפליקציה, עבור ללשונית **Auth**
2. העתק את:
   - **Client ID**
   - **Client Secret**
3. הוסף Redirect URL:
   ```
   http://localhost:8000/callback
   ```
4. עבור ללשונית **Products** והוסף:
   - **Share on LinkedIn**
   - **Sign In with LinkedIn using OpenID Connect**

> **הערה חשובה**: אישור ה-Products עלול לקחת כמה ימים מ-LinkedIn

## שלב 3: התקנה

```bash
cd linkedin-agent

# התקנת תלויות
pip install -r requirements.txt

# יצירת קובץ הגדרות
cp config.example.json config.json
```

## שלב 4: הגדרת config.json

ערוך את `config.json` והכנס את הפרטים:

```json
{
  "linkedin": {
    "client_id": "YOUR_CLIENT_ID_HERE",
    "client_secret": "YOUR_CLIENT_SECRET_HERE",
    "access_token": "",
    "refresh_token": ""
  },
  ...
}
```

## שלב 5: אימות ראשוני

```bash
python agent.py setup
```

זה יפתח דפדפן לאישור הגישה. לאחר האישור, ה-access token יישמר אוטומטית.

---

## שימוש בסוכן

### פרסום פוסט פשוט

```bash
python agent.py post "זהו פוסט לדוגמה בלינקדאין!"
```

### פרסום עם תבנית

```bash
python agent.py post "המיטאפ הבא שלנו יתקיים ב-15 לינואר!" --template event_announcement
```

### פרסום עם תמונה

```bash
python agent.py post "בדקו את התמונה הזו!" --image /path/to/image.jpg
```

### פרסום מקובץ

```bash
python agent.py post --file posts/my_post.txt --template update
```

### תצוגה מקדימה (ללא פרסום)

```bash
python agent.py post "טקסט לבדיקה" --dry-run
```

### בדיקת סטטוס

```bash
python agent.py status
```

---

## תזמון פוסטים

### הוספת פוסט מתוזמן

```bash
python scheduler.py add "הפוסט שלי" --time "2024-01-15T09:00:00"
```

### שימוש בזמן מומלץ

```bash
python scheduler.py add "הפוסט שלי" --time suggest
```

### צפייה בפוסטים מתוזמנים

```bash
python scheduler.py list
```

### ביטול פוסט מתוזמן

```bash
python scheduler.py cancel 1
```

### הפעלת השרת המתזמן

```bash
python scheduler.py run
```

להפעלה ברקע:
```bash
nohup python scheduler.py run &
```

---

## תבניות זמינות

| תבנית | תיאור |
|--------|--------|
| `event_announcement` | הכרזה על אירוע |
| `update` | עדכון כללי |
| `reminder` | תזכורת |

### הוספת תבנית מותאמת

ערוך את `config.json`:

```json
{
  "templates": {
    "my_template": {
      "prefix": "הטקסט בהתחלה",
      "suffix": "הטקסט בסוף"
    }
  }
}
```

---

## פתרון בעיות

### "Authentication failed"
- ודא שה-Client ID וה-Client Secret נכונים
- בדוק שה-Redirect URL מוגדר נכון בפורטל המפתחים

### "Insufficient permissions"
- ודא שהוספת את ה-Products הנדרשים באפליקציה
- ייתכן שצריך לחכות לאישור מ-LinkedIn

### "Token expired"
- הרץ שוב: `python agent.py setup`

---

## קבצים

```
linkedin-agent/
├── agent.py              # הסוכן הראשי
├── linkedin_client.py    # לקוח ה-API
├── scheduler.py          # מתזמן פוסטים
├── config.json           # הגדרות (לא לעלות ל-Git!)
├── config.example.json   # דוגמה להגדרות
├── requirements.txt      # תלויות Python
├── posts/                # תיקיית פוסטים
│   └── queue.json        # תור הפוסטים המתוזמנים
└── logs/                 # לוגים של פרסומים
```

---

## אבטחה

- **לעולם** אל תעלה את `config.json` ל-Git (הוסף ל-.gitignore)
- ה-access token תקף לכ-60 יום
- אם נחשף ה-secret, צור אפליקציה חדשה מיד

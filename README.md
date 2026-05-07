# Telegram Hybrid Movie\Series Search Bot 🎬

בוט טלגרם מתקדם לחיפוש וניהול סרטים וסדרות, המשלב יכולות UserBot ו-BotAPI לסריקה חכמה של קבוצות וערוצים.

## 🚀 יכולות המערכת
- **חיפוש היברידי:** סריקת הודעות טקסט ומדיה במקביל תוך ביצוע ולידציה על קבצי וידאו סמוכים.
- **ניהול הרשאות:** מערכת אימות משתמשים מבוססת קוד סודי עם מסד נתונים SQLite.
- **מנגנון Logging חכם:** רישום חיפושים ללא תוצאות לשיפור מאגר המידע (`badresult.txt`).
- **ניהול קבוצות דינמי:** הוספת קבוצות חדשות בזמן אמת ללא צורך בעריכת הקוד.
- **התראות מערכת:** עדכון משתמשים על סטטוס המערכת (עלייה/ירידה) באמצעות אסימוני API.

## 🛠 טכנולוגיות
- **Python 3.10+**
- **Telethon:** עבודה מול Telegram MTProto API.
- **SQLite3:** ניהול נתונים מקומי.
- **Asyncio:** עבודה אסינכרונית לביצועים גבוהים.
- **Requests:** התראות חיצוניות דרך Bot API.
- **Containerization:** Docker.

## 📋 הוראות התקנה
1. שכפל את המאגר:
   ```bash
   git clone [https://github.com/etamarh12/telegram-movie-search-bot.git](https://github.com/etamarh12/telegram-movie-search-bot.git)

- **Install dependencies:**
   ```bash
   pip install telethon requests

- **Docker Deployment (Cloud Ready):**
   ```bash
   docker build -t movie-bot .
   docker run -d --name movie-bot movie-bot

- **Configuration:**
   ```bash
   API_ID = 'your_api_id'
   API_HASH = 'your_api_hash'
   BOT_TOKEN = 'your_bot_token'


   
  
### שלב 4: הרצת האפליקציה

1. **הפעלה ראשונית (חובה):**
   לפני הפעלת הבוט המרכזי, יש להריץ את סקריפט step1_discovery כדי להוסיף לפחות קבוצה/ערוץ אחד למאגר החיפוש:
   ```bash
   python main_hybrid.py

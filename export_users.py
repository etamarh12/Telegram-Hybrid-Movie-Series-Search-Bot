import sqlite3
import asyncio
from telethon import TelegramClient
import config

# שימוש בלקוח הבוט לצורך שליפת פרטי המשתמשים
bot_client = TelegramClient('bot_session', config.API_ID, config.API_HASH)


async def export_to_text():
    print("📂 מתחיל תהליך ייצוא רשימת משתמשים...")

    # 1. שליפת הנתונים מה-DB
    try:
        conn = sqlite3.connect('bot_data.db')
        cursor = conn.cursor()
        cursor.execute('SELECT user_id FROM authorized_users')
        rows = cursor.fetchall()
        conn.close()
    except Exception as e:
        print(f"❌ שגיאה בחיבור למסד הנתונים: {e}")
        return

    if not rows:
        print("ℹ️ מסד הנתונים ריק, אין משתמשים לייצוא.")
        return

    await bot_client.start(bot_token=config.BOT_TOKEN)

    lines = []
    print(f"🔍 נמצאו {len(rows)} משתמשים. שולף פרטים מטלגרם...")

    # 2. מעבר על כל ID ושליפת שם
    for row in rows:
        uid = row[0]
        try:
            entity = await bot_client.get_entity(uid)
            name = f"{entity.first_name or ''} {entity.last_name or ''}".strip()
            username = f"@{entity.username}" if entity.username else "ללא יוזרנאם"
            lines.append(f"שם: {name} | יוזר: {username} | ID: {uid}")
            print(f"✅ נוסף: {name}")
        except:
            lines.append(f"ID: {uid} | פרטים: לא ניתן לשלוף (ייתכן והמשתמש חסם את הבוט)")

    # 3. כתיבה לקובץ טקסט
    file_name = "users.txt"
    try:
        with open(file_name, 'w', encoding='utf-8') as f:
            f.write(f"--- רשימת משתמשים רשומים בבוט (נכון ל-2026) ---\n")
            f.write("\n".join(lines))
        print(f"\n✨ הייצוא הסתיים בהצלחה!")
        print(f"📄 הקובץ המעודכן מחכה לך בתיקיית הפרויקט תחת השם: {file_name}")
    except IOError as e:
        print(f"❌ שגיאה בכתיבה לקובץ (אולי הוא פתוח?): {e}")


if __name__ == '__main__':
    asyncio.run(export_to_text())
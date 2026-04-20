import sqlite3
import asyncio
import re
import signal
from telethon import TelegramClient, events, types, Button
import config
import atexit
import requests

user_client = TelegramClient('user_session', config.API_ID, config.API_HASH)
bot_client = TelegramClient('bot_session', config.API_ID, config.API_HASH)

SECRET_CODE = "7777" ## Secret Code to enter bot


def setup_db():
    conn = sqlite3.connect('bot_data.db')
    cursor = conn.cursor()
    cursor.execute('CREATE TABLE IF NOT EXISTS authorized_users (user_id INTEGER PRIMARY KEY)')
    conn.commit()
    conn.close()

    def send_shutdown_message():
        print("😴 שולח הודעת סגירה דרך ה-API...")
        conn = sqlite3.connect('bot_data.db')
        cursor = conn.cursor()
        cursor.execute('SELECT user_id FROM authorized_users')
        users = cursor.fetchall()
        conn.close()

        # שליחה דרך API פשוט של טלגרם (לא תלוי ב-Telethon)
        token = config.BOT_TOKEN

        message = "😴 המערכת לא פעילה כרגע והלכה לישון. נתראה בקרוב! 👋"

        for user in users:
            url = f"https://api.telegram.org/bot{token}/sendMessage?chat_id={user[0]}&text={message}"
            try:
                requests.get(url, timeout=5)
            except:
                pass

    # רושם את הפונקציה שתפעל בכל פעם שהסקריפט נסגר
    atexit.register(send_shutdown_message)

def is_user_authorized(user_id):
    conn = sqlite3.connect('bot_data.db')
    cursor = conn.cursor()
    cursor.execute('SELECT 1 FROM authorized_users WHERE user_id = ?', (user_id,))
    res = cursor.fetchone()
    conn.close()
    return res is not None


def authorize_user(user_id):
    conn = sqlite3.connect('bot_data.db')
    cursor = conn.cursor()
    cursor.execute('INSERT OR IGNORE INTO authorized_users VALUES (?)', (user_id,))
    conn.commit()
    conn.close()


def get_groups():
    ids = []
    try:
        with open('groups.txt', 'r', encoding='utf-8') as f:
            for line in f:
                val = line.strip().split(':')[0].strip()
                if val: ids.append(int(val))
    except:
        pass
    return ids

@bot_client.on(events.NewMessage(pattern='/start'))
async def start(event):
    if is_user_authorized(event.sender_id):
        await event.respond("שלום! המערכת מוכנה לחיפוש סרטים וסדרות.")
    else:
        await event.respond("ברוך הבא! אנא הזן את קוד האימות :")
        print(event.sender_id, "מנסה להרשם")

@bot_client.on(events.NewMessage)
async def handle_messages(event):
    if not event.is_private or event.text.startswith('/'): return
    user_id = event.sender_id
    text = event.text.strip()

    if not is_user_authorized(user_id):
        if text == SECRET_CODE:
            authorize_user(user_id)
            me = await user_client.get_me()
            my_link = f"https://t.me/{me.username}" if me.username else "למנהל המערכת"
            await event.respond(f"✅ נרשמת! שלח הודעת 'היי' למשתמש הזה: {my_link} ואז תוכל לחפש.")

        return

    query = text.lower()
    whitelist = get_groups()
    status_msg = await event.respond(f"🔍 מחפש את '{query}'... ⏳")

    found_results = []
    valid_extensions = ('.mkv', '.mp4', '.mov', '.avi', '.wmv')

    for chat_id in whitelist:
        try:
            # מחפשים הכל (בלי פילטר) כדי לא לפספס כלום
            async for message in user_client.iter_messages(chat_id, search=query, limit=15):

                is_match = False

                # בדיקה 1: האם זה וידאו רגיל של טלגרם?
                if message.video:
                    is_match = True

                # בדיקה 2: האם זה קובץ עם אחת הסיומות שביקשת?
                elif message.document:
                    doc_name = ""
                    # מחלץ את שם הקובץ מהמאפיינים שלו
                    if message.document.attributes:
                        for attr in message.document.attributes:
                            if isinstance(attr, types.DocumentAttributeFilename):
                                doc_name = attr.file_name.lower()

                    if doc_name.endswith(valid_extensions):
                        is_match = True

                # אם זה עבר את אחת הבדיקות - נוסיף לתוצאות
                if is_match:
                    msg_text = getattr(message, 'message', '') or getattr(message, 'caption', '') or "קובץ וידאו"
                    raw_name = str(msg_text).split('\n')[0]
                    clean_name = re.sub(r'[^\w\s\u0590-\u05FF]', '', raw_name)[:45]

                    found_results.append({'name': clean_name, 'chat_id': chat_id, 'msg_id': message.id})

                if len(found_results) >= 10: break
        except:
            pass
        if len(found_results) >= 10: break

    if not found_results:
        # שמירת החיפוש הכושל לקובץ טקסט
        try:
            with open('BadResults.txt', 'a', encoding='utf-8') as f:
                f.write(f"{query}\n")
        except Exception as e:
            print(f"❌ שגיאה בכתיבה לקובץ הלוג: {e}")

        await status_msg.edit(
            f"😞 לא מצאתי תוצאות עבור '{query}'.\n"
            f"💡 **טיפ:** נסה לשנות למילות מפתח אחרות (למשל רק מילה אחת משם הסרט)."
        )
        return

    buttons = []
    for res in found_results:
        callback_data = f"get_{res['chat_id']}_{res['msg_id']}"
        buttons.append([Button.inline(f"🎬 {res['name']}", data=callback_data)])

    await status_msg.delete()
    await event.respond(f"מצאתי {len(found_results)} תוצאות:", buttons=buttons)

@bot_client.on(events.CallbackQuery(data=re.compile(r'^get_')))
async def callback_handler(event):
    parts = event.data.decode('utf-8').split('_')
    chat_id = int(parts[1])
    msg_id = int(parts[2])
    user_id = event.sender_id

    await event.answer("שולח לך את הקובץ... 🚀")

    try:
        receiver = None
        async for dialog in user_client.iter_dialogs():
            if dialog.id == user_id:
                receiver = dialog.entity
                break

        if not receiver:
            receiver = await user_client.get_entity(user_id)

        msg_to_forward = await user_client.get_messages(chat_id, ids=msg_id)
        # שליחת ההודעה
        await user_client.forward_messages(receiver, msg_to_forward)

        # חילוץ שם המשתמש (אם אין שם, נשתמש ב-ID כגיבוי)
        first_name = getattr(receiver, 'first_name', 'ללא שם')
        last_name = getattr(receiver, 'last_name', '') or ''
        full_name = f"{first_name} {last_name}".strip()

        # הדפסה מפורטת לטרמינל
        print(f"✅ סרט/סדרה נשלח בהצלחה!")
        print(f"👤 משתמש: {full_name} (ID: {user_id})")

    except Exception as e:
        print(f"❌ שגיאה סופית בשליחה: {e}")
        me = await user_client.get_me()
        await event.respond(
            f"⚠️ מצטער, משהו עדיין חוסם את השליחה.\n"
            f"אם כבר שלחת לי 'היי' בפרטי (t.me/{me.username}) וזה עדיין לא עובד, "
            f"אנא דבר עם המנהל לפתרון הבעיה. 🛠️"
        )

# --- שליחת הודעה לכל המורשים ---
async def notify_all_users(message_text):
    conn = sqlite3.connect('bot_data.db')
    cursor = conn.cursor()
    cursor.execute('SELECT user_id FROM authorized_users')
    users = cursor.fetchall()
    conn.close()

    for user in users:
        try:
            await bot_client.send_message(user[0], message_text)
        except Exception as e:
            print(f"לא הצלחתי לשלוח הודעה למשתמש {user[0]}: {e}")


async def main():
    setup_db()
    await user_client.start()
    await bot_client.start(bot_token=config.BOT_TOKEN)

    # הודעה על חזרה לפעילות
    print("🚀 המערכת עלתה!")
    await notify_all_users("📢 המערכת חזרה לפעילות! מוזמנים לחפש סרטים וסדרות. 🎬")

    # טיפול בסגירה מסודרת
    async def shutdown():
        print("\n💤 המערכת הולכת לישון... שולח הודעות פרידה...")
        await notify_all_users("😴 המערכת לא פעילה כרגע והלכה לישון. נתראה בקרוב! 👋")
        await user_client.disconnect()
        await bot_client.disconnect()
        asyncio.get_event_loop().stop()

    # הגדרת ה"מאזין" לסגירה
    loop = asyncio.get_event_loop()

    for sig in (signal.SIGINT, signal.SIGTERM):
        try:
            loop.add_signal_handler(sig, lambda: asyncio.create_task(shutdown()))
        except NotImplementedError:
            pass

    try:
        await bot_client.run_until_disconnected()
    except asyncio.CancelledError:
        pass
    except KeyboardInterrupt:
        await shutdown()

if __name__ == '__main__':
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        pass
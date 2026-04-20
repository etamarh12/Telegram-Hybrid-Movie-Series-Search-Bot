from telethon import TelegramClient, functions, errors
import config

# הגדרת הלקוח (משתמשים באותו Session של הבוט כדי שההרשאות יהיו זהות)
client = TelegramClient('user_session', config.API_ID, config.API_HASH)

async def main():
    await client.start()
    print("--- מוסיף קבוצה חדשה לרשימה ---")

    # כאן אתה שם את הקישור לקבוצה (אפשר להוסיף כמה מופרדים בפסיק)
    links = [
        "t.me/",
    ]

    for link in links:
        try:
            # מצטרף לקבוצה באופן אוטומטי
            updates = await client(functions.channels.JoinChannelRequest(channel=link))
            # מחלץ את ה-ID (טלגרם מחזירה ID חיובי ב-API, אנחנו מוסיפים -100 לפורמט הנכון)
            chat_info = updates.chats[0]
            group_id = chat_info.id

            full_id = group_id
            if not str(group_id).startswith('-100'):
                full_id = int(f"-100{group_id}")

            # בדיקה אם ה-ID כבר קיים בקובץ כדי למנוע כפילויות
            existing_ids = []
            try:
                with open('groups.txt', 'r', encoding='utf-8') as f:
                    existing_ids = [line.strip() for line in f.readlines()]
            except FileNotFoundError:
                pass

            if str(full_id) in existing_ids:
                print(f"⚠️ הקבוצה {chat_info.title} כבר נמצאת ברשימה.")
            else:
                # הוספה לסוף הקובץ ('a' = append)
                with open('groups.txt', 'a', encoding='utf-8') as f:
                    f.write(f"\n{full_id}")
                print(f"✅ הקבוצה '{chat_info.title}' (ID: {full_id}) נוספה בהצלחה!")

        except errors.InviteHashExpiredError:
            print(f"❌ הקישור {link} פג תוקף.")
        except Exception as e:
            print(f"❌ שגיאה בהוספת {link}: {e}")

    print("\nהתהליך הסתיים! אל תשכח לעשות Restart לבוט הראשי כדי שיזהה את הקבוצות החדשות.")


if __name__ == '__main__':
    with client:
        client.loop.run_until_complete(main())
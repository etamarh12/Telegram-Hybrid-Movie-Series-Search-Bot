import asyncio
from telethon import TelegramClient
import config

# שימוש באותם פרטי התחברות של ה-UserBot שלך
user_client = TelegramClient('user_session', config.API_ID, config.API_HASH)


def get_existing_ids():
    """טוען את כל ה-IDs שכבר קיימים ב-groups.txt"""
    ids = set()
    try:
        with open('groups.txt', 'r', encoding='utf-8') as f:
            for line in f:
                # חילוץ ה-ID (המספר לפני הנקודתיים)
                parts = line.strip().split(':')
                if parts:
                    clean_id = parts[0].strip()
                    if clean_id:
                        ids.add(int(clean_id))
    except FileNotFoundError:
        print("⚠️ קובץ groups.txt לא נמצא. מניח שאין קבוצות שמורות.")
    return ids


async def main():
    await user_client.start()
    print("🔍 סורק את חשבון הטלגרם שלך לקבוצות וערוצים...")

    existing_ids = get_existing_ids()
    missing_groups = []

    # עובר על כל הדיאלוגים (שיחות/קבוצות/ערוצים)
    async for dialog in user_client.iter_dialogs():
        # אנחנו מחפשים רק קבוצות (Groups) או ערוצים (Channels)
        if dialog.is_group or dialog.is_channel:
            if dialog.id not in existing_ids:
                missing_groups.append(f"{dialog.id}: {dialog.title}")

    print("-" * 30)
    if not missing_groups:
        print("✅ כל הקבוצות שלך כבר רשומות ב-groups.txt!")
    else:
        print(f"📌 נמצאו {len(missing_groups)} קבוצות שחסרות בקובץ:")
        print("העתק את השורות שאתה רוצה להוסיף לתוך groups.txt:\n")
        for group in missing_groups:
            print(group)
    print("-" * 30)


if __name__ == '__main__':
    with user_client:
        user_client.loop.run_until_complete(main())
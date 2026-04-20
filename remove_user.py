import sqlite3

def delete_user(user_id):
    conn = sqlite3.connect('bot_data.db')
    cursor = conn.cursor()

    # מחיקת המשתמש לפי ה-ID שלו
    cursor.execute('DELETE FROM authorized_users WHERE user_id = ?', (user_id,))

    if cursor.rowcount > 0:
        print(f"✅ משתמש {user_id} הוסר בהצלחה ממסד הנתונים.")
    else:
        print(f"❌ המשתמש {user_id} לא נמצא בטבלה.")

    conn.commit()
    conn.close()

# הכנס כאן את ה-ID שאתה רוצה להסיר
id_to_remove = 1111 ## enter user id
delete_user(id_to_remove)
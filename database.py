import sqlite3

def init_db():
    conn = sqlite3.connect('secure_data.db')
    cursor = conn.cursor()

    # Users table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE,
            password BLOB
        )
    ''')

    # Encrypted messages table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT,
            encrypted_data TEXT
        )
    ''')

    conn.commit()
    conn.close()


def store_message(username, encrypted_data):
    conn = sqlite3.connect('secure_data.db')
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO messages (username, encrypted_data) VALUES (?, ?)",
        (username, encrypted_data)
    )

    conn.commit()
    conn.close()


def get_messages(username=None):
    conn = sqlite3.connect('secure_data.db')
    cursor = conn.cursor()

    if username:
        cursor.execute(
            "SELECT id, username, encrypted_data FROM messages WHERE username = ? ORDER BY id DESC",
            (username,)
        )
    else:
        cursor.execute(
            "SELECT id, username, encrypted_data FROM messages ORDER BY id DESC"
        )

    rows = cursor.fetchall()
    conn.close()

    return [
        {
            'id': row[0],
            'username': row[1],
            'encrypted_data': row[2]
        }
        for row in rows
    ]


def get_users():
    conn = sqlite3.connect('secure_data.db')
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id, username, password FROM users ORDER BY id DESC"
    )
    rows = cursor.fetchall()
    conn.close()

    return [
        {
            'id': row[0],
            'username': row[1],
            'password': row[2]
        }
        for row in rows
    ]

def delete_message(message_id):
    conn = sqlite3.connect('secure_data.db')
    cursor = conn.cursor()
    cursor.execute("DELETE FROM messages WHERE id = ?", (message_id,))
    deleted = cursor.rowcount
    conn.commit()
    conn.close()
    return deleted > 0

def update_user_password(username, password_hash):
    conn = sqlite3.connect('secure_data.db')
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE users SET password = ? WHERE username = ?",
        (password_hash, username)
    )
    updated = cursor.rowcount
    conn.commit()
    conn.close()
    return updated > 0


def delete_user(user_id):
    conn = sqlite3.connect('secure_data.db')
    cursor = conn.cursor()

    cursor.execute("SELECT username FROM users WHERE id = ?", (user_id,))
    row = cursor.fetchone()
    if not row:
        conn.close()
        return None

    username = row[0]
    cursor.execute("DELETE FROM messages WHERE username = ?", (username,))
    deleted_messages = cursor.rowcount
    cursor.execute("DELETE FROM users WHERE id = ?", (user_id,))
    deleted_users = cursor.rowcount
    conn.commit()
    conn.close()
    if deleted_users == 0:
        return None

    return {
        'username': username,
        'deleted_users': deleted_users,
        'deleted_messages': deleted_messages,
    }

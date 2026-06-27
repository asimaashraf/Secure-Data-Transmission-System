from flask import Flask, request, jsonify, redirect, render_template, url_for
import sqlite3
import hashlib

from dh_module import generate_dh_keys, generate_shared_key, decrypt
from database import (
    init_db,
    store_message,
    get_messages,
    get_users,
    delete_message,
    delete_user,
    update_user_password,
)

app = Flask(__name__)
@app.route('/')
def home():
    return render_template('index.html')


@app.route('/manage')
def manage_data():
    return render_template(
        'manage.html',
        users=get_users(),
        messages=get_messages(),
        status=request.args.get('status', ''),
    )


@app.route('/portal')
def user_portal():
    return render_template('portal.html')
# Initialize DB
init_db()

# DH setup
server_dh, server_pubkey = generate_dh_keys()
shared_key = None

# -------- REGISTER --------
@app.route('/register', methods=['POST'])
def register():
    data = request.json
    username = data['username']
    password = data['password']

    hashed = hashlib.sha256(password.encode()).hexdigest()
    try:
        conn = sqlite3.connect('secure_data.db')
        cursor = conn.cursor()

        cursor.execute(
            "INSERT INTO users (username, password) VALUES (?, ?)",
            (username, hashed)
        )

        conn.commit()
        conn.close()

        return "User registered successfully!"

    except:
        return "User already exists!", 400


# -------- LOGIN --------
@app.route('/login', methods=['POST'])
def login():
    data = request.json
    username = data['username']
    password = data['password']

    conn = sqlite3.connect('secure_data.db')
    cursor = conn.cursor()

    cursor.execute(
        "SELECT password FROM users WHERE username=?",
        (username,)
    )

    result = cursor.fetchone()
    conn.close()

    if result and result[0] == hashlib.sha256(password.encode()).hexdigest():
        return "Login successful!"
    else:
        return "Invalid credentials!", 401


@app.route('/reset-password', methods=['POST'])
def reset_password():
    data = request.json
    username = data['username'].strip()
    new_password = data['new_password']

    if not username or not new_password:
        return "Username and new password are required!", 400

    hashed = hashlib.sha256(new_password.encode()).hexdigest()
    if update_user_password(username, hashed):
        return "Password reset successfully!"
    return "User not found!", 404


# -------- DH KEY EXCHANGE --------
@app.route('/dh', methods=['POST'])
def dh_exchange():
    global shared_key

    client_pubkey = int(request.json['client_pubkey'])
    shared_key = generate_shared_key(server_dh, client_pubkey)

    # Return the public key as a string so the browser can parse it as BigInt safely.
    return jsonify({'server_pubkey': str(server_pubkey)})


# -------- RECEIVE ENCRYPTED DATA --------
@app.route('/send', methods=['POST'])
def receive_message():
    global shared_key

    if not shared_key:
        return "Key not established!", 400

    data = request.data
    username = request.headers.get('username')  # ✅ get user

    if not username:
        return "User not provided!", 400

    try:
        decrypted = decrypt(data, shared_key)
        print(f"{username} sent:", decrypted)

        # Store message with correct user
        store_message(username, data.decode())

        return "Message stored securely!"

    except Exception as e:
        return f"Error: {e}", 400


@app.route('/messages', methods=['GET'])
def list_messages():
    username = request.args.get('username')
    return jsonify(get_messages(username))


@app.route('/delete/message/<int:message_id>', methods=['POST'])
def remove_message(message_id):
    if delete_message(message_id):
        return redirect(url_for('manage_data'))
    return "Message not found!", 404


@app.route('/delete/user/<int:user_id>', methods=['POST'])
def remove_user(user_id):
    result = delete_user(user_id)
    if result:
        status = (
            f"User '{result['username']}' deleted successfully. "
            f"{result['deleted_messages']} encrypted message(s) removed from stored sensitive data."
        )
        return redirect(url_for('manage_data', status=status))
    return "User not found!", 404


if __name__ == '__main__':
    app.run(debug=True)

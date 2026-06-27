import requests
from dh_module import generate_dh_keys, generate_shared_key, encrypt

username = "user1"   # must match registered user

# DH setup
client_dh, client_pubkey = generate_dh_keys()

# Exchange keys
response = requests.post(
    'http://127.0.0.1:5000/dh',
    json={'client_pubkey': client_pubkey}
)

server_pubkey = int(response.json()['server_pubkey'])
shared_key = generate_shared_key(client_dh, server_pubkey)

# Send encrypted message
message = "User payment: 9876-5432-1111-2222"
encrypted_msg = encrypt(message, shared_key)

response = requests.post(
    'http://127.0.0.1:5000/send',
    data=encrypted_msg,
    headers={'username': username}   # ✅ important
)

print("Server Response:", response.text)
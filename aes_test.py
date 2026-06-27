from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend
import hashlib
import os

# Simulated shared key from Diffie-Hellman
shared_key = "mysecretkey123"  # you will replace this with DH shared key
key_bytes = hashlib.sha256(shared_key.encode()).digest()  # make 32 bytes key for AES-256

# Generate a random 16-byte IV0
iv = os.urandom(16)

# AES encryption
def encrypt(plain_text):
    cipher = Cipher(algorithms.AES(key_bytes), modes.CFB(iv), backend=default_backend())
    encryptor = cipher.encryptor()
    ct = encryptor.update(plain_text.encode()) + encryptor.finalize()
    return ct

# AES decryption
def decrypt(cipher_text):
    cipher = Cipher(algorithms.AES(key_bytes), modes.CFB(iv), backend=default_backend())
    decryptor = cipher.decryptor()
    pt = decryptor.update(cipher_text) + decryptor.finalize()
    return pt.decode()

# Test
message = "Hello! This is secret."
cipher_text = encrypt(message)
print("Encrypted:", cipher_text)
plain_text = decrypt(cipher_text)
print("Decrypted:", plain_text)
from Crypto.Cipher import AES
from Crypto.Protocol.KDF import HKDF
from Crypto.Hash import SHA256
import base64
import pyDH

# -------- Diffie-Hellman --------
def generate_dh_keys():
    dh = pyDH.DiffieHellman()
    public_key = dh.gen_public_key()
    return dh, public_key

def generate_shared_key(dh, other_public_key):
    shared_secret = dh.gen_shared_key(other_public_key)

    shared_secret_bytes = shared_secret.encode('utf-8')

    derived_key = HKDF(
        master=shared_secret_bytes,
        key_len=16,
        salt=b'secure_salt',
        hashmod=SHA256
    )

    return derived_key

# -------- AES-GCM --------
def encrypt(plaintext, key):
    cipher = AES.new(key, AES.MODE_GCM)
    ciphertext, tag = cipher.encrypt_and_digest(plaintext.encode('utf-8'))
    return base64.b64encode(cipher.nonce + tag + ciphertext)

def decrypt(ciphertext_b64, key):
    raw = base64.b64decode(ciphertext_b64)
    nonce = raw[:16]
    tag = raw[16:32]
    ciphertext = raw[32:]

    cipher = AES.new(key, AES.MODE_GCM, nonce=nonce)
    decrypted = cipher.decrypt_and_verify(ciphertext, tag)

    return decrypted.decode('utf-8')

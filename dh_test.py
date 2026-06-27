import pyDH

# Alice generates her private key
alice = pyDH.DiffieHellman()
alice_pubkey = alice.gen_public_key()

# Bob generates his private key
bob = pyDH.DiffieHellman()
bob_pubkey = bob.gen_public_key()

# Both generate shared secret key
alice_shared = alice.gen_shared_key(bob_pubkey)
bob_shared = bob.gen_shared_key(alice_pubkey)

print("Alice's Public Key:", alice_pubkey)
print("Bob's Public Key:", bob_pubkey)
print("Alice's Shared Key:", alice_shared)
print("Bob's Shared Key:", bob_shared)
print("Keys match:", alice_shared == bob_shared)
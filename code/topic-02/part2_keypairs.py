# part2_keypairs.py: asymmetric crypto: signatures, and the "hybrid" idea behind HTTPS
from cryptography.exceptions import InvalidSignature
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding, rsa

# A key PAIR: private (secret, stays with owner) + public (safe to share)
private_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
public_key = private_key.public_key()

# --- Digital signature: proves WHO wrote it and that it wasn't changed ---
doc = b"Release v1.2 approved by Aisha"
pss = padding.PSS(mgf=padding.MGF1(hashes.SHA256()), salt_length=padding.PSS.MAX_LENGTH)
signature = private_key.sign(doc, pss, hashes.SHA256())       # needs the PRIVATE key

public_key.verify(signature, doc, pss, hashes.SHA256())       # anyone with PUBLIC key can check
print("signature valid for original document")
try:
    public_key.verify(signature, doc + b" (edited)", pss, hashes.SHA256())
except InvalidSignature:
    print("signature INVALID for edited document")

# --- Hybrid encryption: what HTTPS does in spirit ---
# RSA is slow and limited to tiny messages; symmetric encryption is fast.
# So: encrypt the big data with a fresh symmetric key, then protect only that key with RSA.
session_key = Fernet.generate_key()
big_data = b"task list ... " * 1000
ciphertext = Fernet(session_key).encrypt(big_data)

oaep = padding.OAEP(mgf=padding.MGF1(hashes.SHA256()), algorithm=hashes.SHA256(), label=None)
wrapped_key = public_key.encrypt(session_key, oaep)           # anyone can lock...
recovered_key = private_key.decrypt(wrapped_key, oaep)        # ...only the private key unlocks
assert Fernet(recovered_key).decrypt(ciphertext) == big_data
print("hybrid encryption round-trip OK; data bytes:", len(big_data), "wrapped key bytes:", len(wrapped_key))
import base64
import hashlib
import hmac
import secrets
from cryptography.fernet import Fernet, InvalidToken

message = "Meeting with supervisor at 3pm"

encoded = base64.b64encode(message.encode()).decode()
print("encoded: ", encoded)
print("decoded: ", base64.b64decode(encoded).decode())


print("-*"*40)
digest = hashlib.sha256(message.encode()).hexdigest()
print("sha256: ", digest)
tempered = hashlib.sha256((message + "!").encode()).hexdigest()
print("1 char changed -> tatally different: ", digest[:16], "vs", tempered[:16])


print("-*"*40)
key = secrets.token_bytes(32)
tag = hmac.new(key, message.encode(), hashlib.sha256).digest()
def verify(msg: str, received_tag: bytes) -> bool:
    expected = hmac.new(key, msg.encode(), hashlib.sha256).digest()
    return hmac.compare_digest(expected, received_tag)
print("HMAC valid: ", verify(message, tag))
print("HMAC tempered: ", verify(message + "!", tag))


print("-*"*40)
fkey = Fernet.generate_key()
f = Fernet(fkey)
token = f.encrypt(message.encode())
print("encrypted: ", token[:40], b"...")
print("decrypt: ", f.decrypt(token).decode())

try:
    Fernet(Fernet.generate_key()).decrypt(token)
except InvalidToken:
    print("wrong key -> InvalidToken (decryption refused)")

flipped = bytearray(token); flipped[20] ^= 1
try:
    f.decrypt(bytes(flipped))
except InvalidToken:
    print("tampered ciphertext -> InvalidToken (Intigrity is builtin)")


print("-*"*40)
print("session-style token: ", secrets.token_urlsafe(16))
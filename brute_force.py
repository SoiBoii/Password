import hashlib
import time
import itertools
import string
import bcrypt

TARGET_PASSWORD = "abc123"

def brute_sha256(target_hash):
    chars = string.ascii_lowercase + string.digits
    start = time.time()

    for guess in itertools.product(chars, repeat=6):
        guess = ''.join(guess)
        if hashlib.sha256(guess.encode()).hexdigest() == target_hash:
            print("Cracked:", guess)
            break

    print("Time:", time.time() - start)

hashed = hashlib.sha256(TARGET_PASSWORD.encode()).hexdigest()
brute_sha256(hashed)

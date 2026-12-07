from Crypto.Hash import SHA256, SHA3_256, HMAC, SHA1, BLAKE2b, MD5
from Crypto.Cipher import AES, ChaCha20, DES3
from Crypto.Protocol.KDF import PBKDF2, scrypt
from Crypto.Random import get_random_bytes
from Crypto.Util import number, strxor
def ops():
    key = b"k" * 16; d = b"hello world" * 100
    return [lambda: SHA256.new(d).hexdigest(), lambda: SHA3_256.new(d).digest(), lambda: HMAC.new(key, d, SHA256).hexdigest(), lambda: SHA1.new(d).digest(),
            lambda: BLAKE2b.new(data=d, digest_bits=256).digest(), lambda: MD5.new(d).digest(),
            lambda: AES.new(key, AES.MODE_CBC, iv=b"i" * 16).encrypt(d[:1024]), lambda: AES.new(key, AES.MODE_GCM, nonce=b"n" * 12).encrypt_and_digest(d),
            lambda: AES.new(key, AES.MODE_ECB).encrypt(d[:1024]), lambda: AES.new(key, AES.MODE_CTR, nonce=b"").encrypt(d), lambda: ChaCha20.new(key=key * 2, nonce=b"n" * 8).encrypt(d),
            lambda: PBKDF2(b"pw", b"salt", 16, count=100), lambda: scrypt(b"pw", b"salt", 16, N=1024, r=8, p=1), lambda: get_random_bytes(32),
            lambda: number.getPrime(128), lambda: strxor.strxor(d, d), lambda: DES3.new(b"0123456789abcdef", DES3.MODE_ECB).encrypt(d[:64]),
            lambda: AES.new(key, AES.MODE_OCB, nonce=b"n" * 12).encrypt_and_digest(d[:100]), lambda: number.inverse(3, 1000003)]

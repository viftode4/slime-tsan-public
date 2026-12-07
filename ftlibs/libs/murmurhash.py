import murmurhash
from murmurhash.mrmr import hash as h, hash_unicode, hash_bytes, hash64
def ops():
    return [lambda: h("abc"), lambda: hash_unicode("é" * 30), lambda: hash_bytes(b"x" * 100), lambda: hash64(b"abcdefgh", 8, 1) if False else h(b"zz", seed=3), lambda: h(12345), lambda: murmurhash.hash("q")]

import xxhash
def ops():
    d = b"hello world" * 100
    def inc(c):
        h = c(); h.update(d); h.update(d[:7]); return h.digest(), h.hexdigest(), h.copy().intdigest()
    return [lambda: xxhash.xxh32_hexdigest(d), lambda: xxhash.xxh64_intdigest(d, 5), lambda: xxhash.xxh3_64_digest(d),
            lambda: xxhash.xxh3_128_hexdigest(d, 1), lambda: xxhash.xxh64(d, seed=3).hexdigest(), lambda: inc(xxhash.xxh3_128),
            lambda: inc(xxhash.xxh32), lambda: inc(xxhash.xxh64), lambda: inc(xxhash.xxh3_64), lambda: xxhash.xxh128_digest(d),
            lambda: xxhash.xxh3_64(d).reset()]

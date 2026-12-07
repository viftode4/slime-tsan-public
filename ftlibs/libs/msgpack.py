import msgpack, datetime
def ops():
    data = {"a": [1, 2, 3.5, None, True, b"xx", "é"], "b": {"c": list(range(300)), "d": "s" * 200}, "e": 2**40, "f": -5}
    packed = msgpack.packb(data, use_bin_type=True)
    ts = msgpack.packb(msgpack.Timestamp(5, 6)); ex = msgpack.packb(msgpack.ExtType(1, b"x"))
    def feed():
        u = msgpack.Unpacker(raw=False); u.feed(packed); return list(u)
    return [lambda: msgpack.packb(data, use_bin_type=True), lambda: msgpack.unpackb(packed, raw=False),
            lambda: msgpack.unpackb(packed, raw=True), lambda: msgpack.unpackb(packed, object_pairs_hook=list),
            lambda: msgpack.packb(data, use_bin_type=False), lambda: msgpack.unpackb(ts, timestamp=3),
            lambda: msgpack.unpackb(ex), feed, lambda: msgpack.packb(datetime.datetime(2020,1,1,tzinfo=datetime.timezone.utc), datetime=True),
            lambda: msgpack.packb(data, strict_types=True), lambda: msgpack.unpackb(packed, strict_map_key=False)]

import msgspec, msgspec.json, msgspec.msgpack, msgspec.inspect, typing
class P(msgspec.Struct):
    x: int
    y: list[str]
    z: typing.Optional[dict[str, float]] = None
class Q(msgspec.Struct, tag=True): a: int
class R(msgspec.Struct, tag=True): b: str
class S(msgspec.Struct, frozen=True, order=True): k: int; v: tuple[int, ...]
def ops():
    p = P(1, ["a", "b"], {"k": 1.5}); js = msgspec.json.encode(p); mp = msgspec.msgpack.encode(p)
    qj = b'{"type":"Q","a":1}'; sj = b'{"k":1,"v":[1,2]}'
    dec = msgspec.json.Decoder(P)
    return [lambda: msgspec.json.encode(p), lambda: msgspec.json.decode(js, type=P), lambda: msgspec.msgpack.decode(mp, type=P),
            lambda: msgspec.json.decode(js), lambda: msgspec.convert({"x": 1, "y": ["a"]}, P), lambda: msgspec.to_builtins(p),
            lambda: msgspec.json.decode(qj, type=typing.Union[Q, R]), lambda: msgspec.json.decode(sj, type=S), lambda: msgspec.inspect.type_info(P),
            lambda: msgspec.json.schema(P), lambda: dec.decode(js), lambda: msgspec.json.decode(b"[1,2,3]", type=list[int]), lambda: msgspec.structs.asdict(p),
            lambda: msgspec.structs.replace(p, x=2), lambda: msgspec.msgpack.Decoder(S).decode(msgspec.msgpack.encode(S(1, (2,)))), lambda: S(1, (1,)) < S(2, (1,)),
            lambda: msgspec.defstruct("D", ["a", "b"]), lambda: hash(S(1, (1,)))]

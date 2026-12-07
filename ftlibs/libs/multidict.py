from multidict import CIMultiDict, MultiDict, CIMultiDictProxy, MultiDictProxy, istr
def ops():
    cd = CIMultiDict([("Content-Type", "a"), ("X-Foo", "b"), ("x-foo", "c")]); px = CIMultiDictProxy(cd)
    k = istr("Content-Type"); md = MultiDict(a=1, b=2); md.add("a", 3); mp = MultiDictProxy(md)
    return [lambda: px.get("content-type"), lambda: px.getall("X-FOO"), lambda: list(px.items()), lambda: px[k], lambda: cd.get(k),
            lambda: "x-foo" in px, lambda: md.getall("a"), lambda: list(md.keys()), lambda: CIMultiDict(px), lambda: str(px),
            lambda: repr(cd), lambda: px.copy(), lambda: hash(k), lambda: istr("abc") == istr("ABC"), lambda: px.getone("x-foo"),
            lambda: list(mp.values()), lambda: mp == md, lambda: md.copy(), lambda: k.upper()]

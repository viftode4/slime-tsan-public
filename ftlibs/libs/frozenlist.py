from frozenlist import FrozenList
def ops():
    fl = FrozenList(range(100)); fl.freeze(); fl2 = FrozenList([1, [2], "a"])
    def lazyfreeze():
        x = FrozenList([1, 2, 3]); x.freeze(); return hash(x)
    return [lambda: fl[3], lambda: list(fl), lambda: hash(fl), lambda: len(fl), lambda: fl.index(50), lambda: fl.count(1),
            lambda: fl == FrozenList(range(100)), lambda: repr(fl), lambda: 5 in fl, lambda: fl[::2], lambda: list(reversed(fl)),
            lambda: fl.copy(), lazyfreeze, lambda: fl2.frozen, lambda: fl < FrozenList(range(101))]

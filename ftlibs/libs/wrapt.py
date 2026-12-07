import wrapt, inspect
@wrapt.decorator
def deco(wrapped, instance, args, kwargs): return wrapped(*args, **kwargs)
def f(x, y=2): "doc"; return x
class C:
    @deco
    def m(self, x): return x
    @deco
    @classmethod
    def cm(cls, x): return x
    @deco
    @staticmethod
    def sm(x): return x
    @property
    def p(self): return 1
wf = deco(f)
def ops():
    c = C(); px = wrapt.ObjectProxy([1, 2, 3]); fp = wrapt.FunctionWrapper(f, lambda w, i, a, k: w(*a, **k))
    return [lambda: wf(1), lambda: c.m(2), lambda: C.m(c, 3), lambda: C.cm(4), lambda: c.cm(5), lambda: C.sm(6), lambda: c.sm(7),
            lambda: inspect.signature(wf), lambda: wf.__name__, lambda: wf.__wrapped__, lambda: wf.__doc__, lambda: len(px), lambda: px[1],
            lambda: str(px), lambda: isinstance(px, list), lambda: px.__class__, lambda: list(px), lambda: fp(3), lambda: px + [4],
            lambda: wrapt.ObjectProxy(c).m(8), lambda: wrapt.CallableObjectProxy(f)(9), lambda: deco(f)(10), lambda: C.m.__get__(c)(11),
            lambda: wrapt.decorator(lambda w, i, a, k: w(*a, **k))(f)(12)]

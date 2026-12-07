from propcache import under_cached_property, cached_property
class A:
    def __init__(self): self._cache = {}
    @under_cached_property
    def x(self): return [object(), 1]
    @under_cached_property
    def y(self): return "y" * 10
class B:
    @cached_property
    def z(self): return object()
def ops():
    sh = [A(), B()]
    def reset(): sh[0] = A(); sh[1] = B()
    return [lambda: sh[0].x, lambda: sh[0].y, lambda: sh[1].z, lambda: sh[0].x is sh[0].x, reset, lambda: sh[1].z is sh[1].z, lambda: A.x, lambda: A.y.__doc__]

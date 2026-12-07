from yarl import URL
def ops():
    u = URL("http://user:pw@exämple.com:8080/a/b%20c/d?x=1&y=2&x=3#frag"); v = URL("https://h.example/p/q?z=%C3%A9")
    return [lambda: u.host, lambda: u.raw_host, lambda: u.path, lambda: u.raw_path, lambda: u.query, lambda: u.query_string,
            lambda: u.parts, lambda: u.name, lambda: u.suffix, lambda: u.with_query(z=1), lambda: u / "e", lambda: u.joinpath("q", "r"),
            lambda: str(u), lambda: u.human_repr(), lambda: u.origin(), lambda: u.relative(), lambda: hash(u),
            lambda: u == URL(str(u)), lambda: URL.build(scheme="https", host="h", path="/p", query={"a": 1}),
            lambda: URL("http://a/b/../c").path, lambda: u.update_query(w=2), lambda: u.authority, lambda: u.user, lambda: u.password,
            lambda: u.port, lambda: u.fragment, lambda: v.query, lambda: v.raw_query_string, lambda: v.with_path("/é"), lambda: v.host_subcomponent,
            lambda: URL("http://[::1]:80/").host, lambda: URL("HTTP://EXAMPLE.com/%7Efoo").path]

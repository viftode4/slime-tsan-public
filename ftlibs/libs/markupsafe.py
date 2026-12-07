from markupsafe import Markup, escape, escape_silent, soft_str
def ops():
    s = "<a href='x'>&\"é\U0001F600" * 20; big = "<>&'\" " * 1000; m = Markup("<b>x</b> %s")
    return [lambda: escape(s), lambda: escape(big), lambda: escape(123), lambda: escape(m), lambda: escape_silent(None),
            lambda: soft_str(s), lambda: Markup(s).striptags(), lambda: m % "<q>", lambda: m.format("<z>"),
            lambda: Markup("a&amp;b &lt;").unescape(), lambda: Markup.escape(s), lambda: escape("é" * 50 + "<"),
            lambda: escape("\U0001F600<"), lambda: Markup("x").join(["<a>", "b"]), lambda: m.replace("x", "<y>")]

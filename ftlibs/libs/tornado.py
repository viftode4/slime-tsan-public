from tornado import speedups
import tornado.httputil, tornado.escape, tornado.util
def ops():
    mask = b"abcd"; data = bytes(range(256)) * 8
    return [lambda: speedups.websocket_mask(mask, data), lambda: speedups.websocket_mask(mask, data[:7]), lambda: tornado.escape.url_escape("é a&b"),
            lambda: tornado.escape.xhtml_escape("<a&b>"), lambda: tornado.httputil.HTTPHeaders.parse("A: b\r\nC: d\r\n"), lambda: tornado.escape.json_decode('{"a":[1,2]}'),
            lambda: tornado.escape.utf8("é"), lambda: tornado.httputil.url_concat("http://h/p", {"a": "1"})]

import httptools
class Proto:
    def __init__(s): s.n = 0
    def on_url(s, url): s.n += len(url)
    def on_header(s, n, v): s.n += 1
    def on_body(s, b): s.n += len(b)
    def on_message_complete(s): s.n += 1
REQ = b"POST /a/b?x=1 HTTP/1.1\r\nHost: h\r\nContent-Length: 5\r\nTransfer-Encoding: identity\r\n\r\nhello"
RESP = b"HTTP/1.1 200 OK\r\nContent-Length: 2\r\n\r\nok"
def ops():
    def preq():
        p = httptools.HttpRequestParser(Proto()); p.feed_data(REQ); return p.get_method(), p.get_http_version(), p.should_keep_alive()
    def presp():
        p = httptools.HttpResponseParser(Proto()); p.feed_data(RESP); return p.get_status_code()
    return [lambda: httptools.parse_url(b"http://u:p@h:80/p?q=1#f"), preq, presp, lambda: httptools.parse_url(b"/just/a/path?z"), lambda: httptools.parse_url(b"bad url \x00")]

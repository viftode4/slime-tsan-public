# StringIO.__init__ is not @critical_section: re-init frees/clears buffer/decoder under readline/write on other threads.
import sys, threading, time, random
SEED = int(sys.argv[1]) if len(sys.argv) > 1 else 1
DURATION = float(sys.argv[2]) if len(sys.argv) > 2 else 20.0
import io
big = "x" * (4 << 20)
deadline = time.monotonic() + DURATION
s = io.StringIO(big)
def reader():
    while time.monotonic() < deadline:
        try: s.seek(0); s.readline()
        except Exception: pass
def writer():
    while time.monotonic() < deadline:
        try: s.write("a\r\nb"); s.write("c\n")
        except Exception: pass
def reinit(nl):
    r = random.Random(SEED)
    while time.monotonic() < deadline:
        try:
            s.__init__(r.choice(["", big]), newline=r.choice([None, "", "\n", "\r\n"]))
        except Exception: pass
ts = [threading.Thread(target=reader) for _ in range(2)] + [threading.Thread(target=writer)] + [threading.Thread(target=reinit, args=(0,)) for _ in range(2)]
[t.start() for t in ts]; [t.join() for t in ts]
print("survived", SEED)

import io, random, sys, threading, time
SEED = int(sys.argv[1]) if len(sys.argv) > 1 else 1
DURATION = float(sys.argv[2]) if len(sys.argv) > 2 else 20.0
NTHREADS = 4
DATA = bytes(range(256)) * 4
shared = [io.BytesIO()]
deadline = time.monotonic() + DURATION
def worker(tid):
    rng = random.Random(SEED * 1000 + tid)
    while time.monotonic() < deadline:
        try:
            if rng.randrange(2):
                shared[0].write(b"x" * rng.randrange(1024))
            else:
                shared[0] = io.BytesIO(DATA)
        except Exception:
            pass
threads = [threading.Thread(target=worker, args=(i,)) for i in range(NTHREADS)]
for t in threads: t.start()
for t in threads: t.join()
print("DONE")

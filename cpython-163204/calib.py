# calibration for the gh-163204 unit test: argv[1] = THREADSxLOOPSxPERCENT_REPLACE, argv[2] = seconds.
# Runs the test body repeatedly, printing the round number and its duration; a crash ends the process (rc 134/139).
import sys, threading, io, time, random
cfg, dur = sys.argv[1], float(sys.argv[2])
nthreads, loops, pct = (list(map(int, cfg.split('x'))) + [50])[:3]
data = bytes(range(256)) * 4          # built at runtime in the main thread
def body():
    shared = [io.BytesIO()]
    def worker():
        for _ in range(loops):
            if random.randrange(100) >= pct:
                shared[0].write(b"x" * random.randint(0, 1023))
            else:
                shared[0] = io.BytesIO(data)
    ts = [threading.Thread(target=worker) for _ in range(nthreads)]
    for t in ts: t.start()
    for t in ts: t.join()
end = time.time() + dur; n = 0
while time.time() < end:
    t0 = time.perf_counter(); body(); n += 1
    print(n, round(time.perf_counter() - t0, 3), flush=True)
print("DONE", n)

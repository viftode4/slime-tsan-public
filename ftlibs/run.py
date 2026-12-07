# usage: python run.py LIB SECONDS THREADS   (made by SLIME)
# Runs the zero-argument ops from libs/LIB.py from THREADS threads released by one barrier.
# Each thread starts at a different op, so the first calls of different functions collide.
import sys, threading, time, os, importlib.util, traceback
name, dur, nt = sys.argv[1], float(sys.argv[2]), int(sys.argv[3])
here = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("h_" + name, os.path.join(here, "libs", name + ".py"))
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
ops = m.ops()
bar = threading.Barrier(nt)
errs = {}
cnt = [0] * nt
def work(i):
    bar.wait()
    t0 = time.time(); k = i
    while True:
        op = ops[k % len(ops)]
        try:
            op()
        except Exception as e:
            key = (k % len(ops), type(e).__name__, str(e)[:80])
            errs[key] = errs.get(key, 0) + 1
        cnt[i] += 1; k += 1
        if k - i >= len(ops) and time.time() - t0 > dur: break
ts = [threading.Thread(target=work, args=(i,)) for i in range(nt)]
[t.start() for t in ts]; [t.join() for t in ts]
print("DONE", name, "calls", sum(cnt), "distinct-op-errors", len(errs))
for k, v in sorted(errs.items())[:20]: print("  ERR op", k, "x", v)

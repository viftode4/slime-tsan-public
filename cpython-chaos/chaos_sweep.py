# chaos_sweep.py (racehunt, made by SLIME). usage via cpython-ft.yml: chaos_sweep.py SEED DURATION_S
# Per C type: 4 threads share one instance and call random methods / replace the slot (like ft3.py), once WITH
# PYTHON_CHAOS_DETACH=N (chaos.patch: a thread that holds a critical section is forced to detach, as a contended inner lock or
# brc bucket mutex would make it, so the section is suspended and others can change the object) and once without.
# A crash with chaos and none without = a lock-loss candidate. Crashes are re-run under gdb for a C backtrace.
import sys, os, random, threading, time, io, array, collections, pickle, struct, itertools, subprocess, functools, csv, types
import xml.etree.ElementTree as ET, json, re, codecs, decimal, zlib, bz2, lzma, mmap, queue
DATA = bytes(bytearray(range(256))) * 4
DATAS = ''.join(chr(65 + i % 50) for i in range(300))
DATA2 = bytes(bytearray(reversed(range(256)))) * 2
def bufmv(): return memoryview(bytearray(b'x'*64))
def lru():
    @functools.lru_cache(maxsize=4)
    def f(x): return x
    return f
M = {
 'BytesIO': lambda: io.BytesIO(DATA), 'StringIO': lambda: io.StringIO(DATAS),
 'TextIOWrapper': lambda: io.TextIOWrapper(io.BytesIO(DATA)), 'BufferedReader': lambda: io.BufferedReader(io.BytesIO(DATA)),
 'BufferedWriter': lambda: io.BufferedWriter(io.BytesIO()), 'BufferedRandom': lambda: io.BufferedRandom(io.BytesIO(DATA)),
 'array': lambda: array.array('i',range(50)), 'deque': lambda: collections.deque(range(50)),
 'bytearray': lambda: bytearray(DATA), 'memoryview': bufmv,
 'Pickler': lambda: pickle.Pickler(io.BytesIO()), 'Unpickler': lambda: pickle.Unpickler(io.BytesIO(bytes(pickle.dumps(list(range(40)))))),
 'Struct': lambda: struct.Struct('<iii'), 'etree': lambda: ET.fromstring('<a><b/><c/></a>'),
 'XMLParser': lambda: ET.XMLParser(), 'regex': lambda: re.compile('a(b)*c'),
 'Decimal': lambda: decimal.Context(), 'zlibc': lambda: zlib.compressobj(), 'zlibd': lambda: zlib.decompressobj(),
 'bz2c': lambda: bz2.BZ2Compressor(), 'lzmac': lambda: lzma.LZMACompressor(),
 'count': lambda: itertools.count(), 'cycle': lambda: itertools.cycle(range(5)), 'tee': lambda: itertools.tee(range(100))[0],
 'groupby': lambda: itertools.groupby(range(100)), 'islice': lambda: itertools.islice(itertools.count(),10**9),
 'zip': lambda: zip(range(10**6),range(10**6)), 'enumerate': lambda: enumerate(range(10**6)),
 'dict': lambda: dict.fromkeys(range(20)), 'set': lambda: set(range(20)), 'list': lambda: list(range(20)),
 'defaultdict': lambda: collections.defaultdict(list, {i: [i] for i in range(10)}),
 'OrderedDict': lambda: collections.OrderedDict.fromkeys(range(20)),
 'mmap': lambda: mmap.mmap(-1, 4096), 'queue': lambda: queue.SimpleQueue(),
 'codec': lambda: codecs.getincrementalencoder('utf-8')(), 'JSONEnc': lambda: json.JSONEncoder(),
 'Scanner': lambda: json.JSONDecoder(), 'lru_cache': lru, 'partial': lambda: functools.partial(max, 1),
 'Random': lambda: __import__('random').Random(5), 'SimpleNamespace': lambda: types.SimpleNamespace(a=1, b=DATAS),
 'csvwriter': lambda: csv.writer(io.StringIO()),
}
ARGS = [(), (0,), (1,), (DATA,), (DATAS,), (DATA2,), (0,1), (None,), (3,DATA2), ([1,2],), (DATA[:10],0), (DATAS[:7],), (DATA, DATA2), (1000,), (-1,)]
def meth(o): return [n for n in dir(o) if not n.startswith('_') and callable(getattr(o,n,None))]
def rnd_round(r, name, dur):
    f = M[name]; slot=[f()]; names=meth(slot[0]) or ['__next__','__len__']
    end=time.time()+dur
    def w(sd):
        q=random.Random(sd)
        while time.time()<end:
            if q.random()<0.03:
                try: slot[0]=f()
                except Exception: pass
                continue
            o=slot[0]; m=q.choice(names)
            try: fn=getattr(o,m)
            except Exception: continue
            for a in q.sample(ARGS,3):
                try: fn(*a); break
                except Exception: pass
    ts=[threading.Thread(target=w,args=(r.random(),)) for _ in range(4)]
    [t.start() for t in ts]; [t.join() for t in ts]
def one(name, seed, dur):
    r = random.Random(seed); end = time.time() + dur
    while time.time() < end:
        rnd_round(r, name, min(1.0, max(0.2, end - time.time())))
    print('ok')
def run_child(name, seed, dur, chaos, gdb=False, nodetach=False):
    env = dict(os.environ)
    env.pop('PYTHON_CHAOS_NODETACH', None)
    if chaos: env['PYTHON_CHAOS_DETACH'] = str(chaos)
    else: env.pop('PYTHON_CHAOS_DETACH', None)
    if nodetach: env['PYTHON_CHAOS_NODETACH'] = '1'
    cmd = [sys.executable, '-B', '-X', 'faulthandler', os.path.abspath(__file__), 'one', name, str(seed), str(dur)]
    if gdb: cmd = ['gdb', '-batch', '-ex', 'set pagination off', '-ex', 'set print thread-events off', '-ex', 'run', '-ex', 'bt 30', '-ex', 'thread apply all bt 8', '--args'] + cmd
    try:
        p = subprocess.run(cmd, env=env, capture_output=True, text=True, timeout=dur + 60)
        return p.returncode, (p.stdout or '') + (p.stderr or '')
    except subprocess.TimeoutExpired as e:
        return 'timeout', ''
def sig(out):
    keep = [l for l in out.splitlines() if any(k in l for k in ('Fatal Python', 'Assertion', 'Segmentation', 'Abort', 'SIGSEGV', 'SIGABRT', 'Thread 0x', 'Objects/', 'Modules/', 'Python/'))]
    return ' | '.join(l.strip()[:160] for l in keep[:6])
if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'one':
        one(sys.argv[2], int(sys.argv[3]), float(sys.argv[4])); sys.exit(0)
    seed = int(sys.argv[1]); dur = float(sys.argv[2]); N = int(os.environ.get('CHAOS_N', '8'))
    per = max(2.0, min(4.0, dur / 10))
    print('driver seed=%d per-type=%.1fs chaos N=%d python=%s' % (seed, per, N, sys.version.split()[0]), flush=True)
    print('modes: chaos = forced detach (sections suspended); ctrl = same delays, NO detach (locks kept); base = no chaos', flush=True)
    for name in sorted(M):
        rc_c, out_c = run_child(name, seed, per, N)
        rc_k, out_k = run_child(name, seed, per, N, nodetach=True)
        rc_b, out_b = run_child(name, seed, per, 0)
        bad = lambda r: r != 0
        if bad(rc_c) and not bad(rc_k) and not bad(rc_b):
            flag = 'HANG-ONLY(self-deadlock?)' if rc_c == 'timeout' else 'CHAOS-ONLY'
        elif bad(rc_c): flag = 'ALSO-WITHOUT-DETACH'
        else: flag = 'clean'
        print('RESULT %-16s chaos_rc=%s ctrl_rc=%s base_rc=%s %s' % (name, rc_c, rc_k, rc_b, flag), flush=True)
        if rc_c != 0:
            print('  chaos sig: ' + sig(out_c), flush=True)
            if flag == 'CHAOS-ONLY' and os.path.exists('/usr/bin/gdb'):
                for k in range(3):
                    rc_g, out_g = run_child(name, seed + 100 + k, per, N, gdb=True)
                    if '#0' in out_g:
                        i = out_g.find('#0')
                        print('  GDB bt (try %d):\n%s' % (k, out_g[i:i + 3500]), flush=True); break

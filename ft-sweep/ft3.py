# ft3 (racehunt, from fuzzgen's repro.py): same sweep, but every input is a RUNTIME-BUILT object owned by the main thread.
# Why: the free-threaded build immortalizes code constants, so b'abc'*50 or 'a' literals never take the biased-refcount
# path (Python/brc.c, a PyMutex that can detach the thread and suspend its critical sections) - gh-163204 needs that path.
# usage: ft3.py SEED DURATION_S
# fuzzgen: shared-instance free-threading sweep. usage: ft2.py SEED DURATION_S
# per round: pick one C type, 4 threads share one instance, each randomly calls a method
# or replaces the shared slot. Reports crashes via faulthandler/TSan; prints type of each round.
import sys, random, threading, time, io, array, collections, pickle, struct, itertools
import xml.etree.ElementTree as ET, json, re, codecs, datetime, decimal, zlib, bz2, lzma, heapq, bisect, mmap, select, socket, queue, _thread
DATA = bytes(bytearray(range(256))) * 4          # built at runtime in the main thread: not immortal
DATAS = ''.join(chr(65 + i % 50) for i in range(300))
DATA2 = bytes(bytearray(reversed(range(256)))) * 2
def bufmv(): return memoryview(bytearray(b'x'*64))
M = {
 'BytesIO': lambda: io.BytesIO(DATA), 'StringIO': lambda: io.StringIO(DATAS),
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
 'OrderedDict': lambda: collections.OrderedDict.fromkeys(range(20)),
 'mmap': lambda: mmap.mmap(-1, 4096), 'queue': lambda: queue.SimpleQueue(),
 'codec': lambda: codecs.getincrementalencoder('utf-8')(), 'JSONEnc': lambda: json.JSONEncoder(),
 'Scanner': lambda: json.JSONDecoder(),
}
ARGS = [(), (0,), (1,), (DATA,), (DATAS,), (DATA2,), (0,1), (None,), (3,DATA2), ([1,2],), (DATA[:10],0), (DATAS[:7],), (DATA, DATA2), (1000,), (-1,)]
def meth(o): return [n for n in dir(o) if not n.startswith('__') and callable(getattr(o,n,None))]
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
if __name__=='__main__':
    seed=int(sys.argv[1]); dur=float(sys.argv[2]); r=random.Random(seed)
    names=sorted(M); end=time.time()+dur
    while time.time()<end:
        n=r.choice(names); print(n, flush=True)
        rnd_round(r,n,min(1.0,max(0.2,end-time.time())))
    print('done')

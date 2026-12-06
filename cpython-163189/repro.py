import io, threading, _pickle
items=[[i,f"item_{i}"] for i in range(60)]
for _ in range(20):
    p=_pickle.Pickler(io.BytesIO(),protocol=4); proxy=p.memo; bar=threading.Barrier(4)
    def w(t):
        bar.wait()
        for _ in range(25):
            try:
                if t==0: p.dump(items)
                elif t==1: proxy.copy()
                elif t==2: proxy.clear()
                else: p.memo={0:(0,items[0])}
            except RuntimeError: pass
    ts=[threading.Thread(target=w,args=(i,)) for i in range(4)]
    [t.start() for t in ts]; [t.join() for t in ts]
print("OK")

import threading, collections
d=collections.deque(range(1000))
it=iter(d); T=type(it)
stop=False; errs=collections.Counter()
def a():
    for _ in range(3000):
        try: T(d,500)
        except BaseException as e: errs[type(e).__name__+":"+str(e)[:50]]+=1
def b():
    while not stop: d.append(1); d.popleft()
tb=threading.Thread(target=b); tb.start()
ta=[threading.Thread(target=a) for _ in range(3)]
[t.start() for t in ta];[t.join() for t in ta]; stop=True; tb.join()
print(dict(errs))

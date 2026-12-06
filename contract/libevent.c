#include <event2/event.h>
#include <event2/thread.h>
#include <pthread.h>
#include <unistd.h>
#include <stdio.h>
#include <stdlib.h>
static struct event_base *base; static int stop;
static void cb(evutil_socket_t fd, short w, void *a){ (void)fd;(void)w;(void)a; }
static void *loop(void*a){ while(!__atomic_load_n(&stop,__ATOMIC_ACQUIRE)) event_base_loop(base, EVLOOP_NONBLOCK|EVLOOP_ONCE); return 0; }
static void *worker(void*a){ int id=(long)a; int p[2]; pipe(p);
 for(int i=0;i<20000;i++){ struct event *e=event_new(base,p[0],EV_READ|EV_PERSIST,cb,0);
  struct timeval tv={0,1000};
  event_add(e,(i&1)?&tv:NULL); if(i%3==0) event_active(e,EV_READ,1);
  if(i%5==0) event_base_once(base,-1,EV_TIMEOUT,cb,0,&tv);
  event_del(e); event_free(e);}
 close(p[0]);close(p[1]); return 0;}
int main(){ evthread_use_pthreads(); base=event_base_new(); evthread_make_base_notifiable(base);
 pthread_t l,w[4]; pthread_create(&l,0,loop,0); for(long i=0;i<4;i++)pthread_create(&w[i],0,worker,(void*)i);
 for(int i=0;i<4;i++)pthread_join(w[i],0); __atomic_store_n(&stop,1,__ATOMIC_RELEASE); event_base_loopbreak(base); pthread_join(l,0); puts("done"); return 0;}

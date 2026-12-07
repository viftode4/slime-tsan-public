#include <uv.h>
#include <pthread.h>
#include <stdio.h>
#include <unistd.h>
static uv_async_t as; static uv_loop_t *lp; static int cnt, stop;
static void acb(uv_async_t*h){ cnt++; }
static void *w(void*a){ for(int i=0;i<20000;i++){ uv_async_send(&as); if(i%500==0) usleep(50);} return 0;}
static void cl(uv_handle_t*h){}
static void wk(uv_work_t*r){ usleep(10);} static void wd(uv_work_t*r,int s){ free(r);}
static void *q(void*a){ for(int i=0;i<2000;i++){ uv_work_t*r=malloc(sizeof *r); uv_queue_work(lp,r,wk,wd);} return 0;}
int main(){ lp=uv_default_loop(); uv_async_init(lp,&as,acb);
 pthread_t t[4]; for(long i=0;i<4;i++)pthread_create(&t[i],0,w,0);
 /* queue_work is NOT thread-safe on the loop; keep it on the loop thread only */
 for(int i=0;i<500;i++){ uv_work_t*r=malloc(sizeof *r); uv_queue_work(lp,r,wk,wd);} 
 for(int i=0;i<4;i++) pthread_join(t[i],0);
 uv_close((uv_handle_t*)&as,cl); uv_run(lp,UV_RUN_DEFAULT); uv_loop_close(lp); puts("done"); return 0;}

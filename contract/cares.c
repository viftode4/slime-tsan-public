#include <ares.h>
#include <pthread.h>
#include <stdio.h>
#include <string.h>
#include <unistd.h>
static ares_channel_t *ch;
static void cb(void*a,int st,int t,struct ares_addrinfo*r){ if(r)ares_freeaddrinfo(r);}
static void rcb(void*a,ares_status_t st,size_t t,const ares_dns_record_t*d){}
static void *w(void*a){ long id=(long)a; struct ares_addrinfo_hints h; memset(&h,0,sizeof h); h.ai_family=AF_UNSPEC;
 for(int i=0;i<3000;i++){ char n[64]; snprintf(n,64,"host%ld-%d.invalid",id,i%7);
  ares_getaddrinfo(ch,n,NULL,&h,cb,NULL);
  if(i%11==0) ares_send_dnsrec(ch,NULL,ARES_FLAG_RD,rcb,NULL,NULL);
  if(i%97==0) ares_cancel(ch);
  if(i%400==0) ares_set_servers_csv(ch,(i&1)?"127.0.0.1:9,127.0.0.2:9":"127.0.0.3:9");
 } return 0;}
static int stop;
static void *ev(void*a){ while(!__atomic_load_n(&stop,__ATOMIC_ACQUIRE)){ ares_process_fd(ch,ARES_SOCKET_BAD,ARES_SOCKET_BAD); usleep(200);} return 0;}
int main(){ ares_library_init(ARES_LIB_INIT_ALL); struct ares_options o; memset(&o,0,sizeof o); o.evsys=ARES_EVSYS_DEFAULT; o.timeout=50; o.tries=2;
 if(ares_init_options(&ch,&o,ARES_OPT_EVENT_THREAD|ARES_OPT_TIMEOUTMS|ARES_OPT_TRIES)!=ARES_SUCCESS){puts("init fail");return 1;}
 ares_set_servers_csv(ch,"127.0.0.1:9");
 pthread_t t[4]; for(long i=0;i<4;i++)pthread_create(&t[i],0,w,(void*)i); for(int i=0;i<4;i++)pthread_join(t[i],0);
 ares_queue_wait_empty(ch,3000); ares_destroy(ch); ares_library_cleanup(); puts("done"); return 0;}

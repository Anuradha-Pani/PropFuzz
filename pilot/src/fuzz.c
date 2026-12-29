/* PropFuzz pilot: standalone in-process fuzzer. It is NOT AFL++ or an LLVM pass.
 * usage: fuzz <tcas|replace> <strategy> <seed> <budget> <seedfile> [kmax beta W gate free]
 * gate=1: run mutants only if the original run raised a level or added coverage
 * free=1: mutant runs are not charged, so budget = inputs (isolates the signal from its cost)
 * Budget = program executions (original runs + mutant runs), the same for every strategy.
 * Scoring runs (all mutants / seeded faults on every generated input) are NOT charged
 * and NOT visible to the strategy, so all strategies are scored on every input they generate. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdarg.h>
#include <setjmp.h>
#include <math.h>
#include <time.h>
#include "rt.h"
#include "tab.h"
/* fixed before any result was seen */
#define GAMMA 0.99
#define CEXP 0.5
static int WSTAG=2000,KMAX=10,gate=0,freem=0; static double BETA=0.5; /* pilot defaults */
#define ENERGY 16
#define TICKS 20000
#define NCP 5
int entry_instr(const int*,const char*,const char*); int entry_plain(const int*,const char*,const char*);
typedef struct{int v[12]; char p[48],u[48],t[128];}In;
typedef struct{int st,n;unsigned h;}Out;
static In *cur; static int tpos; static jmp_buf jb; static int ticks,tmax=TICKS; static Out out;
static unsigned long long rs; static unsigned rnd(unsigned n){rs^=rs<<13;rs^=rs>>7;rs^=rs<<17;return (unsigned)((rs>>16)%n);}
/* ---- captured I/O and safety ---- */
int rt_putc(int c){out.n++;out.h=(out.h^(unsigned char)c)*16777619u;return c;}
int rt_printf(const char*f,...){char b[256];va_list a;va_start(a,f);vsnprintf(b,256,f,a);va_end(a);for(char*q=b;*q;q++)rt_putc(*q);return 0;}
void rt_abort(void){longjmp(jb,101);} void rt_exit(int c){longjmp(jb,200+c);}
int rt_isalnum(int c){return (c>='0'&&c<='9')||(c>='a'&&c<='z')||(c>='A'&&c<='Z');}
int rt_idx(int i,int n){if(i<0||i>=n)longjmp(jb,102);return i;}
void rt_tick(void){if(++ticks>tmax)longjmp(jb,103);}
int get_line(char*s,int n){int i=0;if(!cur->t[tpos])return 0;while(i<n-1&&cur->t[tpos]){char c=cur->t[tpos++];s[i++]=c;if(c=='\n')break;}s[i]=0;return 1;}
/* ---- probes ---- */
#define VMAX 65536
#define OCC 256
static int om=1;               /* 1 = original run, 0 = traced mutant run, 2 = output-only mutant run (scoring) */
static int M,Ms,Mo,Mv;         /* active mutant */
static int V[VMAX],Vn,R[VMAX],Rn; static int vp,rp,inf_,lev,left3;
static int first[1024],cnt[1024]; static unsigned char reached[1024],infct[1024];
static int occv[1024][OCC],occV[1024][OCC],occR[1024][OCC],occn[1024],mocc;
static int touched[1024],nt;
#define MAP 8192
static unsigned char cov[MAP]; static int covt[MAP],nct,prev;
static int ev(int o,int a,int b){switch(o){case 0:return a<b;case 1:return a<=b;case 2:return a>b;case 3:return a>=b;case 4:return a==b;case 5:return a!=b;case 6:return a+b;case 7:return a-b;case 8:return a*b;}return 0;}
static void vlog(int v){rt_tick();if(om==2)return;if(om){if(Vn<VMAX)V[Vn++]=v;return;}
  if(inf_&&left3>0){if(vp>=Vn||V[vp]!=v){if(lev<3)lev=3;left3=0;}else left3--;}vp++;}
static void touch(int s){if(!reached[s]){reached[s]=1;touched[nt++]=s;}}
static void infect(void){if(!inf_){inf_=1;left3=3;if(lev<2)lev=2;}}
int rtB(int s,int a,int b){if(om==2){rt_tick();return ev(s==Ms?Mo:sites[s].op,a,b);}int o=ev(sites[s].op,a,b);
  if(om){touch(s);for(int i=0;i<cnt[s];i++){int m=first[s]+i;if(!infct[m]&&ev(muts[m].op,a,b)!=o)infct[m]=1;}vlog(o);return o;}
  if(s==Ms){int w=ev(Mo,a,b);if(!inf_&&w!=o){vp++;rt_tick();infect();return w;}vlog(w);return w;}vlog(o);return o;}
int rtK(int s){if(om==2){rt_tick();return s==Ms?Mv:sites[s].val;}int o=sites[s].val;if(om){touch(s);for(int i=0;i<cnt[s];i++)infct[first[s]+i]=1;vlog(o);return o;}
  if(s==Ms){if(!inf_){vp++;rt_tick();infect();}else vlog(Mv);return Mv;}vlog(o);return o;}
int rtN(int s,int a){if(om==2){rt_tick();return s==Ms?a:!a;}int o=!a;if(om){touch(s);if(cnt[s])infct[first[s]]=1;vlog(o);return o;}
  if(s==Ms){if(!inf_){vp++;rt_tick();infect();}else vlog(a);return a;}vlog(o);return o;}
/* && and ||: b may have effects, so a mutant is only a candidate until its own run compares the result */
static int lend(int s,int r){if(om==2){rt_tick();return r;}
  if(om){touch(s);if(cnt[s])infct[first[s]]=1;if(occn[s]<OCC){occv[s][occn[s]]=r;occV[s][occn[s]]=Vn+1;occR[s][occn[s]]=Rn;}occn[s]++;vlog(r);return r;}
  if(s==Ms&&!inf_){int k=mocc++;rt_tick();if(k<OCC&&k<occn[s]){vp=occV[s][k];rp=occR[s][k];if(occv[s][k]!=r)infect();}else vp++;return r;}
  vlog(r);return r;}
static int lop(int s){return (om!=1&&s==Ms)?Mo:sites[s].op;}
int rtLA(int s,int a){return lop(s)==9?a:!a;} int rtLB(int s,int b){return lend(s,b);} int rtLC(int s){return lend(s,lop(s)==9?0:1);}
int rtV(int v){vlog(v);return v;}
int rtR(int v){rt_tick();if(om==2)return v;if(om){if(Rn<VMAX)R[Rn++]=v;}else{if(inf_&&(rp>=Rn||R[rp]!=v)&&lev<4)lev=4;rp++;}return v;}
int rtG(int v){return rtR(v);}
static void edge(int id){if(om==1){unsigned h=(unsigned)(prev*131+id)%MAP;if(!cov[h])covt[nct++]=h;if(cov[h]<255)cov[h]++;prev=id;}}
int rtC(int i,int v){rt_tick();edge(2*i+(v!=0)+1);return v;} int rtS(int i,int v){rt_tick();edge(1000+i*7+((unsigned)v&127));return v;}
/* ---- running ---- */
static Out go(Entry e,In*x){int j;cur=x;tpos=0;ticks=0;out.st=0;out.n=0;out.h=2166136261u;j=setjmp(jb);if(!j)out.st=e(x->v,x->p,x->u);else out.st=j;return out;}
static int same(Out a,Out b){return a.st==b.st&&a.n==b.n&&a.h==b.h;}
static Out run_orig(In*x){for(int i=0;i<nt;i++){int s=touched[i];reached[s]=0;occn[s]=0;for(int k=0;k<cnt[s];k++)infct[first[s]+k]=0;}nt=0;
  for(int i=0;i<nct;i++)cov[covt[i]]=0;nct=0;prev=0;Vn=Rn=0;om=1;tmax=TICKS;Out r=go(entry_instr,x);tmax=ticks*10+1000;return r;} /* later runs on x: 10x the original's steps */
static int run_mut(int m,In*x,Out o){om=0;M=m;Ms=muts[m].site;Mo=muts[m].op;Mv=muts[m].val;vp=rp=inf_=left3=mocc=0;lev=1;Out r=go(entry_instr,x);om=1;return same(r,o)?lev:5;}
static int kills_quiet(int m,In*x,Out o){om=2;M=m;Ms=muts[m].site;Mo=muts[m].op;Mv=muts[m].val;Out r=go(entry_instr,x);om=1;return !same(r,o);}
/* ---- mutation ---- */
static int T; static const char DICT[]="@*%$?[]^-!&nt \tabcxyzABZ0129.,~";
static void clampin(In*x){int*v=x->v;v[1]&=1;v[2]&=1;v[6]&=3;v[9]=((v[9]%3)+3)%3;v[10]=1+(v[10]&1);v[11]&=1;}
static void mutstr(char*s,int cap,int nl){int n=(int)strlen(s),i;char c=rnd(2)?DICT[rnd(sizeof DICT-1)]:(char)(32+rnd(95));if(nl&&rnd(12)==0)c='\n';
  switch(rnd(4)){case 0:if(n<cap-1){i=rnd(n+1);memmove(s+i+1,s+i,n-i+1);s[i]=c;}break;case 1:if(n>0){i=rnd(n);memmove(s+i,s+i+1,n-i);}break;
  case 2:if(n>0)s[rnd(n)]=c;break;case 3:if(n>0){int a=rnd(n),l=1+rnd(4);if(l>n-a)l=n-a;if(n+l<cap){memmove(s+a+l,s+a,n-a+1);}}break;}}
static void mutate(In*x){int k=1<<rnd(4);while(k--){if(T==0){int i=rnd(12);int*v=x->v;switch(rnd(4)){case 0:v[i]+=(int)rnd(33)-16;break;case 1:v[i]=rnd(1200);break;case 2:v[i]=v[rnd(12)];break;case 3:v[i]=rnd(5000);break;}
   if(i==1||i==2||i==11)v[i]=rnd(2);}
   else switch(rnd(4)){case 0:case 1:mutstr(x->p,40,0);break;case 2:mutstr(x->u,40,0);break;case 3:mutstr(x->t,100,1);break;}}
  if(T==0)clampin(x);}
/* saved-suite scoring: what the tests a tool keeps can kill or detect. Uncharged and invisible to the strategy. */
static unsigned char sk[1024],sf[64]; static int nsk,nsf,nsaved; static In*resv; static long rseen; static int fill;
static unsigned long long rs2=0x1234567ull; static unsigned rnd2(unsigned n){rs2^=rs2<<13;rs2^=rs2>>7;rs2^=rs2<<17;return (unsigned)((rs2>>16)%n);}
static void suite_add(In*x,Out o,const unsigned char*ic){for(int m=0;m<NM;m++)if(!sk[m]&&ic[m]&&kills_quiet(m,x,o)){sk[m]=1;nsk++;}
  for(int v=0;v<NV;v++)if(!sf[v]&&!same(go(vers[v],x),o)){sf[v]=1;nsf++;}}
/* ---- strategies ---- */
enum{RANDOM,COV,KILL,RR,PROP,PROPB0,NSTR}; static const char*SN[]={"random","coverage","killonly","roundrobin","propfuzz","propfuzz_b0"};
typedef struct{In*a;int n,c;}Q; static void push(Q*q,In*x){if(q->n==q->c){q->c=q->c?q->c*2:64;q->a=realloc(q->a,q->c*sizeof(In));}q->a[q->n++]=*x;}
static double now(void){return (double)clock()/CLOCKS_PER_SEC;}
int main(int ac,char**av){
  if(ac<6)return 1; T=!strcmp(av[1],"replace"); int st=0;while(st<NSTR&&strcmp(av[2],SN[st]))st++; if(st==NSTR&&strcmp(av[2],"speed"))return 1;
  int seed=atoi(av[3]);long B=atol(av[4]);
  for(int m=NM-1;m>=0;m--){first[muts[m].site]=m;cnt[muts[m].site]++;}
  static In S[6000];int ns=0;FILE*f=fopen(av[5],"rb");static char ln[512];
  while(f&&fgets(ln,512,f)&&ns<6000){In*x=&S[ns];memset(x,0,sizeof*x);ln[strcspn(ln,"\r\n")]=0;
    if(T==0){int*v=x->v;if(sscanf(ln,"%d%d%d%d%d%d%d%d%d%d%d%d",v,v+1,v+2,v+3,v+4,v+5,v+6,v+7,v+8,v+9,v+10,v+11)!=12)continue;clampin(x);}
    else{char*b=strchr(ln,1);if(!b)continue;*b++=0;strncpy(x->p,ln,39);strncpy(x->u,b,39);strcpy(x->t,"abc a-b 12*\nThe cat @ NEW?\n");}ns++;}
  rs=88172645463325252ull^((unsigned long long)seed*0x9E3779B97F4A7C15ull);for(int i=0;i<20;i++)rnd(2);
  if(st==NSTR){ /* overhead: instrumented vs plain original, same inputs; also checks both give the same output */
    int bad=0;for(int i=0;i<20000;i++){In x=S[rnd(ns)];mutate(&x);Out a=run_orig(&x);tmax=TICKS;Out b=go(entry_plain,&x);if(a.st!=103&&b.st!=103&&!same(a,b))bad++;}
    int n=ns<1000?ns:1000,rep=T?40:300;tmax=TICKS;double t0=now();for(int r=0;r<rep;r++)for(int i=0;i<n;i++)go(entry_plain,&S[i]);double t1=now();
    for(int r=0;r<rep;r++)for(int i=0;i<n;i++)run_orig(&S[i]);double t2=now();
    printf("{\"mismatch\":%d,\"plain_us\":%.4f,\"instr_us\":%.4f}\n",bad,(t1-t0)/(n*rep)*1e6,(t2-t1)/(n*rep)*1e6);return 0;}
  static unsigned char virgin[MAP],dead[1024],gk[1024],gf[64],stag[64];static int L[1024],L10[1024];static double Qr[64],Qn[64];static long lastp[64],pulls[64];static Q rq[64],gq;
  int graded=st==PROP||st==RR||st==PROPB0,guided=st>=KILL;if(ac>=11){KMAX=atoi(av[6]);BETA=atof(av[7]);WSTAG=atoi(av[8]);gate=atoi(av[9]);freem=atoi(av[10]);}if(ac>=12){fill=atoi(av[11]);if(fill)resv=malloc(sizeof(In)*fill);rs2^=(unsigned long long)seed*0x9E3779B97F4A7C15ull;}double beta=st==PROPB0?0:BETA;long mruns=0;
  long used=0,inputs=0;int ngk=0,ngf=0;long cps[NCP]={B/100,B/20,B/10,B/2,B};int cm[NCP],cf[NCP],cp=0;int rr=0,snap=0;static unsigned char gk10[1024];
  int nseed=5,si=0,left=0,k=0;In base;memset(&base,0,sizeof base);
  while(used<B){
    In x;if(si<nseed)x=S[rnd(ns)],si++;
    else{ if(left==0){left=ENERGY;
        if(guided){int any=0;for(int i=0;i<NF;i++){int lv=0;for(int m=0;m<NM;m++)if(muts[m].fn==i&&!dead[m])lv=1;if(!lv)stag[i]=2;else if(stag[i]!=1)any=1;}
          if(!any){for(int i=0;i<NF;i++)if(stag[i]==1){stag[i]=0;lastp[i]=pulls[i];any=1;}}
          if(!any)k=rnd(NF);
          else if(st==RR){do rr=(rr+1)%NF;while(stag[rr]);k=rr;}
          else{double N=0,best=-1;for(int i=0;i<NF;i++)N+=Qn[i];for(int i=0;i<NF;i++)if(!stag[i]){double u=Qn[i]<1e-9?1e9-i:Qr[i]/Qn[i]+CEXP*sqrt(log(N>1?N:1)/Qn[i]);if(u>best){best=u;k=i;}}}
          Q*q=(rq[k].n&&rnd(2))?&rq[k]:&gq;base=q->a[rnd(q->n)];}
        else base=gq.a[rnd(gq.n)];}
      left--;x=base;mutate(&x);}
    Out o=run_orig(&x);used++;inputs++;if(o.st==103)continue; /* original timed out: no oracle */
    int isseed=inputs<=nseed,newcov=0;
    for(int i=0;i<nct;i++){int c=cov[covt[i]];unsigned char b=c==1?1:c==2?2:c==3?4:c<8?8:c<16?16:c<32?32:c<128?64:128;if(b&~virgin[covt[i]]){newcov=1;virgin[covt[i]]|=b;}}
    static unsigned char rc[1024],ic[1024];memcpy(ic,infct,NM);for(int s=0;s<NS;s++)rc[s]=reached[s];
    double r=0;int kills=0,live=0,gain=0;
    if(guided&&!isseed){int cand[1024],nc=0;for(int m=0;m<NM;m++)if(muts[m].fn==k&&!dead[m]){live++;int l=rc[muts[m].site]?1:0;
          if(ic[m])cand[nc++]=m;if(l>L[m]){gain+=l-L[m];L[m]=l;}}
      if(gate&&!newcov&&gain==0)nc=0;
      for(int i=0;i<nc&&i<KMAX&&used<B;i++){int j=i+rnd(nc-i),m=cand[j];cand[j]=cand[i];int l=run_mut(m,&x,o);mruns++;if(!freem)used++;if(l>L[m]){gain+=l-L[m];L[m]=l;}if(l==5){dead[m]=1;kills++;}}
      if(live)r=(graded?gain/(5.0*live):0)+(st==PROPB0?0:beta*kills);
      if(st!=RR){Qr[k]=GAMMA*Qr[k]+r;Qn[k]=GAMMA*Qn[k]+1;} pulls[k]++;if(r>0)lastp[k]=pulls[k];if(pulls[k]-lastp[k]>=WSTAG&&!stag[k]){stag[k]=1;left=0;}
      if(r>0)push(&rq[k],&x);}
    if(isseed||(newcov&&st!=RANDOM))push(&gq,&x);
    if(isseed||(newcov&&st!=RANDOM)||r>0){nsaved++;suite_add(&x,o,ic);}
    else if(fill){if(rseen<fill)resv[rseen]=x;else{long j=rnd2((unsigned)rseen+1);if(j<fill)resv[j]=x;}rseen++;}
    /* uncharged scoring */
    for(int m=0;m<NM;m++)if(!gk[m]&&ic[m]&&kills_quiet(m,&x,o)){gk[m]=1;ngk++;}
    for(int v=0;v<NV;v++)if(!gf[v]&&!same(go(vers[v],&x),o)){gf[v]=1;ngf++;}
    while(cp<NCP&&used>=cps[cp]){cm[cp]=ngk;cf[cp]=ngf;cp++;}
    if(!snap&&used>=B/10){snap=1;memcpy(L10,L,sizeof L);memcpy(gk10,gk,sizeof gk);}
  }
  while(cp<NCP){cm[cp]=ngk;cf[cp]=ngf;cp++;}
  printf("{\"program\":\"%s\",\"strategy\":\"%s\",\"seed\":%d,\"inputs\":%ld,\"mut\":[",av[1],SN[st],seed,inputs);long mr_=mruns;
  for(int i=0;i<NCP;i++)printf("%s%d",i?",":"",cm[i]);printf("],\"fault\":[");for(int i=0;i<NCP;i++)printf("%s%d",i?",":"",cf[i]);printf("],\"lev\":[");
  /* live at 10%% budget, by level: how many are killed later */
  for(int l=0;l<5;l++){int a=0,b=0;for(int m=0;m<NM;m++)if(!gk10[m]&&L10[m]==l){a++;b+=gk[m];}printf("%s[%d,%d]",l?",":"",a,b);}
  printf("],\"alive\":[");int c=0;for(int m=0;m<NM;m++)if(!gk[m])printf("%s%d",c++?",":"",m);printf("],\"missed\":[");c=0;for(int v=0;v<NV;v++)if(!gf[v])printf("%s%d",c++?",":"",v);printf("],\"mruns\":%ld,\"saved\":%d,\"smut\":%d,\"sfault\":%d",mr_,nsaved,nsk,nsf);
  if(fill){int want=fill-nsaved,av_=rseen<fill?(int)rseen:fill;if(want>av_)want=av_;for(int i=0;i<want;i++){In x=resv[i];Out o=run_orig(&x);static unsigned char ic[1024];memcpy(ic,infct,NM);suite_add(&x,o,ic);}
    printf(",\"fsize\":%d,\"fmut\":%d,\"ffault\":%d",nsaved+(want>0?want:0),nsk,nsf);}
  printf("}\n");return 0;}

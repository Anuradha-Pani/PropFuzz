/* Runtime for the PropFuzz pilot: probes, bounds checks and captured output. */
#ifndef RT_H
#define RT_H
int rtB(int s,int a,int b); int rtK(int s); int rtN(int s,int a);
int rtLA(int s,int a); int rtLB(int s,int b); int rtLC(int s);
int rtC(int id,int v); int rtS(int id,int v); int rtV(int v); int rtR(int v); int rtG(int v);
int rt_idx(int i,int n); void rt_tick(void);
int rt_putc(int c); int rt_printf(const char *f,...); void rt_abort(void); void rt_exit(int c);
int rt_isalnum(int c); int get_line(char *s,int n);
#define CHK(i,n) rt_idx((int)(i),(n))
#endif

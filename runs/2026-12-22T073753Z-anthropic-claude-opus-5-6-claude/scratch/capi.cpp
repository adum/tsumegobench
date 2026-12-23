#include "solver.hpp"
extern "C" {
void* sv_new(int bits){return new Solver(bits);} 
void sv_set(void*v,int w,int h,u64 P,u64 EL,u64 key){((Solver*)v)->set(w,h,P,EL,key);} 
int sv_solve(void*v,int goal,int master,int allMode,u64 a,u64 d,u64 key,int ko,int tm,int maxd,u64 lim,int*dep,int*bm){Solver*s=(Solver*)v; s->goal=goal;s->master=master;s->allMode=allMode; St x; x.s[0]=a;x.s[1]=d;x.key=key;x.ko=ko;x.tm=tm; return s->solve(x,maxd,lim,dep,bm);} 
int sv_play(void*v,u64 a,u64 d,u64 key,int ko,int tm,int p,u64*oa,u64*od,u64*okey,int*oko){Solver*s=(Solver*)v; int m=s->master; s->master=-1; St x,n; x.s[0]=a;x.s[1]=d;x.key=key;x.ko=ko;x.tm=tm; bool ok=s->play(x,p,n); s->master=m; if(!ok) return 0; *oa=n.s[0];*od=n.s[1];*okey=n.key;*oko=n.ko; return 1;}
u64 sv_benson(void*v,u64 a,u64 d){St x; x.s[0]=a;x.s[1]=d;x.key=0;x.ko=-1;x.tm=0; return ((Solver*)v)->benson(x);} 
u64 sv_nodes(void*v){return ((Solver*)v)->nodes;}
}

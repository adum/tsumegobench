#include "solver.hpp"
#include <random>
#include <thread>
#include <mutex>
#include <chrono>
#include <set>
#include <fstream>
#include <functional>
using namespace std;
static int mode_=0; static mutex mtx; static set<u64> seen; static ofstream out; static atomic<long> nev{0},nok{0};
struct Cand{ int W,H; bool corner; u64 T,a,d; int kill; u64 open=0; };
// computes wall and playable set, handling open first-line edges
static void layout(const Cand&c,const Geo&g,u64&wall,u64&P,u64&X){ wall=g.nb(c.T)&~c.T; X=0; u64 o=c.open&wall; while(o){u64 w=o&-o;o&=o-1; int i=ctz(w),x=i%c.W,y=i/c.W; 
   auto bit=[&](int x,int y)->u64{return (x<0||y<0||x>=c.W||y>=c.H)?0:1ull<<(y*c.W+x);};
   if(y==0&&x>0){ int dir=(bit(x-1,0)&c.T)?1:-1; if(dir==-1&&!(bit(x+1,0)&c.T)) continue; if(dir==1&&(bit(x+1,0)&c.T)) continue; u64 u=bit(x,1),w2=bit(x+dir,0); if((u&c.T)||!w2||(w2&(c.T|wall))) continue; if(c.corner&&dir==-1) continue; wall&=~w; wall|=u; X|=w|w2; }
   else if(c.corner&&x==0&&y>0){ if(!(bit(0,y-1)&c.T)||(bit(0,y+1)&c.T)) continue; u64 u=bit(1,y),w2=bit(0,y+1); if((u&c.T)||!w2||(w2&(c.T|wall))) continue; wall&=~w; wall|=u; X|=w|w2; } }
  P=c.T|wall|X; }
struct Res{ double score=0; int first=-1,nw=0,len=0,uniq=0,thr=0,traps=0,wrong=0,ko=0,tree=0; };
struct Ev{ Solver sv; u64 lim; int maxd; bool bad=false; Ev():sv(18){} 
  int kill; u64 startN=0,budget=500000; function<bool()> late;
  bool win(const St&s){ if(bad) return false; if(sv.nodes-startN>budget||(late&&late())){bad=true;return false;} sv.goal=kill?0:1; sv.master=kill?1:0; sv.allMode=true; int r=sv.solve(s,maxd,lim); if(r<0||r==2){ if(r<0) bad=true; return false;} return r==1; }
  bool playx(const St&s,int p,St&n){ int m=sv.master; sv.master=kill?1:0; bool ok=sv.play(s,p,n); sv.master=m; return ok; }
  St pas(const St&s){St x=s;x.tm^=1;x.ko=-1;return x;}
  // s: opponent to move, solver winning. returns forced length; updates counters
  int rec(const St&s,int dep,Res&r){ if(dep>7){return 9;} int best=0; u64 em=sv.P&~(s.s[0]|s.s[1]); int thr=0; 
    while(em&&!bad){int p=ctz(em);em&=em-1; St n; if(!playx(s,p,n)) continue; if(win(pas(n))) continue; thr++; r.tree++; if(r.tree>60) return 9; int cnt=0,mn=99; u64 e2=sv.P&~(n.s[0]|n.s[1]); 
      while(e2){int q=ctz(e2);e2&=e2-1; St m; if(!playx(n,q,m)) continue; if(!win(m)) continue; cnt++; if(cnt<=2){Res rr=r; int l=rec(m,dep+1,rr); r.tree=rr.tree; if(cnt==1){r.uniq=rr.uniq;r.thr=rr.thr;} mn=min(mn,l);} }
      if(cnt==1) r.uniq++; r.thr++; best=max(best,1+mn); }
    return best; }
  Res eval(const Cand&c,int target){ Res r; Geo g; g.init(c.W,c.H); u64 wall,P,X; layout(c,g,wall,P,X); u64 a=c.a|wall; 
    u64 EL=g.nb(g.full&~P); for(int i=0;i<c.W*c.H;i++){int x=i%c.W,y=i/c.W; if(x==c.W-1||y==c.H-1||(!c.corner&&x==0)) EL|=1ull<<i;}
    if(c.T&EL) return r; // sealed only
    kill=c.kill; sv.set(c.W,c.H,P,EL,c.d); bad=false; startN=sv.nodes; 
    St s; s.s[0]=a;s.s[1]=c.d;s.key=c.d;s.ko=-1;s.tm=kill?0:1; 
    // legality
    u64 em=P&~(a|c.d); for(int k=0;k<2;k++){u64 t=s.s[k]; while(t){u64 ch=g.flood(t&-t,s.s[k]);t&=~ch; if(!(ch&EL)){int l=pc(g.nb(ch)&em); if(l==0) return r; if(l==1&&pc(ch)>2) return r;}}}
    if(win(pas(s))||bad) return r; if(!win(s)||bad) return r; r.score=5; 
    u64 e=em; vector<St> wr; St wst; while(e){int p=ctz(e);e&=e-1; St n; if(!playx(s,p,n)) continue; bool w=win(n); if(bad) return Res(); if(w){r.nw++; r.first=p; wst=n;} else wr.push_back(n);} 
    r.score=5+15.0/r.nw; if(r.nw>1) return r; 
    { // capture first move? penalize
      int capt=pc(s.s[kill?1:0])-pc(wst.s[kill?1:0]); if(capt>0) r.score-=6; if(capt>1) r.score-=8; }
    r.len=rec(wst,0,r); if(bad) return Res(); if(r.len>=9) {r.score=10;return r;} 
    for(auto&n:wr){ int ref=0; u64 e2=P&~(n.s[0]|n.s[1]); while(e2){int q=ctz(e2);e2&=e2-1; St m; if(!playx(n,q,m)) continue; if(!win(m)) ref++; } if(bad) return Res(); r.wrong++; if(ref==1) r.traps++; }
    int st=pc(a|c.d); double L=min(r.len,target); r.score+=12*L-6*max(0,r.len-target)+ (r.thr?16.0*r.uniq/r.thr:0)+2.0*min(r.traps,5)-0.8*max(0,st-20)-0.15*r.tree;
    int inA=pc(c.a); if(inA>3) r.score-=3*(inA-3); 
    // disconnected defenders
    int nc=0; u64 t=c.d; while(t){u64 f=t&-t; for(;;){u64 q=g.nb(f); q|=g.nb(q&~wall)&0; u64 k=(f|g.nb(f)|(((f&~g.RC)<<(c.W+1))|((f&~g.LC)<<(c.W-1))|((f&~g.LC)>>(c.W+1))|((f&~g.RC)>>(c.W-1))))&c.d; if(k==f) break; f=k;} t&=~f; nc++;} if(nc>1) r.score-=5*(nc-1);
    { u64 L1=0; for(int i=0;i<c.W*c.H;i++){int x=i%c.W,y=i/c.W; if(y==0||(c.corner&&x==0)) L1|=1ull<<i;}
      double p=0; u64 TA=c.a; u64 aw=g.flood(g.nb(wall)&c.a,c.a); u64 in=TA&~aw; int ni=pc(in); if(ni>2) p+=5*(ni-2); 
      int f1=pc((c.a|c.d)&L1); if(f1>2) p+=2.0*(f1-2); if(!mode_) p+=1.5*pc(wall&L1); if((c.a|c.d)&1&&c.corner) p+=6; 
      u64 emt=c.T&~(c.a|c.d); int rim=pc(emt&g.nb(wall)); if(rim>2) p+=1.5*(rim-2);
      int chn=0,sing=0; u64 t2=c.d; while(t2){u64 q=g.flood(t2&-t2,c.d);t2&=~q;chn++; if(pc(q)==1&&!(g.nb(q)&wall)) sing++;} if(chn>2)p+=3*(chn-2); p+=2.5*max(0,sing-1);
      int ec=0,big=0; t2=emt; while(t2){u64 q=g.flood(t2&-t2,emt);t2&=~q;ec++;big=max(big,pc(q));} if(ec>3)p+=2*(ec-3); p-=0.8*min(big,8);
      int ach=0; t2=in; while(t2){u64 q=g.flood(t2&-t2,in);t2&=~q;ach++;} p+=1.5*max(0,ach-1);
      // wall roughness: wall stones count vs T perimeter
      p+=0.5*max(0,pc(wall)-12); 
      // stones in atari at start
      for(int k=0;k<2;k++){u64 t3=s.s[k]; while(t3){u64 q=g.flood(t3&-t3,s.s[k]);t3&=~q; if(!(q&EL)&&pc(g.nb(q)&em)==1) p+=2.5;}}
      r.score-=1.3*p; }
    return r; }
};
static void show(ostream&o,const Cand&c,const Res&r){ Geo g; g.init(c.W,c.H); u64 wall,P,X; layout(c,g,wall,P,X); o<<"{\"W\":"<<c.W<<",\"H\":"<<c.H<<",\"corner\":"<<c.corner<<",\"kill\":"<<c.kill<<",\"T\":"<<c.T<<",\"a\":"<<c.a<<",\"d\":"<<c.d<<",\"X\":"<<X<<",\"open\":"<<c.open<<",\"wall\":"<<wall<<",\"first\":"<<r.first<<",\"len\":"<<r.len<<",\"uniq\":"<<r.uniq<<",\"thr\":"<<r.thr<<",\"traps\":"<<r.traps<<",\"wrong\":"<<r.wrong<<",\"tree\":"<<r.tree<<",\"stones\":"<<pc(c.a|c.d|wall)<<",\"score\":"<<r.score<<"}\n"; }
int main(int ac,char**av){ int secs=atoi(av[1]); int target=atoi(av[2]); int nth=atoi(av[3]); string fn=av[4]; u64 seed0=atoll(av[5]); int emin=atoi(av[6]),emax=atoi(av[7]); double minscore=atof(av[8]); int mode=ac>9?atoi(av[9]):0; out.open(fn); mode_=mode;
  auto t0=chrono::steady_clock::now(); auto el=[&]{return chrono::duration<double>(chrono::steady_clock::now()-t0).count();};
  vector<thread> th; for(int k=0;k<nth;k++) th.emplace_back([&,k]{ mt19937_64 R(seed0*1000+k); Ev ev; ev.lim=80000; ev.maxd=25; ev.late=[&]{return el()>secs;}; auto rnd=[&](int n){return (int)(R()%n);}; auto U=[&]{return (R()>>11)*0x1.0p-53;};
    while(el()<secs){ Cand c; c.corner=rnd(100)<70; if(c.corner){c.W=8;c.H=7;} else {c.W=10;c.H=6;} c.kill=mode?(mode==1):rnd(2); Geo g; g.init(c.W,c.H); u64 allow=0; for(int y=0;y<c.H-2;y++) for(int x=(c.corner?0:2);x<c.W-2;x++) allow|=1ull<<(y*c.W+x);
      int n=12+rnd(10); u64 T=1ull<<(c.corner?rnd(3):3+rnd(4)); while(pc(T)<n){u64 f=g.nb(T)&allow&~T; if(!f) break; int i=rnd(pc(f)); while(i--) f&=f-1; u64 b=f&-f; int y=ctz(b)/c.W; int nbc=pc(g.nb(b)&T); if(U()<0.15+0.25*nbc-(y>2?0.12*(y-2):0)) T|=b; }
      // fill holes
      { u64 wall=g.nb(T)&~T; u64 w=wall; while(w){u64 b=w&-w;w&=w-1; if(pc(g.nb(b)&T)==pc(g.nb(b))) T|=b;} }
      c.T=T; u64 wall=g.nb(T)&~T; c.a=c.d=0; u64 t=T; while(t){u64 b=t&-t;t&=t-1; double u=U(); if(g.nb(b)&wall){ if(u<0.72) c.d|=b; else if(u<0.76) c.a|=b; } else { if(u<0.12) c.d|=b; else if(u<0.24) c.a|=b; }}
      if(!mode&&rnd(100)<75) c.open=~0ull; Res cur=ev.eval(c,target); nev++; int stall=0; double Tm=4; 
      for(int it=0;it<400&&stall<120&&el()<secs;it++){ Cand m=c; int k=1+(rnd(3)==0); while(k--){ int op=rnd(10); if(!mode&&rnd(25)==0) m.open^=1ull<<rnd(m.W); if(op<8){u64 q=m.T; int i=rnd(pc(q)); while(i--) q&=q-1; u64 b=q&-q; int s=(m.d&b)?1:(m.a&b)?2:0; int ns=(s+1+rnd(2))%3; m.d&=~b;m.a&=~b; if(ns==1)m.d|=b; if(ns==2)m.a|=b;} else if(op==8){u64 f=g.nb(m.T)&allow&~m.T; if(f){int i=rnd(pc(f)); while(i--) f&=f-1; u64 b=f&-f; m.T|=b; if(rnd(3)) m.d|=b;}} else {u64 wl=g.nb(m.T)&~m.T; u64 f=g.nb(wl)&m.T; if(f&&pc(m.T)>9){int i=rnd(pc(f)); while(i--) f&=f-1; u64 b=f&-f; m.T&=~b;m.d&=~b;m.a&=~b;}} }
        int ne=pc(m.T&~(m.a|m.d));  if(ne<emin||ne>emax){ if(ne>emax+1||ne<emin-1){stall++;continue;} }
        Res r=ev.eval(m,target); nev++; if(r.score>=cur.score||U()<exp((r.score-cur.score)/Tm)){ if(r.score>cur.score) stall=0; else stall++; c=m;cur=r; } else stall++; Tm=max(0.5,Tm*0.99);
        if(r.nw==1&&r.score>=minscore&&r.len<9&&ne>=emin&&ne<=emax){ u64 h=Solver::mix(m.a^Solver::mix(m.d+m.T*3)+m.kill+m.open*0); lock_guard<mutex> l(mtx); if(seen.insert(h).second){show(out,m,r);nok++;} } }
    } });
  for(auto&t:th) t.join(); printf("evals %ld kept %ld\n",(long)nev,(long)nok); }

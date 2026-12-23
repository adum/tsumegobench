// Exact local life-and-death solver on a small window (<=64 points).
#pragma once
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <vector>
#include <string>
#include <algorithm>
typedef uint64_t u64;
static inline int ctz(u64 x){return __builtin_ctzll(x);} 
static inline int pc(u64 x){return __builtin_popcountll(x);} 
struct Geo{ int W,H; u64 full,LC,RC; 
  void init(int w,int h){W=w;H=h;full=(w*h==64)?~0ull:((1ull<<(w*h))-1);LC=RC=0;for(int y=0;y<h;y++){LC|=1ull<<(y*w);RC|=1ull<<(y*w+w-1);} }
  inline u64 nb(u64 x)const{return (((x&~RC)<<1)|((x&~LC)>>1)|(x<<W)|(x>>W))&full;}
  inline u64 flood(u64 s,u64 m)const{ s&=m; for(;;){u64 n=(s|nb(s))&m; if(n==s) return s; s=n;} }
};
enum {A=0,D=1};
struct St{ u64 s[2]; u64 key; int8_t ko; uint8_t tm; };
struct TTE{ u64 a,d,key; int8_t ko; uint8_t tm; uint8_t winD; uint8_t failD; int8_t bm; uint8_t pad; uint16_t gen; };
struct Solver{
  Geo g; u64 P,EL; // playable points; points with eternal liberty
  int goal; // 0: A captures key ; 1: D gets key pass-alive
  int master; // side that wins kos
  bool allMode; // K: all key captured(true) / any(false).  L: any key alive(true)/ all (false)
  std::vector<TTE> tt; u64 mask; uint16_t gen=0; u64 nodes=0,limit=0; bool aborted=false; bool touched=false;
  int hist[2][64];
  Solver(int bits=20){tt.resize(1ull<<bits);mask=(1ull<<bits)-1;memset(tt.data(),0,tt.size()*sizeof(TTE));}
  void newProblem(){gen++; if(!gen){memset(tt.data(),0,tt.size()*sizeof(TTE));gen=1;} memset(hist,0,sizeof hist);} 
  static u64 mix(u64 x){x^=x>>33;x*=0xff51afd7ed558ccdULL;x^=x>>33;x*=0xc4ceb9fe1a85ec53ULL;x^=x>>33;return x;}
  inline TTE* probe(const St&s){
    u64 h=mix(s.s[0]*0x9E3779B97F4A7C15ULL ^ mix(s.s[1]+0x1234567) ^ (s.key*0xD6E8FEB86659FD93ULL) ^ ((u64)(s.ko+1)<<8) ^ s.tm ^ ((u64)goal<<20)^((u64)master<<21)^((u64)allMode<<22));
    return &tt[h&mask]; }
  inline uint8_t cfg()const{return 1|(goal<<1)|(master<<2)|((int)allMode<<3);} 
  // returns false if illegal
  inline bool play(const St&s,int p,St&n)const{
    int me=s.tm,op=me^1; u64 b=1ull<<p; if((s.s[0]|s.s[1])&b) return false; if(!(P&b)) return false; if(p==s.ko) return false;
    n=s; n.s[me]|=b; u64 occ=n.s[0]|n.s[1]; u64 em=P&~occ; u64 adj=g.nb(b)&n.s[op]; u64 cap=0;
    while(adj){u64 c=g.flood(adj&-adj,n.s[op]); adj&=~c; if(!(c&EL)&&!(g.nb(c)&em)) cap|=c;}
    n.s[op]&=~cap; em|=cap; u64 own=g.flood(b,n.s[me]); if(!(own&EL)&&!(g.nb(own)&em)) return false;
    n.ko=-1; if(cap&&pc(cap)==1&&own==b&&!(own&EL)&&pc(g.nb(own)&em)==1) n.ko=ctz(cap);
    if(op==D) n.key&=~cap; n.tm=op; if(n.tm==master) n.ko=-1; return true; }
  // Benson pass-alive D stones
  u64 benson(const St&s)const{
    u64 d=s.s[D],a=s.s[A]; u64 esc=0; u64 ch[40]; int nc=0; u64 t=d;
    while(t){u64 c=g.flood(t&-t,d); t&=~c; if(c&EL) esc|=c; else if(nc<40) ch[nc++]=c;}
    u64 rg[40]; int nr=0; t=P&~d; while(t){u64 c=g.flood(t&-t,P&~d); t&=~c; if(!(c&EL)&&nr<40) rg[nr++]=c;}
    if(nr<2) return esc; u64 chlib[40]; for(int i=0;i<nc;i++) chlib[i]=g.nb(ch[i]);
    bool alive[40],rok[40]; for(int i=0;i<nc;i++)alive[i]=true; for(int j=0;j<nr;j++)rok[j]=true;
    bool ch2=true; while(ch2){ch2=false; for(int i=0;i<nc;i++) if(alive[i]){int v=0; for(int j=0;j<nr;j++) if(rok[j]&&!((rg[j]&~a)&~chlib[i])) v++; if(v<2){alive[i]=false;ch2=true; for(int j=0;j<nr;j++) if(rok[j]&&(g.nb(rg[j])&ch[i])) rok[j]=false; }}}
    u64 r=esc; for(int i=0;i<nc;i++) if(alive[i]) r|=ch[i]; return r; }
  // terminal: 1 goal player wins, -1 loses (exhaustive), 0 none
  inline int terminal(const St&s)const{
    if(goal==0){ if(allMode){ if(!s.key) return 1; if(benson(s)&s.key) return -1; }
      else { if(s.key!=key0) return 1; if((benson(s)&s.key)==s.key) return -1; } }
    else { if(allMode){ if(!s.key) return -1; if(benson(s)&s.key) return 1; }
      else { if(s.key!=key0) return -1; if((benson(s)&s.key)==s.key) return 1; } }
    return 0; }
  u64 key0;
  // win within d plies for goal player
  bool search(const St&s,int d,int*bm=nullptr){
    if(aborted) return false; if(++nodes>limit){aborted=true;return false;}
    int t=terminal(s); if(t>0) return true; if(t<0) return false;
    if(d<=0){touched=true;return false;}
    TTE*e=probe(s); bool hit=e->gen==gen&&e->a==s.s[0]&&e->d==s.s[1]&&e->key==s.key&&e->ko==s.ko&&e->tm==s.tm&&e->pad==cfg(); int tm=-1;
    if(hit){ tm=e->bm; if(e->winD<=d){if(bm)*bm=e->bm;return true;} if(e->failD==255){if(bm)*bm=e->bm;return false;} if(e->failD>=d){touched=true;if(bm)*bm=e->bm;return false;} }
    int me=s.tm; bool mine=(me==(goal==0?A:D)); u64 em=P&~(s.s[0]|s.s[1]); int mv[65],sc[65],n=0;
    u64 near=g.nb(s.s[0]|s.s[1]);
    // atari points
    u64 cp=0; {u64 o=s.s[me^1]; while(o){u64 c=g.flood(o&-o,s.s[me^1]); o&=~c; if(!(c&EL)){u64 l=g.nb(c)&em; if(pc(l)==1) cp|=l;}} o=s.s[me]; while(o){u64 c=g.flood(o&-o,s.s[me]); o&=~c; if(!(c&EL)){u64 l=g.nb(c)&em; if(pc(l)==1) cp|=l;}}}
    while(em){int p=ctz(em); em&=em-1; mv[n]=p; sc[n]=hist[me][p]+((cp>>p&1)?100000:0)+((near>>p&1)?0:-50)+(p==tm?10000000:0); n++;}
    if(!mine){mv[n]=64; sc[n]=(tm==64)?10000000:-1000000; n++;}
    bool saved=touched; touched=false; bool res=!mine; int best=-1; 
    for(int i=0;i<n;i++){ int b=i; for(int j=i+1;j<n;j++) if(sc[j]>sc[b]) b=j; std::swap(sc[i],sc[b]); std::swap(mv[i],mv[b]); St x; 
      if(mv[i]==64){x=s;x.tm^=1;x.ko=-1;} else if(!play(s,mv[i],x)) continue;
      bool w=search(x,d-1); if(aborted) return false;
      if(mine&&w){res=true;best=mv[i];break;} if(!mine&&!w){res=false;best=mv[i];break;} }
    bool tl=touched; touched=saved||tl; if(best>=0&&best<64){hist[me][best]+=d*d; if(hist[me][best]>90000) for(int k=0;k<64;k++) hist[me][k]/=2;}
    e=probe(s); bool same=e->gen==gen&&e->a==s.s[0]&&e->d==s.s[1]&&e->key==s.key&&e->ko==s.ko&&e->tm==s.tm&&e->pad==cfg();
    if(!same){e->gen=gen;e->a=s.s[0];e->d=s.s[1];e->key=s.key;e->ko=s.ko;e->tm=s.tm;e->pad=cfg();e->winD=255;e->failD=0;e->bm=-1;}
    if(res){ if(d<e->winD) e->winD=d; if(mine) e->bm=best; }
    else { int f=(!tl)?255:d; if(f>e->failD) e->failD=f; if(!mine) e->bm=best; }
    if(bm)*bm=best; return res; }
  // returns 1 win,0 fail exhaustive,2 fail at depth cap,-1 aborted ; depth in *dep
  int solve(St s,int maxd,u64 lim,int*dep=nullptr,int*bm=nullptr){
    if(s.tm==master) s.ko=-1; limit=nodes+lim; aborted=false; key0=s.key?keyInit:keyInit; 
    for(int d=1;d<=maxd;d+=2){ touched=false; int b=-1; bool w=search(s,d,&b); if(aborted) return -1; if(bm)*bm=b; if(dep)*dep=d; if(w) return 1; if(!touched) return 0; }
    return 2; }
  u64 keyInit=0;
  void set(int w,int h,u64 P_,u64 EL_,u64 key){g.init(w,h);P=P_;EL=EL_;keyInit=key;newProblem();}
};

import ctypes, re, os, sys
L=ctypes.CDLL(os.path.join(os.path.dirname(os.path.abspath(__file__)),'bin/libsv.dylib'))
u64=ctypes.c_uint64; I=ctypes.c_int; VP=ctypes.c_void_p
L.sv_new.restype=VP; L.sv_new.argtypes=[I]
L.sv_set.argtypes=[VP,I,I,u64,u64,u64]
L.sv_solve.argtypes=[VP,I,I,I,u64,u64,u64,I,I,I,u64,ctypes.POINTER(I),ctypes.POINTER(I)]
L.sv_play.argtypes=[VP,u64,u64,u64,I,I,I]+[ctypes.POINTER(u64)]*3+[ctypes.POINTER(I)]
L.sv_benson.restype=u64; L.sv_benson.argtypes=[VP,u64,u64]
L.sv_nodes.restype=u64; L.sv_nodes.argtypes=[VP]
def parse(txt):
    """returns tree: node={'props':{k:[v]}, 'ch':[..]}"""
    i=0;n=len(txt)
    def seq(i):
        # at '('
        assert txt[i]=='('; i+=1; first=None;cur=None
        while True:
            c=txt[i]
            if c.isspace(): i+=1
            elif c==';':
                i+=1; nd={'props':{},'ch':[]}
                last=None
                while True:
                    while txt[i].isspace(): i+=1
                    if txt[i].isupper():
                        j=i
                        while txt[j].isupper() or txt[j].islower(): j+=1
                        k=txt[i:j]; i=j; last=k; nd['props'].setdefault(k,[])
                    elif txt[i]=='[':
                        i+=1; v=''
                        while txt[i]!=']':
                            if txt[i]=='\\': i+=1
                            v+=txt[i]; i+=1
                        i+=1; nd['props'][last].append(v)
                    else: break
                if cur is None: first=nd
                else: cur['ch'].append(nd)
                cur=nd
            elif c=='(':
                sub,i=seq(i); cur['ch'].append(sub)
            elif c==')': return first,i+1
            else: raise ValueError((c,i))
    while txt[i]!='(': i+=1
    r,_=seq(i); return r
def xy(s): return (ord(s[0])-97,ord(s[1])-97)
def sg(p): return chr(97+p[0])+chr(97+p[1])
def human(p): return 'ABCDEFGHJKLMNOPQRST'[p[0]]+str(19-p[1])
class Pos:
    """window position on 19x19 real board. D=defender colour char"""
    def __init__(s,B,W,defender,key=None,win=None,steps=3,extra=(),bits=20):
        s.B=set(B);s.W=set(W);s.dc=defender
        Dst=s.B if defender=='B' else s.W; Ast=s.W if defender=='B' else s.B
        s.Dst=Dst;s.Ast=Ast
        key=set(key) if key else set(Dst)
        # playable empties: BFS from D stones through non-A points
        dist={p:0 for p in Dst if p in key or True}; q=list(dist)
        for p in q:
            for n in nbs(p):
                if n in dist or n in Ast: continue
                e=dist[p]+1 if n not in Dst else 0
                if e>steps: continue
                dist[n]=e;q.append(n)
        R={p for p in dist if p not in Dst}|set(extra); s.R=R
        al=R|Dst|Ast
        if win is None:
            core=R|Dst; x0=max(0,min(p[0] for p in core)-1);x1=min(18,max(p[0] for p in core)+1);y0=max(0,min(p[1] for p in core)-1);y1=min(18,max(p[1] for p in core)+1); win=(x0,y0,x1-x0+1,y1-y0+1)
        s.x0,s.y0,s.w,s.h=win; assert s.w*s.h<=64,('window',win)
        s.key=s.mask(key)
        s.a0=s.mask(Ast);s.d0=s.mask(Dst)
        P=0;EL=0
        for i in range(s.w*s.h):
            p=s.pt(i)
            if p in R or p in Dst or p in Ast: P|=1<<i
        for i in range(s.w*s.h):
            for n in nbs(s.pt(i)):
                j=s.ix(n)
                if j is None:
                    EL|=1<<i   # neighbour outside window -> eternal liberty
                elif not (P>>j)&1: EL|=1<<i
        s.P=P;s.EL=EL
        s.sv=L.sv_new(bits); L.sv_set(s.sv,s.w,s.h,P,EL,s.key)
        s.maxd=41; s.lim=200_000_000
    def pt(s,i): return (s.x0+i%s.w,s.y0+i//s.w)
    def ix(s,p):
        x,y=p[0]-s.x0,p[1]-s.y0
        return y*s.w+x if 0<=x<s.w and 0<=y<s.h else None
    def mask(s,pts):
        m=0
        for p in pts:
            i=s.ix(p)
            if i is not None: m|=1<<i
        return m
    def root(s,tm): # tm 'B'/'W'
        return (s.a0,s.d0,s.key,-1,1 if tm==s.dc else 0)
    def play(s,st,i):
        a,d,k,ko=u64(),u64(),u64(),I()
        if not L.sv_play(s.sv,*st,i,a,d,k,ko): return None
        return (a.value,d.value,k.value,ko.value,st[4]^1)
    def pas(s,st): return (st[0],st[1],st[2],-1,st[4]^1)
    def q(s,st,goal,master,allm=1,maxd=None,lim=None):
        dep,bm=I(),I()
        r=L.sv_solve(s.sv,goal,master,allm,*st,maxd or s.maxd,lim or s.lim,dep,bm)
        return r,dep.value,bm.value
    def val(s,st,allm=1):
        """outcome class from D's view: 'dead','ko','seki','alive' ; '?' if unresolved"""
        r=s.q(st,0,1,allm)
        if r[0]==1: return 'dead'
        if r[0]==-1: return '?'
        l=s.q(st,1,0,allm)
        if l[0]==1: return 'alive'
        k=s.q(st,0,0,allm)
        if k[0]==1: return 'ko'
        l2=s.q(st,1,1,allm)
        if l2[0]==1: return 'seki/ko'
        return 'seki'
    def moves(s,st):
        o=[]
        for i in range(s.w*s.h):
            if (s.P>>i)&1 and not ((st[0]|st[1])>>i)&1:
                n=s.play(st,i)
                if n: o.append((i,n))
        return o
    def show(s,st=None,marks={}):
        st=st or s.root('B'); out=[]
        dch='X' if s.dc=='B' else 'O'; ach='O' if s.dc=='B' else 'X'
        out.append('   '+' '.join('ABCDEFGHJKLMNOPQRST'[s.x0+x] for x in range(s.w)))
        for y in range(s.h):
            r='%2d '%(19-s.y0-y)
            for x in range(s.w):
                i=y*s.w+x
                c=dch if st[1]>>i&1 else ach if st[0]>>i&1 else marks.get(i,('.' if s.P>>i&1 else ','))
                r+=c+' '
            out.append(r)
        return '\n'.join(out)
def nbs(p):
    x,y=p
    return [(a,b) for a,b in((x+1,y),(x-1,y),(x,y+1),(x,y-1)) if 0<=a<19 and 0<=b<19]
def load(path):
    t=parse(open(path).read()); pr=t['props']
    B=[xy(v) for v in pr.get('AB',[])];W=[xy(v) for v in pr.get('AW',[])]
    c=t['ch'][0]['props']; first='B' if 'B' in c else 'W'
    return t,B,W,first

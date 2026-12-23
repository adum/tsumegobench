"""Independent check: full state enumeration + retrograde analysis, own go rules, no shared code with the C++ solver.
usage: brute.py NAME  -> winning first moves under worst-case ko for the solver"""
import sys,time
sys.setrecursionlimit(10000)
CO='ABCDEFGHJKLMNOPQRST'
L=open(f'p/{sys.argv[1]}.pos').read().rstrip('\n').split('\n'); hd=dict(t.split('=') for t in L[0].split()); LIM=int(sys.argv[2]) if len(sys.argv)>2 else 1500000
x0,y0=[int(v)-1 for v in hd.get('at','1,1').split(',')]
cell={}
for y,r in enumerate(L[1:]):
    for x,c in enumerate(r[::2]):
        if c in 'XO.': cell[(x0+x,y0+y)]=c
pts=sorted(cell); ID={p:i for i,p in enumerate(pts)}; N=len(pts)
def nb(p): return [(p[0]+a,p[1]+b) for a,b in((1,0),(-1,0),(0,1),(0,-1)) if 0<=p[0]+a<19 and 0<=p[1]+b<19]
adj=[[ID[q] for q in nb(p) if q in ID] for p in pts]; free=[any(q not in ID for q in nb(p)) for p in pts]
name=[CO[p[0]]+str(19-p[1]) for p in pts]
start=''.join({'X':'X','O':'O','.':'.'}[cell[p]] for p in pts); dc='X' if hd['def']=='B' else 'O'; ac='O' if dc=='X' else 'X'
fc='X' if hd['first']=='B' else 'O'; kill=fc!=dc; key=[i for i in range(N) if start[i]==dc]
def group(b,i):
    c=b[i];s=[i];seen={i};lib=False
    for a in s:
        if free[a]: lib=True
        for q in adj[a]:
            if b[q]=='.': lib=True
            elif b[q]==c and q not in seen: seen.add(q);s.append(q)
    return seen,lib
def play(b,i,c,ko):
    if b[i]!='.' or i==ko: return None
    o='O' if c=='X' else 'X'; l=list(b); l[i]=c; cap=set()
    for q in adj[i]:
        if l[q]==o and q not in cap:
            g,lib=group(l,q)
            if not lib: cap|=g
    for q in cap: l[q]='.'
    g,lib=group(l,i)
    if not lib: return None
    nk=-1
    if len(cap)==1 and len(g)==1 and not free[i] and sum(l[q]=='.' for q in adj[i])==1: nk=next(iter(cap))
    return ''.join(l),cap,nk
# key tracked: tuple of still-uncaptured original defenders as a bitmask. Kill goal: mask==0.
# solver is attacker (kill) or defender (live). The OPPONENT is ko master (may retake at once).
opp=dc if kill else ac; solver=fc
def norm(tm,ko): return -1 if tm==opp else ko
def two_eyes(b):  # defender pass-alive (simple Benson, own code)
    regs=[];seen=set()
    for i in range(N):
        if b[i]!=dc and i not in seen:
            s=[i];r={i};out=free[i]
            for a in s:
                for q in adj[a]:
                    if b[q]!=dc and q not in r: r.add(q);s.append(q);out=out or free[q]
            seen|=r
            if not out: regs.append(r)
    ch=[];seen=set()
    for i in range(N):
        if b[i]==dc and i not in seen:
            g,_=group(b,i); seen|=g; ch.append(g)
    alive=list(range(len(ch))); R=list(range(len(regs)))
    while True:
        def vit(c,r): return all(any(q in ch[c] for q in adj[p]) for p in regs[r] if b[p]=='.')
        na=[c for c in alive if any(free[p] for p in ch[c]) or sum(vit(c,r) for r in R)>=2]
        nr=[r for r in R if not any(b[q]==dc and not any(q in ch[c] for c in na) for p in regs[r] for q in adj[p])]
        if na==alive and nr==R: break
        alive,R=na,nr
    s=set()
    for c in alive: s|=ch[c]
    return s
KM=sum(1<<i for i in key)
def term(b,m):
    if m==0: return 'D'      # all original defenders captured
    s=two_eyes(b)
    if any(m>>i&1 for i in s): return 'L'
    return None
def succ(st):
    b,m,tm,ko=st; o='O' if tm=='X' else 'X'; r=[]
    for i in range(N):
        q=play(b,i,tm,ko)
        if q:
            nb_,cap,nk=q; mm=m
            if tm==ac:
                for c in cap: mm&=~(1<<c)
            r.append((i,(nb_,mm,o,norm(o,nk))))
    if tm==opp: r.append((None,(b,m,o,-1)))
    return r
t0=time.time(); root=(start,KM,fc,-1); idx={root:0}; order=[root]; suc=[]; val=[]
for s in order:
    t=term(s[0],s[1])
    if t: val.append(1 if (t=='D')==kill else -1); suc.append(()); continue
    val.append(0); l=[]
    for i,n in succ(s):
        if n not in idx: idx[n]=len(order); order.append(n)
        l.append(idx[n])
    suc.append(tuple(l))
    if len(order)>LIM: print(sys.argv[1],'too many states',len(order)); sys.exit()
# retrograde: win set for the solver
M=len(order); pred=[[] for _ in range(M)]; cnt=[len(s) for s in suc]
for i,s in enumerate(suc):
    for j in s: pred[j].append(i)
q=[i for i in range(M) if val[i]==1]; win=[v==1 for v in val]
for i in q:
    for p in pred[i]:
        if win[p] or val[p]==-1: continue
        if order[p][2]==solver: win[p]=True;q.append(p)
        else:
            cnt[p]-=1
            if cnt[p]==0: win[p]=True;q.append(p)
print(sys.argv[1],'KILL' if kill else 'LIVE','states',M,'winning first moves:',[name[i] for i,n in succ(root) if win[idx[n]]],'%.0fs'%(time.time()-t0))

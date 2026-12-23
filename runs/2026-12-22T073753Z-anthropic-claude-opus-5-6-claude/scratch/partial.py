# for each problem: does any 'wrong' first move still capture (kill) / fail to save (live) the MAIN chain?
import sys
from tool import *
def comps(S):
    S=set(S);o=[]
    while S:
        s=[S.pop()];c=set(s)
        for a in s:
            for b in nbs(a):
                if b in S: S.discard(b);c.add(b);s.append(b)
        o.append(c)
    return sorted(o,key=len,reverse=True)
nm=sys.argv[1]; B,W,E,first,d=readpos(f'p/{nm}.pos'); Ds=B if d=='B' else W
cs=comps(Ds); out=[nm,'chains',[len(c) for c in cs]]
base=XPos(B,W,E,d); st=base.root(first); kill=first!=d
g={human(base.pt(i)) for i,n in base.moves(st) if (base.q(n,0,1)[0]==1 if kill else base.q(n,1,0)[0]==1)}
out.append(f'winning {g}')
for c in cs[:3]:
    p=XPos(B,W,E,d,key=c); s=p.root(first); r=[]
    for i,n in p.moves(s):
        ok=p.q(n,0,1)[0]==1 if kill else p.q(n,1,0)[0]==1
        if ok: r.append(human(p.pt(i)))
    out.append(f"chain {human(min(c))}x{len(c)}: {'captured' if kill else 'alive'} after {r}")
print(' | '.join(map(str,out)))

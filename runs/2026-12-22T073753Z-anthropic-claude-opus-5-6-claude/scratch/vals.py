import sys
from tool import *
nm=sys.argv[1]; B,W,E,first,d=readpos(f'p/{nm}.pos'); p=XPos(B,W,E,d); p.lim=8_000_000
for q in sys.argv[2:]:
    st=p.root(first); bad=None
    for m in q.split():
        n=p.pas(st) if m=='pass' else p.play(st,p.ix(unhuman(m)))
        if n is None: bad=m;break
        st=n
    if bad: print(nm,q,'=> ILLEGAL at',bad); continue
    r=defaultdict(list)
    for i,n in p.moves(st): r[p.val(n)].append(human(p.pt(i)))
    print(nm,'|',q,'=>',p.val(st),'| next:',dict(r)); 
    if '-s' in sys.argv[0:1]: print(p.show(st))

import sys
from finish import *
nm=sys.argv[1]; d=F(f'p/{nm}.pos',[9],0,0); d.p.lim=4_000_000
for q in sys.argv[2:]:
    st=d.st
    for m in q.split(): st=d.p.play(st,d.p.ix(unhuman(m)))
    l=d.koline(st,7); print(nm,q,'->',' '.join(d.h(i) for i in l) if l else None,flush=True)

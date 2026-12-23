"""pick.py lo-hi file idx=name [idx=name ...]  : export listing entries (same order as view.py 60) to p/name.pos"""
import sys,json
from view import rows,diverse
lo,hi=(int(v) for v in sys.argv[1].split('-')); cs=[]
for l in open(sys.argv[2]):
    try: cs.append(json.loads(l))
    except ValueError: pass
cs=[c for c in cs if lo<=c['len']<=hi]; cs.sort(key=lambda c:-c['score']); cs=diverse(cs,60)
for a in sys.argv[3:]:
    i,n=a.split('='); c=cs[int(i)]
    r=[x.replace(',','.').rstrip() for x in rows(c,False)]
    while not r[-1]: r.pop()
    first='W' if c['kill'] else 'B'
    at='1,1' if c['corner'] else '6,1'
    open(f'p/{n}.pos','w').write(f'first={first} def=B at={at}\n'+'\n'.join(r)+'\n')
    print(n,first); print('\n'.join(r))

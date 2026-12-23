import sys,time
from golib import *
from multiprocessing import Pool
def has(n): return 'RIGHT' in ''.join(n['props'].get('C',[])) or any(has(c) for c in n['ch'])
def run(job):
    f,defn,k=job; o=[]
    t,B,W,first=load(f'../inputs/examples/gp-{f}.sgf')
    try: p=Pos(B,W,defn,**k)
    except AssertionError as e: return f'{f} window too big {e}'
    p.maxd=27; p.lim=6_000_000; st=p.root(first); t0=time.time(); r={}
    right=[human(xy(list(c['props'].get('B',[])+c['props'].get('W',[]))[0])) for c in t['ch'] if has(c)]
    for i,n in p.moves(st): r.setdefault(p.val(n),[]).append(human(p.pt(i)))
    return '\n'.join([f'{f} first {first} def {defn} empties {len(p.R)}',p.show(st),f'{r} RIGHT:{right} pass:{p.val(p.pas(st))} {time.time()-t0:.1f}s {L.sv_nodes(p.sv)/1e6:.1f}M',''])
if __name__=='__main__':
    jobs=[('36582','B',{}),('18843','B',{}),('28281','B',dict(steps=1)),('10507','W',dict(steps=2)),('53750','W',dict(steps=1)),('1311','W',dict(steps=1)),('32711','B',dict(steps=1)),('38368','B',dict(steps=1)),('16482','B',dict(steps=1)),('5922','B',dict(steps=1)),('5973','B',dict(steps=1))]
    with Pool(7) as P:
        for r in P.imap_unordered(run,jobs): print(r,flush=True)

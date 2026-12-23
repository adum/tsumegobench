"""Analysis helper.
usage: tool.py show FILE.pos            -> position + value of every first move
       tool.py line FILE.pos mv mv ...  -> value of every move after a sequence
       tool.py sgf FILE.sgf [defender]  -> verify an SGF tree
.pos: text diagram, first line: 'first=B|W def=B|W at=XCOL,YROW(1-based from left/top) [ext=pt,pt]'
 rows with X (black) O (white) . (playable empty) , or space (outside)
"""
import sys
from golib import *
from collections import defaultdict
CO='ABCDEFGHJKLMNOPQRST'
def unhuman(s): return (CO.index(s[0].upper()),19-int(s[1:]))
def readpos(path):
    L_=open(path).read().rstrip('\n').split('\n'); hd=dict(t.split('=') for t in L_[0].split())
    x0,y0=[int(v)-1 for v in hd.get('at','1,1').split(',')]
    B,W,E=[],[],[]
    for y,r in enumerate(L_[1:]):
        for x,c in enumerate(r[::2]):
            p=(x0+x,y0+y)
            if c=='X':B.append(p)
            elif c=='O':W.append(p)
            elif c=='.':E.append(p)
    return B,W,E,hd['first'],hd['def']
class XPos(Pos):
    """explicit playable set E"""
    def __init__(s,B,W,E,defender,key=None,bits=20):
        s.B,s.W=set(B),set(W); s.dc=defender
        s.Dst=s.B if defender=='B' else s.W; s.Ast=s.W if defender=='B' else s.B
        R=set(E); s.R=R; key=set(key) if key else set(s.Dst)
        core=R|s.Dst
        x0=max(0,min(p[0] for p in core)-1);x1=min(18,max(p[0] for p in core)+1);y0=max(0,min(p[1] for p in core)-1);y1=min(18,max(p[1] for p in core)+1)
        s.x0,s.y0,s.w,s.h=x0,y0,x1-x0+1,y1-y0+1; assert s.w*s.h<=64,(s.w,s.h)
        s.key=s.mask(key); s.a0=s.mask(s.Ast); s.d0=s.mask(s.Dst); P=EL=0
        occ=R|s.B|s.W
        for i in range(s.w*s.h):
            if s.pt(i) in occ: P|=1<<i
        for i in range(s.w*s.h):
            for n in nbs(s.pt(i)):
                j=s.ix(n)
                if j is None or not (P>>j)&1: EL|=1<<i
        s.P=P;s.EL=EL;s.sv=L.sv_new(bits);L.sv_set(s.sv,s.w,s.h,P,EL,s.key); s.maxd=33;s.lim=12_000_000
def report(p,st,first):
    r=defaultdict(list)
    for i,n in p.moves(st): r[p.val(n)].append(human(p.pt(i)))
    return dict(r)
if __name__=='__main__':
    cmd=sys.argv[1]
    if cmd in('show','line'):
        B,W,E,first,d=readpos(sys.argv[2]); p=XPos(B,W,E,d); st=p.root(first)
        for m in sys.argv[3:]:
            if m=='pass': st=p.pas(st); continue
            n=p.play(st,p.ix(unhuman(m))); assert n,('illegal',m); st=n
        print(p.show(st)); tm=p.dc if st[4]==1 else ('W' if p.dc=='B' else 'B')
        print('to move',tm,'defender',p.dc,'now(value if passes):',p.val(p.pas(st)))
        for k,v in report(p,st,first).items(): print('  ',k,' '.join(v))

"""verify.py NN [steps] : independent check of ../outputs/problem-NN.sgf, straight from the SGF.
Playable region = every empty point reachable from the defending group within `steps` empty steps.
Reports: structure, legality, status of every leaf, missing correct solver moves, unanswered threats, weak walls."""
import sys
from golib import *
sys.setrecursionlimit(4000)
def main(nn,steps):
    path=f'../outputs/problem-{nn}.sgf'; txt=open(path).read(); t,B,W,first=load(path); err=[];note=[]
    assert 'SZ' in t['props'] and t['props']['SZ']==['19'] and 'C' not in t['props']
    assert len(B)==len(set(B)) and len(W)==len(set(W)) and not set(B)&set(W)
    man={l.split()[2]:l.split() for l in open('buildall.sh') if l.startswith('python3 build.py')} if False else {}
    for l in open('buildall.sh'):
        q=l.split()
        if len(q)>=5 and q[1]=='build.py': man[q[3]]=(q[2],int(q[4]),'swap' in q[5:])
    nm,k,swap=man[nn]
    from tool import readpos
    from draft import Dr
    b0,w0,e0,f0,d0=readpos(f'p/{nm}.pos'); dfn=d0 if not swap else ('W' if d0=='B' else 'B')
    def sy(p):
        x,y=p
        if k&1: x=18-x
        if k&2: y=18-y
        if k&4: x,y=y,x
        return x,y
    kill=first!=dfn; occ=set(B)|set(W); reg={sy(p) for p in e0}-occ; fr=reg
    base=set(reg)
    for _ in range(steps):
        fr={q for p in fr for q in nbs(p) if q not in occ and q not in reg}; reg|=fr
    from tool import XPos
    D_=set(B) if dfn=='B' else set(W); A_=set(W) if dfn=='B' else set(B)
    p=XPos(B,W,reg,dfn); p.maxd=33; p.lim=6_000_000; print('added outside points:',len(reg)-len(base))
    n=[0,0,0]; mx=[0]; memo={}
    def win(s):
        if s not in memo:
            r=p.q(s,0,1) if kill else p.q(s,1,0); memo[s]=(r[0]==1)
            if r[0]==-1: note.append('node limit hit')
        return memo[s]
    def mv(nd):
        c=[k for k in nd['props'] if k in 'BW']; assert len(c)==1; return c[0],xy(nd['props'][c[0]][0])
    def right(nd): return 'RIGHT' in ''.join(nd['props'].get('C',[]))
    def has(nd): return right(nd) or any(has(c) for c in nd['ch'])
    def h(path): return ' '.join(human(q) for q in path)
    def walk(nd,s,path,solver,good):
        """nd just played giving s. solver=True if the solver made this move. good=True if still on a correct path"""
        n[0]+=1; mx[0]=max(mx[0],len(path))
        if not nd['ch']:
            if right(nd):
                n[1]+=1
                if not solver: err.append('RIGHT leaf on opponent move '+h(path))
                w=win(s)
                if not w: err.append('FALSE RIGHT '+h(path)+' => '+p.val(s))
            else:
                n[2]+=1
                if solver: err.append('wrong line ends on solver move '+h(path))
                if win(s): err.append('WRONG leaf is actually winning '+h(path))
            return
        if right(nd): err.append('RIGHT on inner node '+h(path))
        ch={mv(c)[1]:c for c in nd['ch']}
        assert len(ch)==len(nd['ch']),('dup child',h(path))
        if solver:
            if win(s):   # opponent to move, solver winning: list missing threats
                if not has(nd): err.append('winning solver move marked wrong '+h(path))
                th=[(i,m) for i,m in p.moves(s) if not win(p.pas(m))]
                ms=[human(p.pt(i)) for i,m in th if p.pt(i) not in ch]
                if ms: note.append('unlisted threats after '+h(path)+' : '+' '.join(ms))
            elif has(nd): err.append('losing solver move leads to RIGHT '+h(path))
        else:
            good_=[(i,m) for i,m in p.moves(s) if win(m)]; ms=[human(p.pt(i)) for i,m in good_ if p.pt(i) not in ch]
            if ms: err.append('MISSING correct solver moves after '+h(path)+' : '+' '.join(ms))
            for c in nd['ch']:
                if not has(c) and p.ix(mv(c)[1]) in [i for i,_ in good_]: err.append('correct solver move marked wrong '+h(path)+' '+human(mv(c)[1]))
        for c in nd['ch']:
            col,q=mv(c); assert col!=mv(nd)[0]; i=p.ix(q); assert i is not None,('outside window',human(q))
            m=p.play(s,i);
            if m is None: err.append('ILLEGAL '+h(path+[q])); continue
            walk(c,m,path+[q],not solver,good)
    s0=p.root(first); print(p.show(s0)); print('first',first,'defender',dfn,'KILL' if kill else 'LIVE','region',len(p.R),'steps',steps)
    ch={mv(c)[1]:c for c in t['ch']}; assert len(ch)==len(t['ch'])
    g=[human(p.pt(i)) for i,m in p.moves(s0) if win(m)]; acc=[human(mv(c)[1]) for c in t['ch'] if has(c)]
    print('winning first moves (solver):',g,'accepted:',acc,'| if solver passes:',p.val(p.pas(s0)))
    if set(g)!=set(acc): err.append('FIRST MOVE SET MISMATCH')
    ms=[human(p.pt(i)) for i,m in p.moves(s0) if p.pt(i) not in ch]; print('first moves not in tree (all fail):',ms)
    for c in t['ch']:
        col,q=mv(c); assert col==first; assert p.ix(q) is not None,human(q); m=p.play(s0,p.ix(q))
        if m is None: err.append('ILLEGAL first '+human(q)); continue
        walk(c,m,[q],True,True)
    # walls: attacker chains and their outside liberties
    left=set(A_)
    while left:
        s=[left.pop()];c=set(s)
        for a in s:
            for b in nbs(a):
                if b in left: left.discard(b);c.add(b);s.append(b)
        lib={b for a in c for b in nbs(a) if b not in A_ and b not in D_}; out=lib-p.R
        if len(out)<3 and out: note.append(f'wall chain {human(min(c))}({len(c)}) outside liberties {len(out)} total {len(lib)}')
    print('nodes',n[0]+1,'maxdepth',mx[0],'RIGHT leaves',n[1],'wrong leaves',n[2]); print('ERRORS:',err or 'none');
    for x in dict.fromkeys(note): print('  note:',x)
main(sys.argv[1],int(sys.argv[2]) if len(sys.argv)>2 else 2)

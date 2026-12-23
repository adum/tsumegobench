"""draft.py NAME : solver-driven draft tree for p/NAME.pos -> t/NAME.tree
indent = depth; '+' marks RIGHT ; '#text' comment.
Correct lines: every opponent threat, every winning solver reply, until no threat is left.
Wrong solver moves (first move, and near-miss replies): best refutation, extended while solver still has real threats.
"""
import sys,os
from tool import *
class Dr:
    def __init__(s,path):
        B,W,E,first,d=readpos(path); s.p=XPos(B,W,E,d); s.first=first; s.kill=first!=d; s.st=s.p.root(first); s.memo={}
    def win(s,st):
        k=st
        if k not in s.memo: s.memo[k]=(s.p.q(st,0,1)[0]==1) if s.kill else (s.p.q(st,1,0)[0]==1)
        return s.memo[k]
    def val(s,st): return s.p.val(st)
    def h(s,i): return human(s.p.pt(i))
    def threats(s,st): # opponent to move, solver winning
        return [(i,n) for i,n in s.p.moves(st) if not s.win(s.p.pas(n))]
    def wins(s,st): return [(i,n) for i,n in s.p.moves(st) if s.win(n)]
    def near(s,i,j):
        a,b=s.p.pt(i),s.p.pt(j); return abs(a[0]-b[0])+abs(a[1]-b[1])
    def sthreats(s,st): # solver to move, failing: moves that would succeed if opponent passed
        return [(i,n) for i,n in s.p.moves(st) if s.win(s.p.pas(n))]
    def refs(s,n): return [(j,m) for j,m in s.p.moves(n) if not s.win(m)]
    def rank(s,m): # opponent's result, high is better for opponent
        v=s.val(m); o={'alive':4,'seki':3,'seki/ko':2,'ko':1,'dead':0,'?':0} if s.kill else {'dead':4,'ko':1,'seki':1,'seki/ko':1,'alive':0,'?':0}
        return o[v],v
    def fail(s,n,dep,ind,out,maxd):
        """solver just made a wrong move giving n (opponent to move): show best refutation"""
        r=[]
        if not s.refs(n): out.append(ind+'PASS  # opponent can ignore'); return
        for j,m in s.refs(n):
            k,v=s.rank(m); r.append((-k,len(s.sthreats(m)),j,m,v))
        r.sort(key=lambda t:t[:3]); best=r[0]
        out.append(ind+s.h(best[2])+('  # '+best[4] if best[4] not in('dead','alive') else ''))
        if dep<maxd and best[1]:
            t=s.sthreats(best[3])
            # most testing follow-up: fewest refutations
            t=sorted(((len(s.refs(m)),i,m) for i,m in t),key=lambda q:q[:2])
            for c,i,m in t[:1]:
                if c<=1:
                    out.append(ind+' '+s.h(i)); s.fail(m,dep+1,ind+'  ',out,maxd)
    def ok(s,n,ind,out,dep,wrongs):
        if dep>7: out[-1]+=' + # DEEP'; return
        th=s.threats(n)
        if not th: out[-1]+=' +'; return
        for i,m in th:
            out.append(ind+s.h(i)); w=s.wins(m)
            for j,k in w: out.append(ind+' '+s.h(j)); s.ok(k,ind+'  ',out,dep+1,wrongs)
            if dep<wrongs:
                ws={j for j,_ in w}; c=[(s.near(i,j),j,k) for j,k in s.p.moves(m) if j not in ws and s.near(i,j)<=2]
                c.sort(key=lambda q:q[:2])
                for _,j,k in c[:2]: out.append(ind+' '+s.h(j)); s.fail(k,9,ind+'  ',out,0)
    def run(s,wrongs=1,ext=1):
        out=[]; mv=s.p.moves(s.st)
        for i,n in mv:
            if s.win(n): out.append(s.h(i)); s.ok(n,' ',out,0,wrongs)
        for i,n in mv:
            if not s.win(n): out.append(s.h(i)); s.fail(n,0,' ',out,ext)
        return out
if __name__=='__main__':
    os.makedirs('trees',exist_ok=True)
    nm=sys.argv[1]; d=Dr(f'p/{nm}.pos'); o=d.run(int(sys.argv[2]) if len(sys.argv)>2 else 1,int(sys.argv[3]) if len(sys.argv)>3 else 1)
    open(f'trees/{nm}.draft','w').write('\n'.join(o)+'\n'); print(d.p.show(d.st)); print(nm,'first',d.first,'nodes',len(o)); print('\n'.join(o))

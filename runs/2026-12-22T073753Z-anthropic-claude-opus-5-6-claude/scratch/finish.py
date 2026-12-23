"""finish.py NAME [caps=..] [near=..] [neardep=..] [skip=mv,mv] : final draft with visible ko lines -> trees/NAME.tree"""
import sys
from collections import deque
from draft2 import *
class F(D2):
    maxko=5
    def koline(s,m,lim):
        """m: solver to move, best result ko. shortest line (both sides ko-optimal) in which the opponent takes/holds the ko"""
        q=deque([(m,[])]); seen={m}
        while q:
            st,path=q.popleft()
            if len(path)>=lim: continue
            for i,n in s.p.moves(st):
                if s.val(n)!='ko' : continue
                for j,k in s.p.moves(n):
                    if s.win(k) or s.val(k)!='ko': continue
                    cap=(k[3]!=-1) or (n[3]!=-1)
                    if cap: return path+[i,j]
                    if k not in seen and len(path)+2<lim: seen.add(k); q.append((k,path+[i,j]))
        return None
    def fail(s,n,dep,ind,out,maxd):
        r=[]
        refs=s.refs(n)
        if not refs: out.pop(); return
        for j,m in refs:
            k,v=s.rank(m); a=s.p.pt(j); r.append((-k,len(s.sthreats(m)),j,m,v))
        r.sort(key=lambda t:t[:3]); best=r[0]; v=best[4]
        out.append(ind+s.h(best[2]))
        if v=='ko':
            l=s.koline(best[3],5 if dep<9 else 3)
            if l:
                c=ind
                for i in l: c+=' '; out.append(c+s.h(i))
            out[-1]+='  # Ko'
            return
        if v.startswith('seki'): out[-1]+='  # Seki'; return
        if dep<maxd and best[1]:
            t=sorted(((len(s.refs(m)),i,m) for i,m in s.sthreats(best[3])),key=lambda q:q[:2])
            for c,i,m in t[:1]:
                if c<=2: out.append(ind+' '+s.h(i)); s.fail(m,dep+1,ind+'  ',out,maxd)
if __name__=='__main__':
    nm=sys.argv[1]; kw=dict(a.split('=') for a in sys.argv[2:])
    d=F(f'p/{nm}.pos',[int(v) for v in kw.get('caps','9,3,2,1').split(',')],int(kw.get('near',2)),int(kw.get('neardep',1)))
    o=d.run2(int(kw.get('ext',1)))
    open(f'trees/{nm}.fin','w').write('\n'.join(o)+'\n'); print(d.p.show(d.st)); print(nm,'first',d.first,'nodes',len(o)); print('\n'.join(o))

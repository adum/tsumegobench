"""draft2.py NAME [caps=9,3,2,1] [near=2] [neardep=1] : compact tree draft -> trees/NAME.tree
Stop rule on correct lines: leaf when no opponent threat is left, or (below the first reply) when every
remaining threat is answered at once in at least two ways (miai).  Every winning solver reply is always kept.
"""
import sys
sys.setrecursionlimit(4000)
from draft import *
class D2(Dr):
    def __init__(s,path,caps,near,nd): super().__init__(path); s.caps=caps;s.nr=near;s.nd=nd;s.lm={}
    def ln(s,n,g=0):
        """forced length (opponent to move)"""
        if g>8: return 9
        if n in s.lm: return s.lm[n]
        s.lm[n]=9; b=0
        for i,m in s.threats(n):
            w=s.wins(m); b=max(b,1+min(s.ln(k,g+1) for j,k in w))
            if b>=9: break
        s.lm[n]=b; return b
    def settled(s,n,dep):
        th=s.threats(n)
        if not th: return True
        if dep==0: return False
        for i,m in th:
            w=s.wins(m); g=[k for j,k in w if s.ln(k)==0]
            if len(g)<2 : return False
        return True
    def okk(s,n,ind,out,dep,second=False):
        if s.settled(n,dep) or (second and s.ln(n)<=1): out[-1]+=' +'; return
        th=s.threats(n); info=[]
        for i,m in th:
            w=s.wins(m); l=1+min(s.ln(k) for j,k in w); info.append((-l,len(w),i,m,w))
        info.sort(key=lambda t:t[:3]); cap=s.caps[min(dep,len(s.caps)-1)]
        om=[s.h(t[2]) for t in info[cap:]]
        for nl,c,i,m,w in info[:cap]:
            out.append(ind+s.h(i))
            w=sorted(w,key=lambda t:(s.ln(t[1]),t[0])); base=s.ln(w[0][1])
            for q,(j,k) in enumerate(w):
                out.append(ind+' '+s.h(j)); s.okk(k,ind+'  ',out,dep+1,second or q>0)
            if dep<s.nd:
                ws={j for j,_ in w}; c=[(len(s.refs(k)),s.near(i,j),j,k) for j,k in s.p.moves(m) if j not in ws and s.near(i,j)<=3]
                c=[t for t in c if t[0]>0]; c.sort(key=lambda q:q[:3])
                for _,_,j,k in c[:s.nr]: out.append(ind+' '+s.h(j)); s.fail(k,9,ind+'  ',out,0)
        if om: out[-1]+='   ~omitted '+' '.join(om)
    def run2(s,ext=1):
        out=[]
        for i,n in s.p.moves(s.st):
            if s.win(n): out.append(s.h(i)); s.okk(n,' ',out,0)
        for i,n in s.p.moves(s.st):
            if not s.win(n): out.append(s.h(i)); s.fail(n,0,' ',out,ext)
        return out
if __name__=='__main__':
    nm=sys.argv[1]; kw=dict(a.split('=') for a in sys.argv[2:])
    caps=[int(v) for v in kw.get('caps','9,3,2,1').split(',')]
    d=D2(f'p/{nm}.pos',caps,int(kw.get('near',2)),int(kw.get('neardep',1))); o=d.run2(int(kw.get('ext',1)))
    open(f'trees/{nm}.auto','w').write('\n'.join(o)+'\n'); print(d.p.show(d.st)); print(nm,'first',d.first,'nodes',len(o)); print('\n'.join(o))

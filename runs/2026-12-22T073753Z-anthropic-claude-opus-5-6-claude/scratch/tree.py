"""tree.py FILE.pos [maxply] : prints the full strategic tree.
For the solver S: after each correct S move list opponent moves that THREATEN (S must answer) with all S winning replies.
Also for every wrong first move: opponent refutations.
"""
import sys
from tool import *
def main(path,maxply=4):
    B,W,E,first,d=readpos(path); p=XPos(B,W,E,d); st=p.root(first); kill=(first!=d)
    good='dead' if kill else 'alive'
    def win(s):
        if kill: return p.q(s,0,1)[0]==1
        return p.q(s,1,0)[0]==1
    print(p.show(st)); print('first',first,'KILL' if kill else 'LIVE')
    def rec(s,dep,ind):
        # opponent to move, solver winning
        for i,n in p.moves(s):
            if win(p.pas(n)): continue
            rep=[(j,m) for j,m in p.moves(n) if win(m)]
            print(ind+human(p.pt(i)),'->',' '.join(human(p.pt(j)) for j,m in rep))
            if dep<maxply and len(rep)<=2:
                for j,m in rep:
                    if len(rep)>1: print(ind+'  ['+human(p.pt(j))+']')
                    rec(m,dep+1,ind+'    ')
    for i,n in p.moves(st):
        if win(n):
            print('** CORRECT',human(p.pt(i))); rec(n,1,'   ')
    for i,n in p.moves(st):
        if not win(n):
            ref=[(human(p.pt(j)),p.val(m)) for j,m in p.moves(n) if not win(m)]
            v=p.val(n); print('wrong',human(p.pt(i)),'=>',v,'| refuted by',' '.join(a+('' if b==('alive' if kill else 'dead') else '('+b+')') for a,b in ref))
main(sys.argv[1],int(sys.argv[2]) if len(sys.argv)>2 else 4)

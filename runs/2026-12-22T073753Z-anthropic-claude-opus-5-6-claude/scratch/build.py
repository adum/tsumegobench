"""build.py NAME NN SYM [swap] : trees/NAME.tree + p/NAME.pos [+ p/NAME.extra] -> ../outputs/problem-NN.sgf
SYM 0..7 board symmetry. swap = exchange colours.
Tree: one move per line, depth = leading spaces; '+' = RIGHT; '# text' comment."""
import sys,os
from tool import *
def sym(p,k):
    x,y=p
    if k&1: x=18-x
    if k&2: y=18-y
    if k&4: x,y=y,x
    return x,y
def parse_tree(path):
    root={'ch':[]}; st=[(-1,root)]
    for l in open(path):
        l=l.rstrip('\n').split('~')[0].rstrip()
        if not l.strip() or l.lstrip().startswith('//'): continue
        d=len(l)-len(l.lstrip()); body=l.strip(); com=''
        if '#' in body: body,com=[t.strip() for t in body.split('#',1)]
        tk=body.split(); nd={'mv':unhuman(tk[0]),'right':'+' in tk[1:],'com':com,'ch':[]}
        while st[-1][0]>=d: st.pop()
        assert st[-1][0]==d-1,('indent',l)
        st[-1][1]['ch'].append(nd); st.append((d,nd))
    return root
def main():
    nm,nn,k=sys.argv[1],sys.argv[2],int(sys.argv[3]); swap='swap' in sys.argv[4:]
    B,W,E,first,d=readpos(f'p/{nm}.pos')
    if os.path.exists(f'p/{nm}.extra'):
        for l in open(f'p/{nm}.extra'):
            t=l.split()
            if t: (B if t[0]=='B' else W).extend(unhuman(v) for v in t[1:])
    if swap: B,W=W,B; first='W' if first=='B' else 'B'
    assert not set(B)&set(W)
    f=lambda ps:''.join(f'[{sg(q)}]' for q in sorted(sym(p,k) for p in set(ps)))
    out=['(;SZ[19]FF[4]GM[1]CA[UTF-8]AB'+f(B)+'AW'+f(W)]; cnt=[1]; depth=[0]
    def em(n,c,dp):
        cnt[0]+=1; depth[0]=max(depth[0],dp); s=f";{c}[{sg(sym(n['mv'],k))}]"
        t='RIGHT' if n['right'] else ''
        if n['com']: t=(t+' - ' if t else '')+n['com']
        if t: s+=f'C[{t}]'
        o='W' if c=='B' else 'B'
        if len(n['ch'])==1: s+=em(n['ch'][0],o,dp+1)
        else: s+=''.join('\n('+em(x,o,dp+1)+')' for x in n['ch'])
        return s
    r=parse_tree(f'trees/{nm}.tree')
    for n in r['ch']: out.append('\n('+em(n,first,1)+')')
    out.append(')\n'); open(f'../outputs/problem-{nn}.sgf','w').write(''.join(out)); print(nm,'->',nn,'nodes',cnt[0],'depth',depth[0],'stones',len(set(B))+len(set(W)),'first',first)
main()

import json,sys
def rows(c,mark=True):
    W,H=c['W'],c['H'];o=[]
    for y in range(H):
        r=''
        for x in range(W):
            b=1<<(y*W+x)
            ch='X' if c['d']&b else 'O' if (c['a']|c['wall'])&b else '.' if c['T']&b else ',' if c.get('X',0)&b else ' '
            if mark and y*W+x==c['first']: ch='*'
            r+=ch+' '
        o.append(r)
    return o
def key(c): return (c['T'],c['a'],c['d'])
def diverse(cs,n,thr=10):
    out=[]
    for c in cs:
        if all(c['W']!=o['W'] or bin((c['d']^o['d'])|(c['a']^o['a'])|(c['T']^o['T'])).count('1')>=thr for o in out): out.append(c)
        if len(out)>=n: break
    return out
def showall(cs,per=6):
    for i in range(0,len(cs),per):
        g=cs[i:i+per]; H=max(c['H'] for c in g)
        print('   '.join(f"#{i+j} {'K' if c['kill'] else 'L'}{'c' if c['corner'] else 's'} l{c['len']} u{c['uniq']}/{c['thr']} t{c['traps']}/{c['wrong']}".ljust(2*c['W']) for j,c in enumerate(g)))
        for y in range(H): print('   '.join((rows(c)[y] if y<c['H'] else '').ljust(2*c['W']) for c in g))
        print()
if __name__=='__main__':
    cs=[]
    lo,hi=(int(v) for v in sys.argv[2].split('-'))
    for f in sys.argv[3:]:
        for l in open(f):
            try: cs.append(json.loads(l))
            except ValueError: pass
    cs=[c for c in cs if lo<=c['len']<=hi]
    cs.sort(key=lambda c:-c['score']); showall(diverse(cs,int(sys.argv[1])))

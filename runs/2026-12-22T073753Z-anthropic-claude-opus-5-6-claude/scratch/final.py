import json,glob,hashlib,os
from golib import parse
clear={}
for f in glob.glob('../originality/results/*.json'):
    d=json.load(open(f))
    if d['status']=='clear': clear[d['candidateSha256']]=(d['requestId'],d['path'])
def walk(n,d=0):
    ok={'B','W','C'}; assert set(n['props'])<=ok and len([k for k in n['props'] if k in 'BW'])==1
    return 1+sum(walk(c)[0] for c in n['ch']),1+max([walk(c)[1] for c in n['ch']] or [0])
print(sorted(os.listdir('../outputs')))
for i in range(1,11):
    b=open(f'../outputs/problem-{i:02d}.sgf','rb').read(); t=parse(b.decode()); h=hashlib.sha256(b).hexdigest(); s=b.decode().strip()
    r=[walk(c) for c in t['ch']]; first={k for c in t['ch'] for k in c['props'] if k in 'BW'}
    assert s.startswith('(;') and s.endswith(')') and t['props']['SZ']==['19'] and 'C' not in t['props'] and len(first)==1
    print(f'{i:02d}',first,'nodes',1+sum(x[0] for x in r),'depth',max(x[1] for x in r),'stones',len(t['props']['AB'])+len(t['props']['AW']),'CLEAR' if h in clear else 'NOT CLEAR',clear.get(h))

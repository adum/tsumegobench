import json,sys,time,os
tag=sys.argv[1]; R='../originality/results/'; Q='../originality/requests/'
ids=[]
for nn in sys.argv[2:]:
    rid=f'p{nn}-{tag}'; f=Q+rid+'.json'; assert not os.path.exists(f),f
    json.dump({"requestId":rid,"path":f"outputs/problem-{nn}.sgf"},open(f,'w')); ids.append(rid)
t0=time.time(); left=set(ids)
while left and time.time()-t0<80:
    for r in sorted(left):
        if os.path.exists(R+r+'.json'):
            try: d=json.load(open(R+r+'.json'))
            except ValueError: continue
            left.discard(r); g=d.get('goProblems') or {}; l=d.get('local') or {}
            print(r,d['status'],'left',d['queriesRemaining'],'GP',json.dumps(g)[:420],'LOCAL',json.dumps(l)[:200],d['errors'])
    time.sleep(1)
print('pending',left)

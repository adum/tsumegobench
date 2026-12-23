import sys
for nm in sys.argv[1:]:
    L=[l.rstrip('\n') for l in open(f'trees/{nm}.auto')]; out=[]
    for l in L:
        if l.strip().startswith('PASS'): out.pop(); continue
        out.append(l)
    # drop solver moves left without refutation / any opponent leaf inconsistencies are caught by verify
    open(f'trees/{nm}.tree','w').write('\n'.join(out)+'\n'); print(nm,len(out))

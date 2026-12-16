from check import HERE, ROOT, load_corpus
import hashlib,json
c=load_corpus()
trace=json.loads((HERE/'trace.json').read_text())
result={}
for begin in [0,1]:
    tab=trace[str(begin)]
    assert [int(k) for k,v in tab.items() if not v['direct']]==[1,37,69,74]
    assert [int(k) for k,v in tab.items() if not v['failures']]==[1,74]
    assert set(tab['74']['forced'])==set(range(2,74))-{69}
    rows=[v[begin:] for v in c.values()]
    assert [[int(x) for x in line.split()] for line in (HERE/f'eyes{begin}.in').read_text().splitlines()]==[[len(r),*r] for r in rows]
    k=list(map(int,(HERE/f'eyes{begin}.key').read_text().splitlines()[1].split()))
    assert sorted(k)==list(range(83))
    used=set()
    for row in rows:
        state=k.copy();word=[]
        for x in row:
            h=state.index(x);word.append(h);used.add(h)
            state[0],state[h]=state[h],state[0]
            state[:74]=state[73:74]+state[:73]
        assert 0 not in word and 1 not in word
        # Forward encryption of the recovered word in an absolute slot frame.
        deck=k.copy();ct=[]
        for h in word:
            ct.append(deck[h]);old=deck[:];old[h]=deck[0];old[0]=deck[h]
            deck=[old[(i-1)%74] if i<74 else old[i] for i in range(83)]
        assert ct==row
    result[begin]=dict(used_heads=sorted(used),forced_cycle_heads=71,lower_bound=72,physical_key_bytes_sha256=hashlib.sha256(bytes(k)).hexdigest())
result['sha256']={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in [ROOT/'data/corpus.json',*(HERE/name for name in ['check.py','audit.py','construct.cpp','trace.json','eyes0.key','eyes1.key','eyes0.in','eyes1.in'])]}
result['coordinates']='zero-based header-inclusive with half-open intervals; trace offsets for external-header rows require adding one'
(HERE/'result.json').write_text(json.dumps(result,indent=2))
print('Physical distinct inputs',len(result[0]['used_heads']),len(result[1]['used_heads']))

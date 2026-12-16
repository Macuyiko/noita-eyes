from packet_min import *
V=Path(__file__);K=V.with_name('packet_min.json')
ps=sorted(set(tuple(x[1:]) for x in data['survivors']))
idx=json.loads(K.read_bytes())['results'][0]['idx']
rows=[]
for i in range(len(fixed)):
    rr=[solve(ps[j],[4,i]) for j in idx]
    if not any(x['key'] or x['capped'] for x in rr):print(i,fixed[i])
    rows.append(rr)
V.with_suffix('.json').write_text(json.dumps(dict(hashes={x.name:sha(x.read_bytes()) for x in (J,K,V,C,K.with_suffix('.py'))},coordinates='same raw zero-based positions as packet_zero.json',fixed=fixed,idx=idx,results=rows))+'\n')

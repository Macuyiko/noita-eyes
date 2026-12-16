import hashlib,json,random
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
digest=lambda x:hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def main():
    assert not (P/'inputs.json').exists();d=json.loads((ROOT/'data/corpus.json').read_text());rows=list(d['full'].values());lengths=list(map(len,rows));plants=[]
    for j,(h,K) in enumerate([(0,26),(0,30),(1,26),(1,30)]):
        rng=random.Random(169001+j);labels=list(range(83));rng.shuffle(labels);pools=[sorted(labels[k::K]) for k in range(K)];full=[];codes=[];phases=[]
        for n in lengths:
            row=[rng.randrange(83)] if h else [];queues=[];ts=[];plain=[]
            for pool in pools:
                perm=rng.sample(pool,len(pool));t=rng.randrange(len(pool));queues.append(perm[:t]);ts.append(t)
            for _ in range(n-h):
                k=rng.randrange(K)
                if not queues[k]:queues[k]=rng.sample(pools[k],len(pools[k]))
                row.append(queues[k].pop(0));plain.append(k)
            full.append(row);codes.append(plain);phases.append(ts)
        plants.append({'name':'plant'+str(j),'seed':169001+j,'h':h,'K':K,'pools':pools,'phases':phases,'codes':codes,'rows':full,'key_sha256':digest(pools)})
    rename=list(range(83));random.Random(169100).shuffle(rename);old=P.parent/'common_clock_probe/inputs.json';matched=list(json.loads(old.read_text())['controls'][0]['raw'].values());rng=random.Random(169900);tiny=[]
    for j in range(32):
        n=2+j%5;tiny.append({'n':n,'cap':1+j%3,'rows':[[rng.randrange(n) for _ in range(5+j%5)] for _ in range(2)]})
    tiny.extend([{'n':2,'cap':1,'rows':[[0,0,0,1]]},{'n':3,'cap':2,'rows':[[0,1,2]]}])
    deps={'corpus_sha256':ROOT/'data/corpus.json','protocol_sha256':P/'PROTOCOL.md','prepare_sha256':Path(__file__),'solver_sha256':P/'solve.py','matched_source_sha256':old};out={'names':list(d['full']),'lengths':lengths,'limits':{'states':50000,'new_predicates':200000,'queries':10000000,'seconds':120},'cap':30,'plants':plants,'datasets':[{'name':'target','rows':rows},{'name':'global','rows':[[rename[c] for c in row] for row in rows],'rename':rename},{'name':'matched','rows':matched}],'tiny':tiny,**{k:sha(p) for k,p in deps.items()}};(P/'inputs.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({'plants':4,'tiny':len(tiny),'actual_symbols':sum(lengths)}))
if __name__=='__main__':main()

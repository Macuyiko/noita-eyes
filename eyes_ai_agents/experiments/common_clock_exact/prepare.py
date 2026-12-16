import hashlib,json,random
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest();digest=lambda x:hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def plant(lengths,seed,K):
    rng=random.Random(seed);q=list(range(83));rng.shuffle(q);offset=q[0];q=[(v-offset)%83 for v in q];S=sorted(rng.sample(range(83),K));C=sorted(range(83),key=lambda c:q[c]);raw=[];codes=[]
    for length in lengths:
        wheel=C[:];row=[];plain=[];last=None
        for _ in range(length):p=rng.choice([p for p in S if wheel[p]!=last]);last=wheel[p];row.append(last);plain.append(p);wheel=wheel[1:]+wheel[:1]
        raw.append(row);codes.append(plain)
    return {'seed':seed,'q':q,'S':S,'raw':raw,'codes':codes,'key_sha256':digest([q,S])}
def main():
    assert not (P/'inputs.json').exists();actual=json.loads((ROOT/'data/corpus.json').read_text())['full'];names=list(actual);rows=list(actual.values());lengths=list(map(len,rows));assert sum(lengths)==1036;positives=[plant(lengths,166001,26),plant(lengths,166002,37)];oldpath=P.parent/'common_clock_probe/inputs.json';old=json.loads(oldpath.read_text());assert old['corpus_sha256']==sha(ROOT/'data/corpus.json');datasets=[{'name':'plant26','rows':positives[0]['raw']},{'name':'plant37','rows':positives[1]['raw']},{'name':'target','rows':rows}]
    for j in range(2):datasets.append({'name':'matched'+str(j),'rows':list(old['controls'][j]['raw'].values()),'raw_source_sha256':old['controls'][j]['raw_sha256']})
    for j in range(2):
        rename=list(range(83));random.Random(166100+j).shuffle(rename);datasets.append({'name':'rename'+str(j),'rows':[[rename[c] for c in row] for row in rows],'rename':rename})
    rng=random.Random(166900);tiny=[]
    for j in range(32):
        n=5;cap=1+j%4
        if j<24:small=[[rng.randrange(n) for _ in range(8)] for _ in range(2)]
        else:
            q=rng.sample(list(range(n)),n);C=sorted(range(n),key=lambda c:q[c]);S=rng.sample(range(n),cap);small=[[C[(rng.choice(S)+t)%n] for t in range(8)] for _ in range(2)]
        tiny.append({'n':n,'cap':cap,'rows':small})
    limits={'tests':20000000,'states':250000,'seconds':60};out={'names':names,'lengths':lengths,'positives':positives,'datasets':datasets,'tiny':tiny,'limits':limits,'protocol_sha256':sha(P/'PROTOCOL.md'),'prepare_sha256':sha(Path(__file__)),'search_sha256':sha(P/'search.py'),'corpus_sha256':sha(ROOT/'data/corpus.json'),'matched_bundle_sha256':sha(oldpath)};(P/'inputs.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({'datasets':len(datasets),'tiny':len(tiny),'limits':limits}))
if __name__=='__main__':main()

import hashlib,json,random
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest();digest=lambda x:hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def plant(lengths,seed,K):
    rng=random.Random(seed);q=list(range(83));rng.shuffle(q);offset=q[0];q=[(v-offset)%83 for v in q];S=sorted(rng.sample(range(83),K));C=sorted(range(83),key=lambda c:q[c]);raw=[];codes=[]
    for length in lengths:
        header=rng.randrange(83);wheel=C[:];row=[header];plain=[];last=None
        for _ in range(length-1):p=rng.choice([p for p in S if wheel[p]!=last]);last=wheel[p];row.append(last);plain.append(p);wheel=wheel[1:]+wheel[:1]
        raw.append(row);codes.append(plain)
    return {'seed':seed,'q':q,'S':S,'raw':raw,'body_codes':codes,'key_sha256':digest([q,S])}
def main():
    assert not (P/'inputs.json').exists();actual=json.loads((ROOT/'data/corpus.json').read_text())['full'];names=list(actual);rows=list(actual.values());lengths=list(map(len,rows));assert sum(lengths)==1036 and sum(2*n//3-1 for n in lengths)==679;positives=[plant(lengths,167001,26),plant(lengths,167002,37)];oldpath=P.parent/'common_clock_probe/inputs.json';old=json.loads(oldpath.read_text());assert old['corpus_sha256']==sha(ROOT/'data/corpus.json');datasets=[{'name':'plant26','rows':positives[0]['raw']},{'name':'plant37','rows':positives[1]['raw']},{'name':'target','rows':rows}]
    for j in range(2):datasets.append({'name':'matched'+str(j),'rows':list(old['controls'][j]['raw'].values()),'raw_source_sha256':old['controls'][j]['raw_sha256']})
    for j in range(2):
        rename=list(range(83));random.Random(167100+j).shuffle(rename);datasets.append({'name':'rename'+str(j),'rows':[[rename[c] for c in row] for row in rows],'rename':rename})
    rng=random.Random(167900);tiny=[]
    for j in range(32):
        cap=1+j%4
        if j<24:small=[[rng.randrange(5) for _ in range(8)] for _ in range(2)]
        else:
            q=rng.sample(list(range(5)),5);C=sorted(range(5),key=lambda c:q[c]);S=rng.sample(range(5),cap);small=[[C[(rng.choice(S)+t)%5] for t in range(8)] for _ in range(2)]
        tiny.append({'n':5,'cap':cap,'rows':small})
    tiny.append({'n':5,'cap':2,'rows':[[0,0],[3,1,1],[4,2,2]],'adversarial_injective':True})
    deps={'protocol_sha256':P/'PROTOCOL.md','prepare_sha256':Path(__file__),'search_helper_sha256':P.parent/'common_clock_exact/search.py','corpus_sha256':ROOT/'data/corpus.json','matched_bundle_sha256':oldpath,'ordinary_first_audit_sha256':P.parent/'common_clock_exact/audit.json'};out={'names':names,'lengths':lengths,'coordinates':'full[1:floor(2*n/3)); internal b=fullpos-1','positives':positives,'datasets':datasets,'tiny':tiny,'limits':{'tests':60000000,'states':750000,'seconds':90},**{k:sha(v) for k,v in deps.items()}};(P/'inputs.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({'datasets':7,'tiny':33,'full_symbols':1036,'body_prefix_symbols':679,'body_total':1027,'suffix':348,'limits':out['limits']}))
if __name__=='__main__':main()

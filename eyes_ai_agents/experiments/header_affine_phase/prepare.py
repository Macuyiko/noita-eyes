import hashlib,json,random
from collections import Counter,defaultdict
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest();digest=lambda x:hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def plant(lengths,seed,K,k):
    rng=random.Random(seed);q=list(range(83));rng.shuffle(q);off=q[0];q=[(v-off)%83 for v in q];S=sorted(rng.sample(range(83),K));headers=rng.sample(list(range(83)),9);beta=[k*(v-headers[0])%83 for v in headers];C=sorted(range(83),key=lambda c:q[c]);raw=[];codes=[]
    for m,length in enumerate(lengths):
        wheel=C[beta[m]:]+C[:beta[m]];row=[headers[m]];plain=[];last=None
        for _ in range(length-1):p=rng.choice([p for p in S if wheel[p]!=last]);last=wheel[p];row.append(last);plain.append(p);wheel=wheel[1:]+wheel[:1]
        raw.append(row);codes.append(plain)
    return {'seed':seed,'coefficient':k,'q':q,'S':S,'headers':headers,'beta':beta,'rows':raw,'body_codes':codes,'key_sha256':digest([q,S,k])}
def main():
    assert not (P/'inputs.json').exists();actual=json.loads((ROOT/'data/corpus.json').read_text())['full'];names=list(actual);rows=list(actual.values());lengths=list(map(len,rows));headers=[row[0] for row in rows];H=set(headers);rng=random.Random(168100);remaining=[v for v in range(83) if v not in H];images=rng.sample(remaining,len(remaining));rename=list(range(83))
    for a,b in zip(remaining,images):rename[a]=b
    globalrows=[[rename[v] for v in row] for row in rows];maskpath=ROOT/'results/conditional_gap.json';mask=json.loads(maskpath.read_text())['mask_fixed_indices'];assert sha(maskpath)=='45327159476eb2f6acae0f6d3eb70fb3b1b7929396338bcefd28106fbbb44c4b';seed=int.from_bytes(hashlib.sha256(b'N168|matched|0').digest()[:4],'big')&0x7fffffff;rng=random.Random(seed);matched=[];perms={}
    for name,row in actual.items():
        cut=2*len(row)//3;A=Counter(row[:cut]);B=Counter(row[cut:]);fixed=H|{row[t] for t in mask[name]};groups=defaultdict(list);mapping=list(range(83))
        for v in range(83):
            if v not in fixed:groups[(A[v],B[v])].append(v)
        for _,members in sorted(groups.items()):
            for v,image in zip(members,rng.sample(members,len(members))):mapping[v]=image
        out=[mapping[v] for v in row];assert out[0]==row[0] and Counter(out[1:cut])==Counter(row[1:cut]) and Counter(out[cut:])==B and all(a!=b for a,b in zip(out,out[1:]));matched.append(out);perms[name]=mapping
    datasets=[{'name':'target','rows':rows},{'name':'global','rows':globalrows,'rename':rename},{'name':'matched','rows':matched,'permutations':perms,'changed_cells':sum(a!=b for row,out in zip(rows,matched) for a,b in zip(row,out))}];assert all([row[0] for row in d['rows']]==headers for d in datasets)
    positives=[plant(lengths,168001,26,7),plant(lengths,168002,37,31)];rng=random.Random(168900);tiny=[]
    for j in range(32):
        n=5;K=1+j%4;k=j%5;hdr=[rng.randrange(n) for _ in range(3)];offsets=[k*(v-hdr[0])%n for v in hdr]
        if j<24:small=[[rng.randrange(n) for _ in range(7)] for _ in range(3)]
        else:
            q=rng.sample(list(range(n)),n);C=sorted(range(n),key=lambda c:q[c]);S=rng.sample(range(n),K);small=[[C[(rng.choice(S)+t+offsets[m])%n] for t in range(7)] for m in range(3)]
        tiny.append({'n':n,'cap':K,'rows':small,'headers':hdr,'coefficient':k,'offsets':offsets})
    tiny.append({'n':5,'cap':2,'rows':[[0,0],[3,1,1],[4,2,2]],'headers':[0,0,0],'coefficient':1,'offsets':[0,0,0],'adversarial':True})
    deps={'protocol_sha256':P/'PROTOCOL.md','prepare_sha256':Path(__file__),'search_sha256':P/'search.py','parent_search_sha256':P.parent/'common_clock_exact/search.py','corpus_sha256':ROOT/'data/corpus.json','mask_sha256':maskpath,'zero_proof_sha256':P.parent/'common_clock_body/target.json.gz','zero_audit_sha256':P.parent/'common_clock_body/audit.json'};out={'names':names,'lengths':lengths,'headers':headers,'positives':positives,'datasets':datasets,'tiny':tiny,'limits':{'tests':20000000,'states':250000,'seconds':60},'global_closed_nodes_safety':10000000,**{k:sha(v) for k,v in deps.items()}};(P/'inputs.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({'actual_coefficients':82,'datasets_per_coefficient':3,'matched_changed_cells':datasets[2]['changed_cells'],'headers_preserved':headers,'tiny':33}))
if __name__=='__main__':main()

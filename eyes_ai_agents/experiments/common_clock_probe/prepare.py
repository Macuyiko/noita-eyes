import hashlib,importlib.util,json,random
from collections import Counter,defaultdict
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest();digest=lambda x:hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def main():
    assert not (P/'inputs.json').exists();actual=json.loads((ROOT/'data/corpus.json').read_text())['full'];names=list(actual);lengths=[len(row) for row in actual.values()];assert sum(lengths)==1036
    rng=random.Random(165001);q=list(range(83));rng.shuffle(q);off=q[0];q=[(v-off)%83 for v in q];S=sorted(rng.sample(range(83),26));C=[q.index(v) for v in range(83)];raw=[];codes=[]
    for length in lengths:
        row=[];p=[]
        for t in range(length):v=rng.choice([v for v in S if not row or C[(v+t)%83]!=row[-1]]);p.append(v);row.append(C[(v+t)%83])
        raw.append(row);codes.append(p)
    source={'q':q,'beta':[0]*9,'S':S,'raw':raw,'codes':codes,'key_sha256':digest([q,[0]*9,S])};rename=list(range(83));random.Random(165100).shuffle(rename);Q=[q[rename.index(c)] for c in range(83)];off=Q[0];Q=[(v-off)%83 for v in Q];conj={'q':Q,'beta':[0]*9,'S':sorted((v-off)%83 for v in S),'raw':[[rename[c] for c in row] for row in raw],'codes':[[(v-off)%83 for v in row] for row in codes]};conj['key_sha256']=digest([Q,[0]*9,conj['S']]);maskpath=ROOT/'results/conditional_gap.json';maskjson=json.loads(maskpath.read_text());assert sha(maskpath)=='45327159476eb2f6acae0f6d3eb70fb3b1b7929396338bcefd28106fbbb44c4b';mask={name:set(maskjson['mask_fixed_indices'][name]) for name in names};assert sum(map(len,mask.values()))==534
    old=json.loads((ROOT/'results/joint_reserve_language.json').read_text())['raw_control_metadata'];controls=[]
    for j in range(16):
        seed=int.from_bytes(hashlib.sha256(f'N44|2026102844|raw-control|{j}|None'.encode()).digest()[:4],'big')&0x7fffffff;rng=random.Random(seed);control={};perms={}
        for name,row in actual.items():
            cut=2*len(row)//3;train=Counter(row[:cut]);suffix=Counter(row[cut:]);frozen={row[t] for t in mask[name]};groups=defaultdict(list);permutation=list(range(83))
            for c in range(83):
                if c not in frozen:groups[train[c],suffix[c]].append(c)
            for _,members in sorted(groups.items()):
                for c,image in zip(members,rng.sample(members,len(members))):permutation[c]=image
            control[name]=[permutation[c] for c in row];perms[name]=permutation
        assert digest(control)==old[j]['raw_sha256'] and digest(perms)==old[j]['permutations_sha256'];controls.append({'index':j,'raw':control,'permutations':perms,'raw_sha256':digest(control)})
    datasets={'cal_original':source['raw'],'cal_conjugate':conj['raw'],'target':list(actual.values()),**{'control_'+str(c['index']):list(c['raw'].values()) for c in controls}}
    for name,rows in datasets.items():
        inp={'n':83,'cap':37,'prefixes':[row[:2*len(row)//3] for row in rows],'beta':[0]*9,'fit_seed':162,'sweeps':32,'seconds':600};assert sum(map(len,inp['prefixes']))==688;(P/(name+'_input.json')).write_text(json.dumps(inp,indent=2)+'\n')
    deps={'protocol_sha256':P/'PROTOCOL.md','prepare_sha256':Path(__file__),'native_helper_sha256':P.parent/'progressive_fourier_oracle/engine.py','selection_helper_sha256':P.parent/'progressive_canonical_selection/engine.py','corpus_sha256':ROOT/'data/corpus.json','mask_sha256':maskpath,'n44_report_sha256':ROOT/'results/joint_reserve_language.json'};out={'names':names,'lengths':lengths,'calibration':{'original':source,'conjugate':conj,'rename':rename},'controls':controls,**{k:sha(v) for k,v in deps.items()}};(P/'inputs.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({'calibration':2,'actual_symbols':1036,'prepared_controls':16,'all_control_hashes_match_N44':True}))
if __name__=='__main__':main()

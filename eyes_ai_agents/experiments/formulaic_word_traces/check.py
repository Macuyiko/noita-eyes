from pathlib import Path
import collections,hashlib,itertools,json
import numpy as np
from numba import njit

P=Path(__file__).resolve().parent;R=P.parent.parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
r=json.loads((P/'result.json').read_text());assert r['terminal']
for name,digest in r['hashes'].items():assert sha(R/name)==digest
full=json.loads((R/'data/corpus.json').read_text())['full'];assert sum(map(len,full.values()))==1036
N=['E1','W1','E2'];actual={n:full[n][1:] for n in N}

def rules_for(raw):
    previous={}
    for n,row in raw.items():
        last={};out=[]
        for t,v in enumerate(row):out.append(last.get(v,-1));last[v]=t
        previous[n]=out
    rules={}
    for ai,a in enumerate(N):
        for b in N[ai:]:
            result=[]
            for i in range(1,len(raw[a])):
                for j in range(i+1 if a==b else 1,len(raw[b])):
                    for k in range(min(len(raw[a])-i+1,len(raw[b])-j+1)):
                        pa=previous[a][i-1+k];pb=previous[b][j-1+k]
                        x=pa-i+1 if pa>=i-1 else -1;y=pb-j+1 if pb>=j-1 else -1
                        if x!=y:result.append((i,j,k));break
            rules[a+'/'+b]=result
    return rules

@njit
def pass_lcp(text,sa,sb,la,lb,rules):
    lcp=np.zeros((la+1,lb+1),dtype=np.int16)
    for i in range(la-1,-1,-1):
        for j in range(lb-1,-1,-1):
            if text[sa+i]==text[sb+j]:lcp[i,j]=lcp[i+1,j+1]+1
    for i,j,k in rules:
        if lcp[i,j]>=k:return False
    return True

def audit_search(text,raw,prefixes,record):
    lengths={n:len(raw[n]) for n in N};rules=rules_for(raw)
    arrays={k:np.array(v,dtype=np.int64).reshape((-1,3)) for k,v in rules.items()}
    rule_sets={k:set(v) for k,v in rules.items()}
    data=np.frombuffer(text.encode('ascii'),dtype=np.uint8)
    def validate(a,sa,b,sb,saved):
        key=a+'/'+b
        if saved is None:
            assert pass_lcp(data,sa,sb,lengths[a],lengths[b],arrays[key])
        else:
            i,j,k=saved;assert (i,j,k) in rule_sets[key]
            assert text[sa+i:sa+i+k]==text[sb+j:sb+j+k]
    groups=record['groups'];assert [g['prefix'] for g in groups]==prefixes[:len(groups)]
    if not record['limited']:assert len(groups)==len(prefixes)
    selected={g['prefix'] for g in groups};positions=collections.defaultdict(list)
    for i in range(len(text)-23):
        prefix=text[i:i+24]
        if prefix in selected:positions[prefix].append(i)
    expected_self={n:set() for n in N}
    for group in groups:
        for n in N:
            domain=[i for i in positions[group['prefix']] if i+lengths[n]<=len(text)]
            assert domain==group['domains'][n];expected_self[n].update(map(str,domain))
            kept=[i for i in domain if record['selfcases'][n][str(i)] is None]
            assert kept==group['kept'][n]
    for n,cases in record['selfcases'].items():
        assert set(cases)==expected_self[n]
        for start,saved in cases.items():validate(n,int(start),n,int(start),saved)
    for key,saved in record['paircases'].items():
        left,right=key.split('/');a,sa=left.split(':');b,sb=right.split(':')
        validate(a,int(sa),b,int(sb),saved)
    # Enumerate the same finite candidate universe, using audited predicates.
    count=0;survivors=[];used=set();limited=False
    for group in groups:
        eligible=0;hits=0
        for triple in itertools.product(*(group['kept'][n] for n in N)):
            count+=1
            if count>1_000_000:limited=True;break
            if len({text[pos+24] for pos in triple})<3:continue
            eligible+=1;ok=True
            for ai,bi in [(0,1),(0,2),(1,2)]:
                key=f'{N[ai]}:{triple[ai]}/{N[bi]}:{triple[bi]}'
                if key not in record['paircases']:
                    assert len(record['paircases'])==1_000_000;limited=True;ok=False;break
                used.add(key)
                if record['paircases'][key] is not None:ok=False;break
            if ok:survivors.append(dict(prefix=group['prefix'],starts=dict(zip(N,triple))));hits+=1
            if limited:break
        assert eligible==group['eligible_triples'] and hits==group['survivors']
        if limited:break
    assert count==record['cartesian_considered'] and limited==record['limited']
    assert survivors==record['survivors'] and used==set(record['paircases'])
    return dict(groups=len(groups),cartesian=count,pair_predicates=len(used),survivors=len(survivors),limited=limited)

old=json.loads((P.parent/'source_word_traces/result.json').read_text(encoding='utf-8'))['calibration']
for n,plain in old['plain'].items():
    deck=old['initial'][:];out=[]
    for ch in plain:deck=[deck[i] for i in old['permutations'][ch]];out.append(deck[0])
    assert out==old['raw'][n]
audit_search(old['source'],old['raw'],[old['plain']['E1'][:24]],r['calibration'])
mapping={c:chr(97+(ord(c)-97+7)%26) for c in 'abcdefghijklmnopqrstuvwxyz'}
changed=''.join(mapping[c] for c in old['source'])
audit_search(changed,old['raw'],[changed[old['truth']['E1']:old['truth']['E1']+24]],r['control_calibration'])

# Timing correction: the runner's negative preflight checked only its byte loop.
# This explicit damaged-entry-pattern negative is post-target, with no refit.
positive={n:[1,0,1,0] for n in N};negative={n:[1,0,1,2] for n in N}
assert rules_for(positive)['E1/E1']==[]
assert (1,2,2) in rules_for(negative)['E1/E1']
assert not pass_lcp(np.array([0,0,0,0],dtype=np.uint8),0,0,4,4,
                    np.array(rules_for(negative)['E1/E1'],dtype=np.int64))
summary={}
prior=json.loads((P.parent/'formulaic_source/result.json').read_text())
for name,entry in r['sources'].items():
    text=(P.parent/'formulaic_source'/(name+'.normalized.txt')).read_text()
    if entry['status']=='UNKNOWN_TIMEOUT':summary[name]={'status':'UNKNOWN_TIMEOUT'};continue
    prefixes=[x['prefix'] for x in prior['sources'][name]['result']['p24']]
    summary[name]=audit_search(text,actual,prefixes,entry['result'])
    print(name,summary[name],flush=True)
receipt={'status':'PASS','summary':summary,'result_sha256':sha(P/'result.json'),
         'checker_sha256':sha(Path(__file__)),
         'timing_deviation':'Explicit damaged-trace negative supplied only after target; original preflight checked byte equality only. No search/model/budget changed.'}
(P/'check.json').write_text(json.dumps(receipt,indent=2)+'\n')

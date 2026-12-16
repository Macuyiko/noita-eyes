import collections
import gzip
import hashlib
import itertools
import json
import random
from pathlib import Path

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
WORDS=[(2,40,2,75,31),(6,58,8,59,32),(6,69,7,72,33),(0,34,1,34,16)]
PAIRS=list(itertools.combinations(range(14),2))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def metrics(rows):
    total=windows=0;lags=[0]*4
    for row in rows:
        n=len(row);windows+=max(0,n-33);occ={}
        for i,c in enumerate(row):occ.setdefault(c,[]).append(i)
        for places in occ.values():
            for i,a in enumerate(places):
                for b in places[i+1:]:
                    gap=b-a
                    if gap>=34:break
                    if gap<=4:lags[gap-1]+=1
                    # Count starts of34-windows that contain this equal pair.
                    total+=2*max(0,min(a,n-34)-max(0,b-33)+1)
    return dict(distinct=len({c for row in rows for c in row}),lags=lags,ic34_numerator_sum=total,
        ic34_window_count=windows,mean_ic34=total/(1122*windows))

def reconstruct_topology(rows,tied):
    ids={};paths=[];branches={}
    for row in rows:
        path=[]
        for j in range(len(row)):
            prefix=tuple(row[:j+1]);ids.setdefault(prefix,len(ids)+1);v=ids[prefix];path.append(v)
            branches.setdefault(tuple(row[:j]),set()).add(v)
        paths.append(path)
    adj={v:set()for v in ids.values()}
    if tied:
        for a,u,b,v,n in WORDS:
            for t in range(n):
                x,y=paths[a][u-1+t],paths[b][v-1+t];adj[x].add(y);adj[y].add(x)
    roots={}
    for v in adj:
        if v in roots:continue
        pending=[v];group=set()
        while pending:
            q=pending.pop()
            if q in group:continue
            group.add(q);pending.extend(adj[q]-group)
        for q in group:roots[q]=min(group)
    ren={c:i for i,c in enumerate(sorted(set(roots.values())))}
    mapped=[[ren[roots[v]]for v in path]for path in paths];nb=[set()for _ in ren]
    for group in branches.values():
        cs={ren[roots[v]]for v in group};assert len(cs)==len(group)
        for c in cs:nb[c]|=cs-{c}
    return dict(tied=tied,classes=len(ren),paths=mapped,neighbors=[sorted(n)for n in nb],prefix_paths=paths)

def physics(inputs,selectors,mask,initial=None):
    output=[]
    for word in inputs:
        initial=list(range(14))if initial is None else initial
        pos=[initial.index(c)for c in range(14)];row=[]
        for symbol in word:
            i,j=selectors[symbol];a,b,z=pos.index(i),pos.index(j),pos.index(0);lo,hi=sorted((a,b))
            row.append(lo*(27-lo)//2+hi-lo-1)
            if mask>>symbol&1:pos[a],pos[b],pos[z]=j,0,i
            else:pos[a],pos[b],pos[z]=0,i,j
        output.append(row)
    return output

def decode(rows,selectors,mask):
    symbols={tuple(e):i for i,e in enumerate(selectors)};result=[]
    for row in rows:
        pos=list(range(14));decoded=[]
        for c in row:
            a,b=PAIRS[c];i,j=sorted((pos[a],pos[b]));assert i>0
            symbol=symbols[i,j];decoded.append(symbol);z=pos.index(0)
            # Recover identity at each head rather than relying on output order.
            u,v=pos.index(i),pos.index(j)
            if mask>>symbol&1:pos[u],pos[v],pos[z]=j,0,i
            else:pos[u],pos[v],pos[z]=0,i,j
        result.append(decoded)
    return result

def main():
    r=json.loads((HERE/'result.json').read_bytes())
    for p,h in r['hashes'].items():assert sha(ROOT/p)==h
    data=json.loads((ROOT/'data/corpus.json').read_bytes());raw=[data['full'][n]for n in data['names']];assert sum(map(len,raw))==1036
    rows=[row[1:]for row in raw];actual=metrics(rows);assert actual==r['actual_payload']and metrics(raw)==r['actual_full']
    tops=json.loads((HERE/'topologies.json').read_bytes());assert tops==[reconstruct_topology(rows,t)for t in [False,True]]
    keys=json.loads((HERE/'keys.json').read_bytes());assert len(keys)==192
    edges=list(itertools.combinations(range(1,14),2))
    for key in keys:
        g,rep=key['graph'],key['rep'];rng=random.Random(841000000+g*1000+rep)
        if g==0:
            center=rng.randrange(1,14);base=[e for e in edges if center in e]
        elif g==1:
            p=rng.sample(range(1,14),13);base=[tuple(sorted((a,b)))for a,b in zip(p,p[1:])]
        else:base=[]
        es=rng.sample(edges,37)if g==2 else base+rng.sample([e for e in edges if e not in base],25)
        rng.shuffle(es);assert list(map(list,es))==key['selectors']and rng.getrandbits(37)==key['random_mask']
        assert key['active']==1+len({c for e in es for c in e})
    cases=json.loads(gzip.decompress((HERE/'cases.json.gz').read_bytes()));assert len(cases)==2304
    physical=0;direct_cases=0;first_inputs=None;first_ct=None;hist=collections.Counter()
    for count,case in enumerate(cases):
        k=keys[case['key_index']];o,d,t=case['orientation'],case['distribution'],case['context'];top=tops[t]
        expectedseed=841100000+k['graph']*1000000+o*100000+d*10000+t*1000+k['rep'];assert case['seed']==expectedseed
        weights=[1]*37 if d==0 else[max(1,round(1000/(v+1)))for v in range(37)]if d==1 else[36]+[1]*36
        rng=random.Random(expectedseed);colors=[]
        for v in range(top['classes']):
            blocked={colors[q]for q in top['neighbors'][v]if q<v};permitted=[i for i in range(37)if i not in blocked]
            intervals=list(itertools.accumulate(weights[i]for i in permitted));draw=rng.randrange(intervals[-1])
            colors.append(permitted[next(i for i,b in enumerate(intervals)if draw<b)])
        assert colors==case['colors'];inputs=[[colors[v]for v in path]for path in top['paths']]
        mask=0 if o==0 else k['random_mask'];assert digest(dict(selectors=k['selectors'],mask=mask))==case['key_hash']
        ct=physics(inputs,k['selectors'],mask);assert digest(inputs)==case['input_hash']and digest(ct)==case['output_hash']
        assert decode(ct,k['selectors'],mask)==inputs;physical+=sum(map(len,ct))
        children=[{}];sourcepaths=[]
        for row in ct:
            node=0;path=[]
            for c in row:
                if c not in children[node]:children[node][c]=len(children);children.append({})
                node=children[node][c];path.append(node)
            sourcepaths.append(path)
        assert sourcepaths==top['prefix_paths']
        if t:
            for a,u,b,v,n in WORDS:
                assert inputs[a][u-1:u-1+n]==inputs[b][v-1:v-1+n]
                forward={};backward={}
                for c1,c2 in zip(ct[a][u-1:u-1+n],ct[b][v-1:v-1+n]):
                    assert forward.setdefault(c1,c2)==c2 and backward.setdefault(c2,c1)==c1
        m=metrics(ct);assert m==case['metrics']and m['lags'][0]==0
        assert case['full_active_eligible']==(k['active']==14)
        carrier=m['distinct']<=83;joint=carrier and m['mean_ic34']<=actual['mean_ic34']+0.002 and all(m['lags'][j]<=actual['lags'][j]+[0,3,3,6][j]for j in range(1,4))
        assert carrier==case['carrier_screen']and joint==case['joint_screen'];hist[m['distinct']]+=1
        if k['rep']in [0,63]:
            duplicate=0;windows=0
            for row in ct:
                for start in range(len(row)-33):
                    freq=collections.Counter(row[start:start+34]);duplicate+=sum(v*(v-1)for v in freq.values());windows+=1
            assert duplicate==m['ic34_numerator_sum']and windows==m['ic34_window_count'];direct_cases+=1
        if count==0:first_inputs=inputs;first_ct=ct
        if count%768==767:print('Independently checked',count+1,'corpora',flush=True)
    for cell in r['summary']:
        cs=[c for c in cases if(keys[c['key_index']]['graph'],c['orientation'],c['distribution'],c['context'])==(cell['graph'],cell['orientation'],cell['distribution'],cell['context'])]
        assert len(cs)==cell['cases']==64
        eligible=[c for c in cs if c['full_active_eligible']]
        assert len(eligible)==cell['eligible']and sum(c['carrier_screen']for c in eligible)==cell['eligible_carrier_pass']and sum(c['joint_screen']for c in eligible)==cell['eligible_joint_pass']
        assert cell['distinct_range']==[min(c['metrics']['distinct']for c in cs),max(c['metrics']['distinct']for c in cs)]
        assert cell['mean_ic_range']==[min(c['metrics']['mean_ic34']for c in cs),max(c['metrics']['mean_ic34']for c in cs)]
    firstkey=keys[cases[0]['key_index']]
    for inv in r['initial_deck_invariance']:
        initial=random.Random(inv['seed']).sample(range(14),14);assert initial==inv['initial']
        ct=physics(first_inputs,firstkey['selectors'],0,initial);assert digest(ct)==inv['output_hash']and metrics(ct)==metrics(first_ct)==inv['metrics']
    for inv in r['actual_renamings']:
        p=random.Random(inv['seed']).sample(range(83),83);ct=[[p[v]for v in row]for row in rows]
        assert digest(ct)==inv['output_hash']and metrics(ct)==actual
    assert r['eligible_cases']==2304 and r['eligible_carrier_pass']==r['eligible_joint_pass']==0
    audit=dict(status='PASS',cases=len(cases),known_key_codec_cells_each_direction=physical,
        independent_weighted_pair_IC_cases=len(cases),direct_window_cases=direct_cases,selector_keys=192,
        distinct_histogram=dict(sorted(hist.items())),result_hash=sha(HERE/'result.json'),checker_hash=sha(Path(__file__)))
    (HERE/'audit.json').write_text(json.dumps(audit,indent=2)+'\n');print(json.dumps(audit,indent=2))

if __name__=='__main__':main()

"""Independent set/pointer/occurrence audit; no producer imports."""
import copy,hashlib,itertools,json,random,re,time
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def seed(s):return int.from_bytes(hashlib.sha256(('N126|'+s).encode()).digest()[:8],'big')
def build(rows,names,L=114,N=83):
    adj=[set() for _ in range(L)];proofs={};traces=[]
    for name,row in zip(names,rows):
        current=0;previous=0;trace=[]
        for i,value in enumerate(row):
            output=previous;cursor=current;intermediate=[];d=0
            while True:
                d+=1;cursor=(cursor+1)%L;output=(output+1)%N
                if output==value:break
                intermediate.append(cursor)
            assert d<=L and cursor not in intermediate
            for step,q in enumerate(intermediate,1):
                a,b=sorted([cursor,q]);adj[a].add(b);adj[b].add(a)
                proofs.setdefault((a,b),dict(a=a,b=b,panel=name,index=i,interval=[i,i+1],previous_raw=previous,current_raw=value,advance=d,input_before=current,input_after=cursor,skipped_position=q,skipped_step=step))
            trace.append([current,d,cursor]);current=cursor;previous=value
        traces.append(trace)
    return adj,proofs,traces
def search(adj,target):
    best=[];starts=0
    for initial in range(len(adj)):
        starts+=1;chosen=[initial];remaining=set(adj[initial])
        while remaining and len(chosen)<target:
            vertex=sorted(remaining,key=lambda v:(-len(remaining.intersection(adj[v])),v))[0];chosen.append(vertex);remaining.intersection_update(adj[vertex])
        if len(chosen)>len(best):best=chosen
        if len(best)>=target:break
    return dict(positions=best,starts=starts,target=target,found_target=len(best)>=target,lower_bound=len(best))
def physical(ring,texts,N):
    occ={c:[j for j,v in enumerate(ring) if v==c] for c in set(ring)};rows=[];traces=[]
    for text in texts:
        inputpos=0;outputpos=0;row=[];trace=[]
        for char in text:
            candidates=[j if j>inputpos else j+len(ring) for j in occ[char]];landing=min(candidates);d=landing-inputpos;dest=landing%len(ring);outputpos=(outputpos+d)%N
            row.append(outputpos);trace.append([inputpos,d,dest]);inputpos=dest
        rows.append(row);traces.append(trace)
    return rows,traces
def maxclique(adj):
    vertices=list(range(len(adj)));best=0
    for n in range(1,len(adj)+1):
        if any(all(b in adj[a] for i,a in enumerate(s) for b in s[i+1:]) for s in itertools.combinations(vertices,n)):best=n
    return best
def verify_cert(c,rows,names,traces,phase=0):
    assert c['panel'] in names;panel=names.index(c['panel']);i=c['index'];assert 0<=i<len(rows[panel]);before,d,after=traces[panel][i]
    assert c['interval']==[i,i+1] and c['previous_raw']==(rows[panel][i-1] if i else 0) and c['current_raw']==rows[panel][i]
    assert c['advance']==d and c['input_before']==(before+phase)%114 and c['input_after']==(after+phase)%114
    assert 1<=c['skipped_step']<d and c['skipped_position']==(c['input_before']+c['skipped_step'])%114
    assert [c['a'],c['b']]==sorted([c['input_after'],c['skipped_position']]) and c['a']!=c['b']
def main():
    started=time.monotonic();r=read(HERE/'report.json');pre=read(HERE/'preflight.json');assert r['preflight_sha256']==sha(HERE/'preflight.json')
    for data in [r,pre]:
        for f,h in data['code'].items():assert sha(HERE/f)==h
    assert sha(ROOT/'data/corpus.json')==r['corpus_sha256']=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    n98=ROOT/'experiments/factoradic_walk/results/report.json';assert sha(n98)==r['N98_sha256'];data=read(ROOT/'data/corpus.json');names=data['names'];actual=[data['full'][n] for n in names];controls=read(n98)['controls'];cases={'actual':actual,**{f"control{c['index']}":c['rows'] for c in controls}}
    for c in controls:
        fwd={};back={}
        for left,right in zip(actual,c['rows']):
            assert len(left)==len(right) and left[0]==right[0]
            for a,b in zip(left,right):assert fwd.setdefault(a,b)==b and back.setdefault(b,a)==a
        assert len(fwd)==len(back)==83 and fwd[66]==66 and fwd[5]==5
    tiny=0
    for L in range(1,7):
        for ring in itertools.product(range(2),repeat=L):
            alphabet=sorted(set(ring))
            for text in itertools.product(alphabet,repeat=3):
                for N in range(2,8):
                    rows,t=physical(ring,[text],N)
                    if any(d>N for _,d,_ in t[0]):continue
                    adj,_,inferred=build(rows,['tiny'],L,N);assert inferred==t
                    assert all(ring[a]!=ring[b] for a,neighbors in enumerate(adj) for b in neighbors);tiny+=1
    assert tiny==pre['tiny_cases']==4646 and pre['tiny_cells']==3*tiny
    for case in pre['graph_oracles']:
        adj=[{j for j in range(len(case['adj'])) if x>>j&1} for x in case['adj']];assert maxclique(adj)==case['maximum'];s=case['search'];assert s==search(adj,38) and s['lower_bound']<=case['maximum']
    assert len(pre['graph_oracles'])==128
    plant_cells=0
    for source in pre['plants']:
        K=source['K'];i=source['index'];assert source['key_seed']==seed(f'K{K}|key|{i}') and source['text_seed']==seed(f'K{K}|text|{i}')
        rng=random.Random(source['key_seed']);blocks=114//K;extra=114%K;ring=[]
        for b in range(blocks):
            block=list(range(K));rng.shuffle(block)
            for _ in range(extra//blocks+int(b<extra%blocks)):block.insert(rng.randrange(len(block)+1),rng.randrange(K))
            ring.extend(block)
        assert source['ring']==ring and source['key_sha256']==digest(ring);rng=random.Random(source['text_seed']);texts=[[rng.randrange(K) for _ in row] for row in actual];assert source['plain']==texts
        rows,t=physical(ring,texts,83);assert rows==source['raw_rows'] and t==source['traces']
        adj,_,inferred=build(rows,names);assert inferred==t and all(d<=83 for trace in t for _,d,_ in trace)
        assert all(ring[a]!=ring[b] for a,neighbors in enumerate(adj) for b in neighbors) and not search(adj,38)['found_target'];plant_cells+=sum(map(len,rows))
    assert plant_cells==pre['plant_cells']==16576 and len(pre['plants'])==16
    source=ROOT/'experiments/herm_source/herm.lua.txt';assert sha(source)==pre['source_file_sha256'];active=next(line for line in source.read_text().splitlines() if 'bdmagick' in line and not line.strip().startswith('--'));ring=''.join(re.findall(r'"([^"\\]*)"',active));assert len(ring)==114 and len(set(ring))==37 and hashlib.sha256(ring.encode()).hexdigest()==pre['source_ring_sha256']
    occurrences={c:[j for j,v in enumerate(ring) if v==c] for c in set(ring)};gaps=[None]*114
    for positions in occurrences.values():
        for k,position in enumerate(positions):gaps[position]=(positions[(k+1)%len(positions)]-position)%114 or 114
    assert gaps==pre['source_next_gaps'] and max(gaps)==pre['source_max_next_gap']==66 and pre['source_has_no_moves_over83']
    seen=set();certs=0;rotations=0;negatives=0
    for record in r['results']:
        name,part=record['case'],record['part'];assert (name,part) not in seen;seen.add((name,part));raw=cases[name];rows=[row[:2*len(row)//3] for row in raw] if part=='prefix' else raw
        assert record['raw_rows']==raw and record['analyzed_rows']==rows and record['cells']==(688 if part=='prefix' else 1036)
        adj,proofs,traces=build(rows,names);assert record['edges']==len(proofs) and record['graph_sha256']==digest([hex(sum(1<<v for v in neighbors)) for neighbors in adj]) and record['trace_sha256']==digest(traces)
        s=search(adj,38);assert record['search']==s and s['starts']<=114;w=s['positions'];expected=[proofs[tuple(sorted([a,b]))] for i,a in enumerate(w) for b in w[i+1:]];assert record['certificates']==expected
        assert record['conclusion']==('EXCLUDES_K_LE_37_FOR_OBSERVED_MOVES_LE_83' if s['found_target'] else 'LOWER_BOUND_ONLY_CAP37_UNKNOWN')
        for c in record['certificates']:verify_cert(c,rows,names,traces);certs+=1
        if name=='actual':
            for phase in range(114):
                for c in record['certificates']:
                    changed=copy.deepcopy(c)
                    for field in ['input_before','input_after','skipped_position']:changed[field]=(changed[field]+phase)%114
                    changed['a'],changed['b']=sorted([changed['input_after'],changed['skipped_position']]);verify_cert(changed,rows,names,traces,phase);rotations+=1
            if not negatives:
                for field,value in [('input_after',(expected[0]['input_after']+1)%114),('skipped_step',0),('index',10000)]:
                    damaged=copy.deepcopy(expected[0]);damaged[field]=value
                    try:verify_cert(damaged,rows,names,traces)
                    except AssertionError:negatives+=1
                    else:raise AssertionError('Damaged certificate accepted')
    assert seen=={(case,part) for case in cases for part in ['prefix','full']} and len(seen)==34 and negatives==3 and r['solution_claim'] is False
    result=dict(status='PASS_EXACT_SCOPED_WHEEL_ARC_CERTIFICATES',graphs=len(seen),pair_certificates=certs,common_phase_rotated_certificates=rotations,damaged_certificates_rejected=negatives,tiny_physical_cases=tiny,random_graph_oracles=128,full_known_key_plant_cells=plant_cells,source_max_next_gap=max(gaps),report_sha256=sha(HERE/'report.json'),code_sha256=sha(__file__),seconds=time.monotonic()-started,scope='Exact exclusion only numeric83 output/input114/<=37characters/shared reset/all observed moves<=83; not arbitrary output order, >83 moves, independent panel phases or broad wheel/language exclusion. No key/plaintext/solution.')
    with (HERE/'audit.json').open('x') as f:json.dump(result,f,indent=2)
    print(json.dumps(result,indent=2))
if __name__=='__main__':main()

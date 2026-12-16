"""Independent ordered-block proof and exhaustive short-certificate replay."""
from collections import Counter
import hashlib,itertools,json
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
r=json.loads((HERE/'result.json').read_bytes())
for p,h in r['hashes'].items():assert hashlib.sha256((ROOT/p).read_bytes()).hexdigest()==h,p
inputs=json.loads((ROOT/'experiments/saved_triple_physical/inputs.json').read_bytes())
corpus=json.loads((ROOT/'data/corpus.json').read_bytes())['full']
assert inputs['actual']['full']==corpus and sum(map(len,corpus.values()))==1036
T=list(itertools.combinations(range(9),3));M=[sum(1<<c for c in t) for t in T]
bad={(0,1,2),(0,1,3),(0,3,4),(3,4,5)}
W=[('E2',40,71,'E2',75),('E4',58,90,'E5',59),
   ('E4',69,102,'W4',72),('E1',34,50,'W1',34)]

def symbolic_board_paths(rows):
    out={}
    for name,row in rows.items():
        board=[-1]+list(range(83));blank=0;events=[]
        for c in row:
            target=board.index(c);events.append((blank,target))
            board[blank],board[target]=board[target],board[blank];blank=target
        out[name]=events
    return out

def positions(blocks,target):
    ways=[()];offset=0
    for b in blocks:
        choices=list(itertools.combinations(range(offset,offset+len(b)),len(set(b)&target)))
        ways=[a+c for a in ways for c in choices];offset+=len(b)
    return sorted(ways)

def refine(blocks,target):
    return [tuple(c for c in b if c in target) for b in blocks if set(b)&target]+[
        tuple(c for c in b if c not in target) for b in blocks if set(b)-target]

receipts={}
for name,data in inputs.items():
    rows,chart=data['full'],data['chart'];traces=symbolic_board_paths(rows);used={0}
    for wi in [0,2,3]:
        a,s,e,b,t=W[wi]
        for k in range(e-s):used.update(traces[a][s+k]+traces[b][t+k])
    free=set(range(84))-used;assert sorted(free)==r['results'][name]['free_tokens']
    records=[];true_commands=0
    for panel,row in rows.items():
        blocks=[(0,1,2),tuple(range(3,9))];suffix=0
        if name!='actual':
            board=[None]*84
            for token,mask in enumerate(chart):board[M.index(mask)]=token-1
            head=list(data['known_frame'])
        for i,c in enumerate(row):
            token=traces[panel][i][1]
            if name!='actual':
                target_index=board.index(c);old_index=board.index(-1);target_set=set(T[target_index])
                pos=tuple(j for j,card in enumerate(head) if card in target_set)
                assert pos not in bad
                head=[card for card in head if card in target_set]+[card for card in head if card not in target_set]
                board[old_index],board[target_index]=board[target_index],board[old_index]
                true_commands+=1
            if token in free:
                records.append(dict(panel=panel,position=i,token=token,unknown=True))
                blocks=[tuple(range(9))];suffix=i+1;continue
            target={card for card in range(9) if chart[token]>>card&1}
            possible=positions(blocks,target)
            if name!='actual':assert pos in possible
            # Internal ordering is irrelevant; producer displays cards sorted.
            records.append(dict(panel=panel,position=i,token=token,unknown=False,
                suffix_start=suffix,blocks=[sorted(b) for b in blocks],target=sorted(target),
                possible=[list(p) for p in possible],allowed=sum(p not in bad for p in possible)))
            blocks=refine(blocks,target)
    assert records==r['results'][name]['records']
    failed=[e for e in records if not e['unknown'] and not e['allowed']]
    assert failed==r['results'][name]['contradictions']
    receipts[name]=dict(events=len(records),contradictions=len(failed),known_source_commands=true_commands)

cert=json.loads((HERE/'certificate.json').read_bytes())
for p,h in cert['hashes'].items():assert hashlib.sha256((HERE/p).read_bytes()).hexdigest()==h,p
data=inputs['actual'];chart=data['chart'];traces=symbolic_board_paths(data['full'])
n=cert['panel'];start,end=cert['known_suffix'];row=data['full'][n]
assert end==cert['failed_position']
for cell in cert['cells']:
    i=cell['position'];assert cell['ciphertext']==row[i]
    assert cell['token']==traces[n][i][1] and cell['mask']==chart[cell['token']]
    assert cell['cards']==[c for c in range(9) if cell['mask']>>c&1]
blocks=[tuple(range(9))]
for cell in cert['cells'][:-1]:blocks=refine(blocks,set(cell['cards']))
target=set(cert['cells'][-1]['cards']);possible=positions(blocks,target)
assert [sorted(b) for b in blocks]==cert['blocks']
assert [list(p) for p in possible]==cert['possible_positions']
assert all(p in bad for p in possible)
assert sorted(set((c['token'],c['mask']) for c in cert['cells']))==list(map(tuple,cert['chart_nogood']))
# Independently verify each shortening probe, including that a later start
# would lose this particular guaranteed-forbidden contiguous certificate.
for probe in cert['shortening_probes']:
    b=[tuple(range(9))]
    for i in range(probe['start'],end):
        target_i={c for c in range(9) if chart[traces[n][i][1]]>>c&1}
        b=refine(b,target_i)
    p=positions(b,target)
    assert len(p)==probe['possible'] and sum(t not in bad for t in p)==probe['allowed']
assert start==max(p['start'] for p in cert['shortening_probes'] if p['allowed']==0)
hist=Counter()
for initial in itertools.permutations(range(9)):
    head=list(initial)
    for cell in cert['cells'][:-1]:
        chosen=set(cell['cards'])
        head=[c for c in head if c in chosen]+[c for c in head if c not in chosen]
    pos=tuple(i for i,c in enumerate(head) if c in target)
    assert pos in bad;hist[pos]+=1
assert sum(hist.values())==362880
cuts=json.loads((HERE/'cuts.json').read_bytes())
for p,h in cuts['hashes'].items():assert hashlib.sha256((ROOT/p).read_bytes()).hexdigest()==h,p
raw=(HERE/'physical_nogoods.cnf').read_bytes()
assert hashlib.sha256(raw).hexdigest()==cuts['cnf_sha256']
lines=raw.decode().splitlines();assert lines[0]=='p cnf 7056 15120'
clauses=set()
for line in lines[1:]:
    vals=list(map(int,line.split()));assert vals[-1]==0 and len(vals)==6
    assert all(-7056<=v<0 for v in vals[:-1]);clauses.add(tuple(vals[:-1]))
assert len(clauses)==15120
triples=list(itertools.combinations(range(9),3));index={t:i for i,t in enumerate(triples)}
base=[(token,tuple(c for c in range(9) if mask>>c&1)) for token,mask in cert['chart_nogood']]
orbit=set()
for permutation in itertools.permutations(range(9)):
    orbit.add(tuple(-(1+84*token+index[tuple(sorted(permutation[c] for c in cards))])
        for token,cards in base))
assert clauses==orbit
# Complete one-hot truth of the saved chart violates at least the original cut.
true_q={1+84*token+M.index(mask) for token,mask in enumerate(chart)}
violated=sum(all(-literal in true_q for literal in clause) for clause in clauses)
assert violated>=1
out=dict(result_sha256=hashlib.sha256((HERE/'result.json').read_bytes()).hexdigest(),
    certificate_sha256=hashlib.sha256((HERE/'certificate.json').read_bytes()).hexdigest(),
    checker_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    receipts=receipts,all_initial_head_histogram={','.join(map(str,k)):v for k,v in hist.items()},
    physical_cut_clauses=len(clauses),saved_chart_cuts_violated=violated,
    physical_cuts_sha256=cuts['cnf_sha256'],status='PASS')
(HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out,indent=2))

"""Independent literal decks/token ownership; no experiment/codec imports."""
import copy,hashlib,itertools,json,math,random
from collections import Counter
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,separators=(',',':')).encode()).hexdigest()

def tokens(raw,u,n=83):
    owner={x:x for x in range(n) if x!=u};top=u
    for j,c in enumerate(raw):
        if j==0:
            if c!=u:owner[u]=owner.pop(c)
        else:
            assert c!=top and c in owner
            token=owner.pop(c);owner[top]=token;yield token
        top=c

def replay(C,h,a,selectors):
    # Explicit [card,initial-token] cells; top has no token. Rotation is
    # implemented by moving each old cell to its destination, not slicing.
    top=C[0];reserve=[[c,c] for c in C[1:]];m=len(reserve)
    if h!=top:
        p=next(j for j,v in enumerate(reserve) if v[0]==h);reserve[p][0],top=top,reserve[p][0]
    raw=[h];stream=[]
    for s in selectors:
        cell=reserve[s-1];stream.append(cell[1]);raw.append(cell[0]);cell[0],top=top,cell[0]
        new=[None]*m
        for j,v in enumerate(reserve):new[(j+a)%m]=v
        reserve=new
    assert list(tokens(raw,C[0],len(C)))==stream
    return raw,stream

def verify_bounds(rows,u,record):
    streams=[list(tokens(row,u)) for row in rows];occ={x:[] for x in range(83) if x!=u}
    for raw,stream in zip(rows,streams):
        for j in range(1,(len(raw)*2)//3):occ[stream[j-1]].append(j-1)
    cover=sorted(x for x,v in occ.items() if v);assert record['head']==u and record['prefix_coverage']==cover and record['full_streams_sha256']==digest(streams)
    for g in (1,2,41,82):
        orbit=82//g;cardinal={x:len(set(v%orbit for v in occ[x])) for x in occ};witness=min(cardinal,key=lambda x:(-cardinal[x],x));c=(len(cover)+orbit-1)//orbit;lb=max(c,cardinal[witness]);expected={'orbit_length':orbit,'coverage_lower_bound':c,'temporal_lower_bound':cardinal[witness],'witness_token':witness,'witness_times':sorted(set(occ[witness])),'lower_bound':lb,'status':'EXCLUDED_BOUND' if lb>30 else 'UNKNOWN'}
        assert record['classes'][str(g)]==expected
    for a in range(82):
        # Recompute each stride directly, without class reduction.
        temporal=max(len({(a*t)%82 for t in T}) for T in occ.values());L=len({a*t%82 for t in range(82)});lo=max(temporal,(len(cover)+L-1)//L)
        assert record['stride_lower_bounds'][a]==lo and record['stride_status'][a]==('EXCLUDED_BOUND' if lo>30 else 'UNKNOWN')
    return streams

def conjugacy(records):
    assert len(records)==82
    for a,g,v,b in records:
        assert 0<=a<82 and g==math.gcd(a,82) and math.gcd(v,82)==1 and b==(0 if a==0 else g) and v*a%82==b
        for q in range(82):
            for t in range(82):assert v*((q+a*t)%82)%82==(v*q+b*t)%82
    assert [r[0] for r in records]==list(range(82))

def main():
    report=json.loads((P/'report.json').read_text());assert report['status']=='COMPLETE_N183_NECESSARY_BOUNDS'
    for path,h in report['bindings'].items():assert sha(ROOT/path)==h
    assert report['bindings']['data/corpus.json']=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    assert report['bindings']['experiments/fixed_top_iv/codec.py']=='86fcf783b1470969810109e63531782f0747b1c43f62cd6f83e4a152cd02f5cb'
    assert report['bindings']['experiments/finnish_fixed_top/inputs.json']=='a1d9b1951eb7ad58b7920131692cac96663038c7f519dec3e701ab8c74a941a3'
    hsh=hashlib.sha256();count=0
    for n in range(2,6):
        for deck in itertools.permutations(range(n)):
            C=list(deck)
            for h in range(n):
                for a in range(n-1):
                    for ss in itertools.product(range(1,n),repeat=3):
                        raw,stream=replay(C,h,a,ss);hsh.update(json.dumps([C,h,a,list(ss),raw,stream],separators=(',',':')).encode()+b'\n');count+=1
    assert count==report['tiny_cases']==161668 and report['tiny_cells']==3*count and hsh.hexdigest()==report['tiny_receipt_sha256']
    conjugacy(report['conjugacy']);data=json.loads((ROOT/'data/corpus.json').read_text());names=data['names'];actual=[data['full'][name] for name in names];lengths=list(map(len,actual));assert sum(lengths)==report['full_cells']==1036 and sum((N*2)//3-1 for N in lengths)==report['prefix_cells']==679 and sum(N-(N*2)//3 for N in lengths)==report['suffix_unused']==348
    assert len(report['plants'])==32;known_cells=0
    for i,p in enumerate(report['plants']):
        rng=random.Random(183001+i);C=list(range(83));rng.shuffle(C);a=(0,1,2,41)[i%4];S=sorted(rng.sample(range(1,83),30));assert p['seed']==183001+i and p['deck']==C and p['stride']==a and p['selectors']==S and p['key_sha256']==digest([C,a,S])
        for N,row,ss in zip(lengths,p['rows'],p['selected_ranks']):
            h=rng.randrange(83);selected=[rng.choice(S) for _ in range(N-1)];assert selected==ss and replay(C,h,a,selected)[0]==row;known_cells+=len(ss)
        verify_bounds(p['rows'],C[0],p['true_head_bounds']);assert p['true_head_bounds']['stride_status'][a]=='UNKNOWN'
    source=json.loads((ROOT/'experiments/finnish_fixed_top/inputs.json').read_text());masks_path=ROOT/'results/conditional_gap.json';assert sha(masks_path)=='45327159476eb2f6acae0f6d3eb70fb3b1b7929396338bcefd28106fbbb44c4b';masks=json.loads(masks_path.read_text())['mask_fixed_indices']
    assert len(source['controls'])==16 and all(c['admitted'] for c in source['controls']);preserved=0
    for ctrl in source['controls']:
        assert list(map(len,ctrl['rows']))==lengths
        for name,orig,new in zip(names,actual,ctrl['rows']):
            cut=len(orig)*2//3;assert orig[0]==new[0] and all(new[j]==orig[j] for j in masks[name]) and all(x!=y for x,y in zip(new,new[1:]))
            for A,B in ((orig,new),(list(tokens(orig,orig[0])),list(tokens(new,new[0])))):
                k=cut if len(A)==len(orig) else cut-1;assert Counter(A[:k])==Counter(B[:k]) and Counter(A[k:])==Counter(B[k:])
            for u in range(83):
                A=list(tokens(orig,u));B=list(tokens(new,u));assert Counter(A[:cut-1])==Counter(B[:cut-1]) and Counter(A[cut-1:])==Counter(B[cut-1:]) and all(A[j-1]==B[j-1] for j in masks[name] if j>0);preserved+=1
    rng=random.Random(183999);pi=list(range(83));rng.shuffle(pi);assert report['global_permutation']==pi
    datasets=[('actual',actual)]+[(c['name'],c['rows']) for c in source['controls']]+[('global',[[pi[x] for x in row] for row in actual])];assert len(report['results'])==len(datasets)==18
    for (name,rows),entry in zip(datasets,report['results']):
        assert entry['name']==name and entry['rows_sha256']==digest(rows) and len(entry['heads'])==83
        for u,head in enumerate(entry['heads']):verify_bounds(rows,u,head)
        summary={str(g):{'excluded_heads':sum(h['classes'][str(g)]['status']=='EXCLUDED_BOUND' for h in entry['heads']),'lower_range':[min(h['classes'][str(g)]['lower_bound'] for h in entry['heads']),max(h['classes'][str(g)]['lower_bound'] for h in entry['heads'])]} for g in (1,2,41,82)};assert summary==entry['summary']
    # A global card renaming transports the head, all token labels and bounds.
    for u in range(83):
        A=report['results'][0]['heads'][u];B=report['results'][-1]['heads'][pi[u]];assert sorted(pi[x] for x in A['prefix_coverage'])==B['prefix_coverage'] and A['stride_lower_bounds']==B['stride_lower_bounds']
    damaged=0
    for kind in range(3):
        try:
            if kind==2:
                bad=copy.deepcopy(report['conjugacy']);bad[1][2]=2;conjugacy(bad)
            else:
                bad=copy.deepcopy(report['results'][0]['heads'][0])
                if kind==0:bad['full_streams_sha256']='0'*64
                else:bad['classes']['1']['lower_bound']+=1
                verify_bounds(actual,0,bad)
        except AssertionError:damaged+=1
        else:raise AssertionError('DAMAGED_ARTIFACT_ACCEPTED')
    out={'status':'PASS_IV_RESERVE_BOUNDS_AUDIT','tiny_cases':count,'tiny_cells':count*3,'known_key_body_cells':known_cells,'datasets':18,'heads_per_dataset':83,'strides_per_head':82,'conditional_panel_control_checks':preserved,'damage_cases':damaged,'actual_summary':report['results'][0]['summary'],'report_sha256':sha(P/'report.json'),'checker_sha256':sha(P/'check.py'),'scope':'Necessary conditions only. No q witness/search, blind recovery, plaintext, language, historical key or general cipher exclusion.'};(P/'audit.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf8');print(json.dumps(out),flush=True)
if __name__=='__main__':main()

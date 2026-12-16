"""Independent position tables and inverse-image memberships; no producer imports."""
import copy,hashlib,itertools,json,random
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
pack=lambda x:json.dumps(x,separators=(',',':')).encode()
digest=lambda x:hashlib.sha256(pack(x)).hexdigest()
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()

def carriers(raw,u):
    cards=list(range(max(max(raw),u)+1));n=len(cards);cards[u],cards[raw[0]]=cards[raw[0]],cards[u];out=[]
    for c in raw[1:]:
        slot=cards.index(c);assert slot!=u;out.append(slot);cards[slot],cards[u]=cards[u],cards[slot]
    return out

def encode(C,R,h,ss,extra=False):
    pos={card:j for j,card in enumerate(C)};top=C[0];p=pos[h];pos[top],pos[h]=p,0;out=[h]
    def move():
        for card in pos:
            if pos[card]>0:pos[card]=1+R[pos[card]-1]
    if extra:move()
    for s in ss:
        top=next(card for card,p in pos.items() if p==0);newtop=next(card for card,p in pos.items() if p==s+1);out.append(newtop);pos[top]=s+1;pos[newtop]=0;move()
    return out

def valid(u,G,A):
    labels=set(range(len(G)))-{u};assert G[u] is None and {G[x] for x in labels}==labels and len([G[x] for x in labels])==len(set(G[x] for x in labels)) and A==sorted(set(A)) and set(A)<=labels

def membership(u,G,A,T):
    valid(u,G,A);labels=sorted(set(range(len(G)))-{u});active=set(A);result=[]
    for t in range(T+1):
        result.append([int(x in active) for x in labels]);assert len(active)==len(A);active={x for x in labels if G[x] in active}
    return result

def canonical(raw,u,G,A,trace=None):
    valid(u,G,A);labels=sorted(set(range(len(G)))-{u});C=[u]+labels;inverse={x:j for j,x in enumerate(labels)};R=[inverse[G[x]] for x in labels];ss=[];trace=carriers(raw,u) if trace is None else trace
    assert trace==carriers(raw,u)
    for t,x in enumerate(trace):
        assert x in inverse;y=x
        for _ in range(t):y=G[y]
        assert y in A;ss.append(inverse[y])
    assert encode(C,R,raw[0],ss)==raw
    return ss

def key(C,R,S):
    u=C[0];m=len(R);G=[None]*len(C)
    for x in range(len(C)):
        if x!=u:G[x]=C[R[C.index(x)-1]+1]
    return G,sorted(C[s+1] for s in S)

def main():
    r=json.loads((P/'report.json').read_text());assert r['status']=='COMPLETE_N188_SUPPLIED_KEY_VALIDATION_ONLY'
    for path,h in r['bindings'].items():assert sha(ROOT/path)==h
    assert r['bindings']['data/corpus.json']=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276';rolling=hashlib.sha256();words=matrices=0
    for n in range(2,5):
        for cc in itertools.permutations(range(n)):
            C=list(cc);u=C[0]
            for rr in itertools.permutations(range(n-1)):
                R=list(rr)
                for bits in range(1<<(n-1)):
                    S=[j for j in range(n-1) if bits>>j&1];G,A=key(C,R,S);M=membership(u,G,A,3);matrices+=1
                    for h in range(n):
                        for ss in itertools.product(S,repeat=3):
                            raw=encode(C,R,h,ss);stream=carriers(raw,u);canonical(raw,u,G,A,stream);rolling.update(pack([C,R,S,h,list(ss),raw,stream,M])+b'\n');words+=1
    assert words==r['tiny_cases']==31468 and r['tiny_body_cells']==3*words and matrices==r['tiny_membership_matrices']==1204 and rolling.hexdigest()==r['tiny_digest'];print('Independent tiny PASS',words,matrices,flush=True)
    d=json.loads((ROOT/'data/corpus.json').read_text());actual=[d['full'][name] for name in d['names']];lengths=list(map(len,actual));assert sum(lengths)==r['actual_full_cells']==1036 and sum(N*2//3-1 for N in lengths)==r['future_prefix_cells']==679 and sum(N-N*2//3 for N in lengths)==r['suffix_not_fit']==348
    assert len(r['sources'])==32;known=0;coverage=[]
    for i,p in enumerate(r['sources']):
        rng=random.Random(188001+i);C=list(range(83));rng.shuffle(C);R=list(range(82));rng.shuffle(R);S=sorted(rng.sample(range(82),30));G,A=key(C,R,S);assert p['seed']==188001+i and p['C']==C and p['R']==R and p['S']==S and p['G']==G and p['A']==A and p['key_sha256']==digest([C,R,S]) and p['normalized_key_sha256']==digest([C[0],G,A]);rows=[]
        assert len(p['rows'])==len(p['selected'])==9
        for N,raw,selected in zip(lengths,p['rows'],p['selected']):
            h=rng.randrange(83);ss=[rng.choice(S) for _ in range(N-1)];assert ss==selected and encode(C,R,h,ss)==raw;canonical(raw,C[0],G,A);rows.append(raw);known+=len(ss)
        M=membership(C[0],G,A,max(lengths)-2);assert digest(M)==p['matrix_sha256'];c=len({x for row in rows for x in carriers(row[:2*len(row)//3],C[0])});assert c==p['prefix_token_coverage'];coverage.append(c)
        pi=list(range(83));random.Random(188101+i).shuffle(pi);assert p['pi']==pi;GG=[None]*83
        for x in range(83):
            if x!=C[0]:GG[pi[x]]=pi[G[x]]
        AA=sorted(pi[x] for x in A);assert p['global_normalized_key_sha256']==digest([pi[C[0]],GG,AA])
        for raw,ss in zip(rows,p['selected']):
            renamed=[pi[x] for x in raw];assert encode([pi[x] for x in C],R,renamed[0],ss)==renamed;canonical(renamed,pi[C[0]],GG,AA);assert carriers(renamed,pi[C[0]])==[pi[x] for x in carriers(raw,C[0])];known+=len(ss)
    assert known==r['known_original_global_body_cells']==65728
    assert len(r['actual_heads'])==83
    for u,h in enumerate(r['actual_heads']):assert h=={'head':u,'full_streams_sha256':digest([carriers(row,u) for row in actual])}
    p=r['sources'][0];u=p['C'][0];G=p['G'];A=p['A'];raw=p['rows'][0];damages=0
    for kind in range(5):
        try:
            if kind==0:
                bad=G[:];labels=[x for x in range(83) if x!=u];bad[labels[0]]=bad[labels[1]];valid(u,bad,A)
            elif kind==1:
                bad=carriers(raw,u);bad[0]=u;canonical(raw,u,G,A,bad)
            elif kind==2:assert encode(p['C'],p['R'],raw[0],p['selected'][0],extra=True)==raw
            elif kind==3:
                bad=membership(u,G,A,2);bad[1][0]^=1;assert all(sum(row)==len(A) for row in bad)
            else:canonical(raw,u,[None if x==u else x for x in range(83)],A)
        except AssertionError:damages+=1
        else:raise AssertionError('DAMAGED_KEY_OR_SEMANTICS_ACCEPTED')
    out={'status':'PASS_IV_ARBITRARY_RESERVE_VALIDATION','tiny_words':words,'tiny_cells':3*words,'tiny_matrices_including_empty':matrices,'known_original_global_body_cells':known,'fresh_original_sources':32,'related_global_views':32,'source_prefix_token_coverage_range':[min(coverage),max(coverage)],'actual_heads_hash_bound':83,'actual_fit_calls':0,'native_solver_calls':0,'damage_cases':damages,'report_sha256':sha(P/'report.json'),'checker_sha256':sha(P/'check.py'),'scope':'Supplied-key equivalence, canonical replay and constant membership sums ONLY. No blind recovery, target feasibility/exclusion, language, historical key or solution.'};(P/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out),flush=True)
if __name__=='__main__':main()

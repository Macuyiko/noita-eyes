import hashlib,itertools,json,math,random
from collections import defaultdict
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parent.parent
sha=lambda b:hashlib.sha256(b).hexdigest()
canonical=lambda x:json.dumps(x,sort_keys=True,separators=(',',':')).encode()
WINDOWS=[('H1','E2',39,'E2',74,32),('H2','E4',57,'E5',58,33),('H3','E4',68,'W4',71,34)]

def slope_gate(left,right):
    assert len(left)==len(right)
    if left[0]==right[0]:return dict(status='UNKNOWN_EQUAL_ENTRIES')
    same=[i for i,(a,b) in enumerate(zip(left,right)) if a==b]
    if same:return dict(status='CONTRADICTION_ALIGNED_EQUALITY',positions=same)
    pairs=[[i,j] for i in range(len(left)) for j in range(i+1,len(left)) if left[i]==left[j] and right[i]==right[j]]
    gaps=[j-i for i,j in pairs];gcd=math.gcd(*gaps) if gaps else 0
    allowed=[a for a in range(1,83) if all(pow(a,gap,83)==1 for gap in gaps)]
    return dict(status='SLOPE_CONSTRAINT',repeat_pairs=pairs,gap_gcd=gcd,allowed=allowed)

def equations(traces):
    out=[]
    for which,t in enumerate(traces):
        for i,(a,b) in enumerate(zip(t['left'],t['right'],strict=True)):
            row=[0]*86;row[b]+=1;row[a]-=1;row[83+which]-=1
            out.append(dict(window=which,relative_position=i,left=a,right=b,row=[x%83 for x in row]))
    return out

def collision(traces):
    eq=equations(traces);basis={}
    for index,item in enumerate(eq):
        row=list(item['row']);weights={index:1}
        for p,(old,coeff) in sorted(basis.items()):
            factor=row[p]
            if factor:
                row=[(x-factor*y)%83 for x,y in zip(row,old)]
                for i,c in coeff.items():weights[i]=(weights.get(i,0)-factor*c)%83
        pivot=next((i for i,c in enumerate(row) if c),None)
        if pivot is None:continue
        inv=pow(row[pivot],-1,83);basis[pivot]=([c*inv%83 for c in row],{i:c*inv%83 for i,c in weights.items() if c})
    checked=0
    for a,b in itertools.combinations(range(83),2):
        checked+=1;row=[0]*86;row[a]=1;row[b]=82;weights={}
        for p,(old,coeff) in sorted(basis.items()):
            factor=row[p]
            if factor:
                row=[(x-factor*y)%83 for x,y in zip(row,old)]
                for i,c in coeff.items():weights[i]=(weights.get(i,0)+factor*c)%83
        if not any(row):return dict(status='FORCED_Q_COLLISION',labels=[a,b],terms=[[i,c] for i,c in sorted(weights.items()) if c],rank=len(basis),pairs_checked=checked,equations=eq)
    return dict(status='UNKNOWN_NO_FORCED_COLLISION',rank=len(basis),pairs_checked=checked,equations=eq)

def analyze(traces):
    gates=[slope_gate(t['left'],t['right']) for t in traces]
    if any(g['status']=='CONTRADICTION_ALIGNED_EQUALITY' for g in gates):return dict(status='CONTRADICTION_ALIGNED_EQUALITY',gates=gates)
    if any(g['status']!='SLOPE_CONSTRAINT' for g in gates):return dict(status='UNKNOWN_GATE',gates=gates)
    allowed=sorted(set.intersection(*(set(g['allowed']) for g in gates)))
    if allowed!=[1]:return dict(status='UNKNOWN_OTHER_SLOPES',gates=gates,allowed=allowed)
    result=collision(traces);return dict(status=result['status'],gates=gates,allowed=allowed,translation=result)

def trace(q,a,values,word,start):
    inverse=[q.index(i) for i in range(83)];out=[inverse[start]];state=start
    for p in word:state=(a*state+values[p])%83;out.append(inverse[state])
    return out

def main():
    rng=random.Random(276001);plants=[]
    for k in range(6):
        q=list(range(83));rng.shuffle(q);values=rng.sample(range(1,83),37);traces=[]
        for length in [32,33,34]:
            word=[rng.randrange(37) for _ in range(length-1)];x,y=rng.sample(range(83),2)
            traces.append(dict(left=trace(q,1,values,word,x),right=trace(q,1,values,word,y),word=word,starts=[x,y]))
        result=analyze(traces);assert result['status'] in ['UNKNOWN_NO_FORCED_COLLISION','UNKNOWN_OTHER_SLOPES']
        key=dict(q=q,a=1,values=values);plants.append(dict(key=key,key_sha256=sha(canonical(key)),input_sha256=sha(canonical(traces)),traces=traces,result=result))
    identity=list(range(83));period_two=dict(left=trace(identity,82,[7],[0]*31,1),right=trace(identity,82,[7],[0]*31,2));period_gate=slope_gate(**period_two);assert period_gate['allowed']==[1,82]
    primitive=next(a for a in range(1,83) if all(pow(a,k,83)!=1 for k in [1,2,41]))
    long_order=dict(left=trace(identity,primitive,[0],[0]*31,1),right=trace(identity,primitive,[0],[0]*31,2));long_gate=slope_gate(**long_order);assert long_gate['allowed']==list(range(1,83))
    damaged=dict(left=list(period_two['left']),right=list(period_two['right']));damaged['right'][5]=damaged['left'][5];assert slope_gate(**damaged)['status']=='CONTRADICTION_ALIGNED_EQUALITY'
    cp=R/'data/corpus.json';raw=cp.read_bytes();assert sha(raw)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    full=json.loads(raw)['full'];assert sum(map(len,full.values()))==1036;traces=[]
    for name,a,x,b,y,length in WINDOWS:traces.append(dict(name=name,left_window=[a,x,x+length],right_window=[b,y,y+length],left=full[a][x:x+length],right=full[b][y:y+length]))
    actual=analyze(traces)
    result=dict(corpus_sha256=sha(raw),code_sha256=sha(Path(__file__).read_bytes()),plan_sha256=sha((P/'PLAN.md').read_bytes()),plants=plants,edge_controls=dict(period_two=period_two,period_two_gate=period_gate,primitive=primitive,long_order=long_order,long_order_gate=long_gate,damaged=damaged),traces=traces,actual=actual,interpretation='Conditional on fixed uniform-slope feedback and all3entry-inclusive traces being identical input words after their first cells. No plaintext, language, key or general cipher-family exclusion.')
    (P/'result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(dict(plant_statuses=[p['result']['status'] for p in plants],actual_status=actual['status'],gates=actual['gates'],collision={k:v for k,v in actual.get('translation',{}).items() if k not in ['equations','terms']},certificate_terms=actual.get('translation',{}).get('terms'))))
if __name__=='__main__':main()

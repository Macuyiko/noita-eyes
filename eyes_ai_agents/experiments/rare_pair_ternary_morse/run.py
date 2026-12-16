import hashlib,itertools,json
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parent.parent
sha=lambda b:hashlib.sha256(b).hexdigest()
dump=lambda x:json.dumps(x,sort_keys=True,separators=(',',':')).encode()
catalogbytes=(ROOT/'experiments/morse_roles/codes.json').read_bytes();catalog=json.loads(catalogbytes);allowed={v:k for k,v in catalog.items()}
def packet(index):
    digits=[]
    for _ in range(4):index,d=divmod(index,3);digits.append(d)
    assert index==0;return digits[::-1]
def expand(row,h,key):
    events=[];owners=[]
    for t,v in enumerate(row[h:],h):
        if v in (0,27):events.append(3);owners.append([t,None])
        else:
            index=v-1-(v>27)
            for slot,d in enumerate(packet(index)):events.append(key[d]);owners.append([t,slot])
    return events,owners
def decode(row,h,key):
    events,owners=expand(row,h,key);code='';out=[];word=False;gapcount=0;start=0
    for i,role in enumerate(events+[2]):
        if role<2:
            if not code:start=i
            code+='.' if role==0 else '-';gapcount=0
        else:
            if code:
                if code not in allowed:return dict(valid=False,signal=code,event_span=[start,i],raw_span=[owners[start][0],owners[i-1][0]+1])
                if word and out:out.append(' ')
                out.append(allowed[code]);code='';word=False
            gapcount+=1
            if role==3 or gapcount>=2:word=True
    return dict(valid=True,text=''.join(out))
def packed(digits):
    assert len(digits)%4==0;out=[]
    for start in range(0,len(digits),4):
        value=0
        for d in digits[start:start+4]:value=value*3+d
        out.append(value+1+(value>=26))
    return out
controls=[]
for key in itertools.permutations(range(3)):
    payload=[]
    for wi,word in enumerate('THE EYES 83'.split()):
        if wi:payload.append(0 if wi==1 else 27)
        digits=[]
        for ci,ch in enumerate(word):
            if ci:digits.append(key.index(2))
            digits.extend(key.index(0 if s=='.' else 1) for s in catalog[ch])
        while len(digits)%4:digits.append(key.index(2))
        payload.extend(packed(digits))
    negative=packed([key.index(0)]*9+[key.index(2)]*3)
    assert not decode(negative,0,key)['valid']
    for h in (0,1):
        row=([50] if h else [])+payload;assert decode(row,h,key)==dict(valid=True,text='THE EYES 83')
        controls.append(dict(h=h,key=list(key),rows=row,key_sha256=sha(dump(key)),input_sha256=sha(dump(row))))
raw=(ROOT/'data/corpus.json').read_bytes();rows=json.loads(raw)['full']
assert sha(raw)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276' and sum(map(len,rows.values()))==1036
assert {v for row in rows.values() for v in row if v not in (0,27)}==set(range(83))-{0,27}
configs=[dict(h=h,key=list(key),panels={n:decode(row,h,key) for n,row in rows.items()}) for h in (0,1) for key in itertools.permutations(range(3))]
result=dict(corpus_sha256=sha(raw),code_sha256=sha(Path(__file__).read_bytes()),plan_sha256=sha((P/'PLAN.md').read_bytes()),catalog_sha256=sha(catalogbytes),controls=controls,configurations=configs,
            global_survivors=sum(all(p['valid'] for p in c['panels'].values()) for c in configs))
(P/'result.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(dict(global_survivors=result['global_survivors'],valid_panel_checks=sum(p['valid'] for c in configs for p in c['panels'].values()),panel_checks=108)))

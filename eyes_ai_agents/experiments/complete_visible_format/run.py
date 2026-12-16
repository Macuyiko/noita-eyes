import hashlib,json,random,re
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parent.parent
sha=lambda b:hashlib.sha256(b).hexdigest()

def glyph_rows(values):
    rows=[]
    for start in range(0,len(values),26):
        top=[];bottom=[]
        for i,v in enumerate(values[start:start+26]):
            a,b,c=v//25,v//5%5,v%5
            if i%2==0:top.extend((a,b));bottom.append(c)
            else:bottom.extend((b,a));top.append(c)
        rows.extend((top,bottom))
    return rows

def pack(tokens):
    words=[];n=0
    for token in tokens:
        candidate=n*7+token+1
        if candidate*7>2**64-1:words.append(n*7);n=token+1
        else:n=candidate
    if n:words.append(n*7)
    return words

def unpack(words):
    tokens=[]
    for word in words:
        assert word%7==0;word//=7;digits=[]
        while word:word,d=divmod(word,7);assert 1<=d<=6;digits.append(d-1)
        tokens.extend(digits[::-1])
    return tokens

rng=random.Random(283001)
fixtures=[]
for length in list(range(1,81))+[99,103,118,102,137,124,119,120,114]:
    v=[rng.randrange(83) for _ in range(length)];rs=glyph_rows(v)
    t=[x for row in rs for x in row+[5]];assert unpack(pack(t))==t
    fixtures.append(dict(values=v,words=pack(t)))
raw=(ROOT/'data/corpus.json').read_bytes();corpus=json.loads(raw);rows=corpus['full']
assert sha(raw)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
assert sum(map(len,rows.values()))==1036
sourcepath=ROOT/'experiments/installed_binary/extraction.json';sourcebytes=sourcepath.read_bytes();source=json.loads(sourcebytes)
originalpath=ROOT/'data/raw/messages.txt';originalbytes=originalpath.read_bytes();original={};current=None
for line in originalbytes.decode('utf-8').splitlines():
    m=re.fullmatch(r'Message (\d+) \((East|West) (\d+)\)',line)
    if m:current=corpus['names'][int(m[1])];original[current]=[]
    elif current and re.fullmatch('[0-4]+5',line):original[current].append([int(x) for x in line[:-1]])
    elif not line.strip():current=None
records=[]
for message in source['messages']:
    n=message['name'];rs=glyph_rows(rows[n]);assert rs==original[n]
    tokens=[x for row in rs for x in row+[5]];words=pack(tokens)
    native=[lo+(hi<<32) for lo,hi in message['pairs']];assert words==native
    changed=tokens[:];changed[0]=(changed[0]+1)%5;assert pack(changed)!=words
    changed=tokens[:];changed[changed.index(5)]=0;assert pack(changed)!=words
    records.append(dict(name=n,row_lengths=list(map(len,rs)),tokens=tokens,words=words))
result=dict(corpus_sha256=sha(raw),source_sha256=sha(sourcebytes),original_sha256=sha(originalbytes),
            code_sha256=sha(Path(__file__).read_bytes()),plan_sha256=sha((P/'PLAN.md').read_bytes()),
            width_trigrams_per_pair=26,records=records,fixtures=fixtures,
            total_words=sum(len(r['words']) for r in records),total_storage_tokens=sum(len(r['tokens']) for r in records),
            interpretation='All150native words exactly reconstructed from sole1036corpus with fixed26wrap and existing format; no extra word payload identified. Not a cipher or authorship proof.')
(P/'result.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({k:result[k] for k in ['total_words','total_storage_tokens','width_trigrams_per_pair']}))

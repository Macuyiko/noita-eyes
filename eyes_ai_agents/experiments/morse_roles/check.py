import hashlib,itertools,json,re,sys
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parent.parent;sys.path.insert(0,str(ROOT))
import eyes
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
r=json.loads((P/'result.json').read_text());codes=json.loads((P/'codes.json').read_text())
for field,file in [('input_sha256',ROOT/'data/corpus.json'),('code_sha256',P/'run.py'),('plan_sha256',P/'PLAN.md'),
                   ('dictionary_sha256',P/'codes.json'),('pdf_sha256',P/'itu.pdf'),('extracted_text_sha256',P/'itu.txt'),
                   ('coordinate_code_sha256',ROOT/'eyes.py'),('coordinate_input_sha256',ROOT/'data/raw/messages.txt')]:assert r[field]==sha(file)
source=json.loads((P/'source.json').read_text());assert source['sha256']==sha(P/'itu.pdf') and source['status']==200
# Independent alphabet/digit transcription from the extracted official first chart.
chart=(P/'itu.txt').read_text(encoding='utf-8').split('\f')[3];found={}
for line in chart.splitlines():
    for m in re.finditer(r'(?:^|\s)([a-z0-9])\s+([.−](?:\s*[.−])*)',line):
        label='É' if m[1]=='e' and 'accented' in line else m[1].upper()
        found[label]=re.sub(r'\s','',m[2]).replace('−','-')
assert len(found)==37 and all(codes[k]==v for k,v in found.items())
allowed={}
for label,signal in codes.items():allowed.setdefault(signal,label)
assert len(codes)==57 and len(allowed)==55 and max(map(len,allowed))==8 and '........' in allowed
c=json.loads((ROOT/'data/corpus.json').read_text())['full'];parsed,coords=eyes.parse_transcription();assert parsed==c and sum(map(len,c.values()))==1036
streams={kind:{} for kind in ['triangles','rows']}
for name,a in c.items():
    cells=[]
    for i,v in enumerate(a):
        for slot,d in enumerate((v//25,v//5%5,v%5)):cells.append((coords[name][i][slot],d))
    streams['triangles'][name]=[x[1] for x in cells]
    streams['rows'][name]=[x[1] for x in sorted(cells)]
assert all(sum(map(len,x.values()))==3108 for x in streams.values())
def tokenize(digits,key):
    roles={x:i for i,x in enumerate(key)};chars=[];indices=[]
    for i,x in enumerate(digits):
        role=roles[x]
        if role==4:continue
        chars.append('.-|/'[role]);indices.append(i)
    clean=''.join(chars);tokens=[]
    for m in re.finditer(r'[.-]+',clean):
        at=indices[m.start():m.end()]
        tokens.append(dict(signal=m[0],indices=at,span=[at[0],at[-1]+1]))
    invalid=next((t for t in tokens if t['signal'] not in allowed),None)
    words=[];space=False
    for part in re.split(r'([|/])',clean):
        if part=='/':space=True
        elif part and part!='|':
            if space and words:words.append(' ')
            words.append(allowed.get(part,'<INVALID>'));space=False
    return dict(valid=invalid is None,first_invalid=invalid,longest=max((len(t['signal']) for t in tokens),default=0),decoded=''.join(words) if invalid is None else None,tokens=tokens)
assert len(r['configurations'])==240
expected=[(traversal,list(key)) for traversal in streams for key in itertools.permutations(range(5))]
for record,(traversal,key) in zip(r['configurations'],expected):
    assert record['traversal']==traversal and record['assignment']==key
    for name,digits in streams[traversal].items():assert tokenize(digits,key)==record['panels'][name]
    assert record['all_valid']==all(x['valid'] for x in record['panels'].values())
assert not any(x['all_valid'] for x in r['configurations'])
assert sum(any(x['longest']>8 for x in item['panels'].values()) for item in r['configurations'])==188
assert r['recovery_assignments']==120 and r['invariance']=='PASS'
for key in itertools.permutations(range(5)):
    phrase='THE EYES ARE WATCHING 83';digits=[];counter=0
    for wi,word in enumerate(phrase.split()):
        if wi:digits.append(key[3])
        for ci,letter in enumerate(word):
            if ci:digits.append(key[2])
            for bit in codes[letter]:
                digits.append(key[0 if bit=='.' else 1]);counter+=1
                if counter%3==0:digits.append(key[4])
    assert tokenize(digits,key)['decoded']==phrase and not tokenize([key[0]]*9,key)['valid']
out=dict(status='PASS',result_sha256=sha(P/'result.json'),audit_code_sha256=sha(Path(__file__)),
         source_receipt_sha256=sha(P/'source.json'),configurations=240,panel_grammar_checks=2160,all_valid=0,
         over8_configurations=188,official_letter_digit_codes_reextracted=37,
         convention='Failure indices/spans are zero-based header-inclusive per-panel glyph-stream coordinates; spans half-open',
         scope='Two traversals/five bijective signal roles/official55signal alphabet; no general Morse exclusion')
(P/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))

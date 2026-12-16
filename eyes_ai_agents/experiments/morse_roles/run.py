import hashlib,itertools,json,sys
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parent.parent;sys.path.insert(0,str(ROOT))
import eyes
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
LETTERS=['.-','-...','-.-.','-..','.','..-.','--.','....','..','.---','-.-','.-..','--','-.','---','.--.','--.-','.-.','...','-','..-','...-','.--','-..-','-.--','--..']
CODE=dict(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ',LETTERS))
CODE.update(dict(zip('1234567890',['.----','..---','...--','....-','.....','-....','--...','---..','----.','-----'])))
CODE.update({'É':'..-..','.':'.-.-.-',',':'--..--',':':'---...','?':'..--..',"'":'.----.','-':'-....-','/':'-..-.','(':'-.--.',')':'-.--.-','"':'.-..-.','=':'-...-',
             '<UNDERSTOOD>':'...-.','<ERROR>':'........','+':'.-.-.','<INVITATION>':'-.-','<WAIT>':'.-...','<END>':'...-.-','<START>':'-.-.-','×':'-..-','@':'.--.-.'})
ALLOWED={}
for label,signal in CODE.items():ALLOWED.setdefault(signal,label)
def streams(c):
    parsed,coords=eyes.parse_transcription();assert parsed==c
    out={k:{} for k in ['triangles','rows']}
    for n,a in c.items():
        glyphs=[]
        for i,value in enumerate(a):
            for slot,d in enumerate((value//25,value//5%5,value%5)):
                glyphs.append(dict(digit=d,raw_position=i,slot=slot,row=coords[n][i][slot][0],column=coords[n][i][slot][1]))
        out['triangles'][n]=glyphs
        out['rows'][n]=sorted(glyphs,key=lambda x:(x['row'],x['column']))
    return out
def decode(glyphs,assignment):
    roles={x:i for i,x in enumerate(assignment)};pending=[];tokens=[];words=[];space=False
    for i,item in enumerate(glyphs+[dict(digit=assignment[2])]):
        role=roles[item['digit']]
        if role in (0,1):pending.append((i,'.' if role==0 else '-'))
        elif role in (2,3):
            if pending:
                signal=''.join(z for k,z in pending);indices=[k for k,z in pending]
                tokens.append(dict(signal=signal,indices=indices,span=[indices[0],indices[-1]+1]))
                if space and words:words.append(' ')
                words.append(ALLOWED.get(signal,'<INVALID>'));space=False;pending=[]
            if role==3:space=True
    invalid=next((x for x in tokens if x['signal'] not in ALLOWED),None)
    return dict(valid=invalid is None,first_invalid=invalid,longest=max((len(x['signal']) for x in tokens),default=0),
                decoded=''.join(words) if invalid is None else None,tokens=tokens)
def synthetic(assignment):
    symbols=[];bits=0;words='THE EYES ARE WATCHING 83'.split()
    for wi,word in enumerate(words):
        for ci,ch in enumerate(word):
            for bit in CODE[ch]:
                symbols.append(assignment[0 if bit=='.' else 1]);bits+=1
                if bits%3==0:symbols.append(assignment[4])
            if ci<len(word)-1:symbols.append(assignment[2])
        if wi<len(words)-1:symbols.append(assignment[3])
    return [dict(digit=x) for x in symbols]
def main():
    cp=ROOT/'data/corpus.json';assert sha(cp)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    c=json.loads(cp.read_text())['full'];assert sum(map(len,c.values()))==1036
    assignments=list(itertools.permutations(range(5)))
    for key in assignments:
        assert decode(synthetic(key),key)['decoded']=='THE EYES ARE WATCHING 83'
        assert not decode([dict(digit=key[0]) for _ in range(9)],key)['valid']
    source=streams(c);assert all(sum(map(len,d.values()))==3108 for d in source.values())
    (P/'codes.json').write_text(json.dumps(CODE,ensure_ascii=False,indent=2)+'\n')
    results=[];rename=(2,4,1,0,3)
    for traversal,panels in source.items():
        for key in assignments:
            record=dict(traversal=traversal,assignment=key,panels={})
            for n,glyphs in panels.items():
                decoded=decode(glyphs,key);record['panels'][n]=decoded
                moved=[dict(digit=rename[x['digit']]) for x in glyphs]
                assert decode(moved,tuple(rename[x] for x in key))==decoded
            record['all_valid']=all(x['valid'] for x in record['panels'].values());results.append(record)
    out=dict(input_sha256=sha(cp),code_sha256=sha(Path(__file__)),plan_sha256=sha(P/'PLAN.md'),
             dictionary_sha256=sha(P/'codes.json'),pdf_sha256=sha(P/'itu.pdf'),extracted_text_sha256=sha(P/'itu.txt'),
             coordinate_code_sha256=sha(ROOT/'eyes.py'),coordinate_input_sha256=sha(ROOT/'data/raw/messages.txt'),
             configurations=results,recovery_assignments=120,invariance='PASS')
    (P/'result.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps(dict(configurations=len(results),all_valid=sum(x['all_valid'] for x in results),
                         max8_failures=sum(any(v['longest']>8 for v in x['panels'].values()) for x in results),unique_codes=len(ALLOWED))))
if __name__=='__main__':main()

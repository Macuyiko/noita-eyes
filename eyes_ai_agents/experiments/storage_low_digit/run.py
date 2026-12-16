import hashlib,json
from pathlib import Path
H=Path(__file__).resolve().parent;R=H.parent.parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def divide7(n):
    hi,lo=divmod(n,2**32);qh,rem=divmod(hi,7);ql,_=divmod(rem*2**32+lo,7)
    return qh*2**32+ql
def native(n):
    # Numeric emissions only: actual formatter/append calls see these same values.
    reverse=[]
    while n>7:
        n=divide7(n);reverse.append(n-7*divide7(n)-1)
    return reverse[::-1]
def digits(n):
    out=[]
    while n:n,d=divmod(n,7);out.append(d)
    return out[::-1] or [0]
def main():
    old=json.loads((R/'experiments/supplied_hex_script/result.json').read_bytes());records=[];variants=0;panels=[]
    for panel in old['records']:
        tokens=[]
        for index,word in enumerate(panel['words']):
            word=int(word,0) if isinstance(word,str) else word
            d=digits(word);assert d[-1]==0 and all(1<=v<=6 for v in d[:-1]);expected=[v-1 for v in d[:-1]]
            assert native(word)==expected
            alternatives=[]
            for low in range(7):
                w=word+low;assert w<2**64 and native(w)==expected and divide7(w)==word//7
                alternatives.append(w);variants+=1
            tokens+=expected;records.append(dict(panel=panel['name'],word_index=index,word=word,base7=''.join(map(str,d)),tokens=expected,alternatives=alternatives))
        assert tokens==panel['tokens'];panels.append(dict(name=panel['name'],tokens=len(tokens)))
    assert len(records)==150 and variants==1050 and records[-1]['word']==0x8c
    dis=json.loads((R/'experiments/installed_binary/disassembly.json').read_bytes());listing=[i for i in dis['instructions'] if 0x61fd20<=i['va']<=0x61fdb6]
    assert listing and listing[0]['va']==0x61fd20
    helper=json.loads((H/'helper.json').read_bytes());assert helper['exe_sha256']==dis['executable_sha256']
    r=dict(records=records,panels=panels,variant_count=variants,example=dict(packed=140,packed_base7='260',packed_tokens=native(140),unpadded=20,unpadded_base7='26',unpadded_tokens=native(20),same_output_packed_integers=list(range(140,147))),small=[dict(n=n,base7=''.join(map(str,digits(n))),tokens=native(n)) for n in range(50)],decoder_listing=listing,native_exe_sha256=helper['exe_sha256'],scope='Inspected numeric loop drops least-significant base7 digit without checking its value; intended authoring reason not established',hashes={str(p.relative_to(R)).replace('\\','/'):sha(p) for p in [H/'PLAN.md',H/'run.py',H/'helper.bin',H/'helper.json',R/'experiments/supplied_hex_script/result.json',R/'experiments/installed_binary/disassembly.json',R/'data/corpus.json']})
    (H/'result.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(dict(words=len(records),variants=variants,example=r['example'],scope=r['scope'])))

if __name__=='__main__':main()

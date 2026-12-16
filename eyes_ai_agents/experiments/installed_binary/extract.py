"""Collect actual operands, then independently decode their serialized glyphs."""
import hashlib,json
from pathlib import Path
import operands
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def glyphs(pairs):
    stream=[]
    for low,high in pairs:
        word=low+(high<<32);assert word%7==0;value=word//7;digits=[]
        while value:digits.append(value%7);value//=7
        assert digits and all(1<=v<=6 for v in digits);stream.extend(v-1 for v in digits[::-1])
    rows=[];row=[]
    for v in stream:
        if v==5:assert row;rows.append(row);row=[]
        else:assert 0<=v<5;row.append(v)
    assert not row and len(rows)%2==0
    values=[]
    for top,bottom in zip(rows[::2],rows[1::2]):
        assert (len(top)+len(bottom))%3==0;n=(len(top)+len(bottom))//3
        for k in range(n):
            j=3*(k//2)
            a,b,c=(top[j],top[j+1],bottom[j]) if k%2==0 else (bottom[j+2],bottom[j+1],top[j+2])
            values.append(25*a+5*b+c)
    return dict(tokens=stream,glyph_rows=rows,trigrams=values)
assert json.loads((HERE/'preflight.json').read_text())['status']=='PASS'
listing=json.loads((HERE/'disassembly.json').read_text());collected=operands.collect(listing['instructions'])
corpus=ROOT/'data/corpus.json';assert sha(corpus)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276';actual=json.loads(corpus.read_text());messages=[]
assert len(collected['cases'])==len(actual['names'])
for case,name in zip(collected['cases'],actual['names']):
    decoded=glyphs(case['pairs']);assert decoded['trigrams']==actual['full'][name]
    messages.append(dict(name=name,**case,decoded=decoded))
report=dict(status='MATCH_LOCAL_BINARY_ONLY',messages=messages,word_pairs=sum(len(c['pairs']) for c in messages),glyph_tokens=sum(len(c['decoded']['tokens']) for c in messages),trigrams=sum(len(c['decoded']['trigrams']) for c in messages),common_append_target_va=collected['common_append_target_va'],constructor_end_va=collected['constructor_end_va'],local_executable_sha256=listing['executable_sha256'],file_to_va_shift=listing['file_to_va_shift'],coordinate_convention='Cipher positions zero-based/header-inclusive/half-open. Machine addresses tagged VA; file offsets=VA-file_to_va_shift.',corpus_sha256=sha(corpus),disassembly_sha256=sha(HERE/'disassembly.json'),preflight_sha256=sha(HERE/'preflight.json'),code={f:sha(HERE/f) for f in ['PROTOCOL.md','scan.py','disassemble.py','operands.py','preflight.py','extract.py']},meaning='All9localbinary operand tables independently decoded to1036knownsymbols. Expected wordvalues located windows but did not supply/fill extracted operands. No pristine-depot/original-build or cipher/creator authentication; no recovered plaintext.')
(HERE/'extraction.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items() if k!='messages'},indent=2));print([(m['name'],len(m['pairs']),len(m['decoded']['trigrams'])) for m in messages])

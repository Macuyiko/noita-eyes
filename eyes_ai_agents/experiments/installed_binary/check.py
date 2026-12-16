"""Independent finite byte-grammar/branch collector; no Capstone/producer import."""
import copy,hashlib,json,re,struct
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def read(p):return json.loads(Path(p).read_text())
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def integer(b):return int.from_bytes(b,'little')
def signed(b):return int.from_bytes(b,'little',signed=True)
def relative(data,at,length):return at+length+signed(data[at+length-4:at+length])
def raw_tables(data,lo,hi):
    # Locate test-eax/jne followed at its target by cmp-eax,1; no word constants.
    found=[]
    for start in range(lo,hi-8):
        if data[start:start+4]==b'\x85\xc0\x0f\x85':
            destination=relative(data,start+2,6)
            if data[destination:destination+3]==b'\x83\xf8\x01':found.append(start)
    assert len(found)==1;at=found[0];conditions=[];case=0
    while True:
        expected=b'\x85\xc0' if case==0 else b'\x83\xf8'+bytes([case]);size=len(expected)
        if data[at:at+size]!=expected:break
        jump=at+size;assert data[jump:jump+2]==b'\x0f\x85';nextcase=relative(data,jump,6);assert jump<nextcase<hi
        conditions.append((case,at,jump+6));at=nextcase;case+=1
    end=at;results=[];targets=set()
    for number,condition,body in conditions:
        at=body;fields={};pairs=[];stores=[];visited=set()
        while at!=end:
            assert lo<=at<hi and at not in visited;visited.add(at)
            if data[at:at+3] in [b'\xc7\x45\xb4',b'\xc7\x45\xb8']:
                slot=int(data[at+2]==0xb8);assert slot not in fields;fields[slot]=integer(data[at+3:at+7]);stores.append((at,slot,fields[slot]));at+=7
            elif data[at:at+3] in [b'\x8d\x45\xb4',b'\x8d\x4d\xa8']:at+=3
            elif data[at]==0x50:at+=1
            elif data[at]==0xe8:
                targets.add(relative(data,at,5));assert set(fields)=={0,1};pairs.append([fields[0],fields[1]]);fields={};at+=5
            elif data[at]==0xe9:
                destination=relative(data,at,5);assert destination>at;at=destination
            else:raise AssertionError('Unsupported constructor byte '+hex(at))
        assert not fields and pairs;results.append(dict(case=number,pairs=pairs,stores=stores,condition=condition))
    assert len(targets)==1
    return results,end,next(iter(targets))
def codec(pairs):
    reversed_tokens=[]
    for low,high in reversed(pairs):
        value=low+high*4294967296;assert value%7==0;value//=7
        while value:
            value,digit=divmod(value,7);assert 1<=digit<=6;reversed_tokens.append(digit-1)
    tokens=reversed_tokens[::-1];rows=[];word=[]
    for token in tokens:
        if token==5:rows.append(word);word=[]
        else:word.append(token)
    assert not word and all(rows) and len(rows)%2==0
    symbols=[]
    for index in range(0,len(rows),2):
        top,bottom=rows[index:index+2];u=d=0;upright=True
        while u<len(top) or d<len(bottom):
            if upright:triple=[top[u],top[u+1],bottom[d]];u+=2;d+=1
            else:triple=[bottom[d+1],bottom[d],top[u]];u+=1;d+=2
            value=0
            for x in triple:value=5*value+x
            symbols.append(value);upright=not upright
    # Independently recover overflow-limited word boundaries, not given lengths.
    packed=[];value=0
    for token in tokens:
        proposal=value*7+token+1
        if proposal*7>2**64-1:
            done=value*7;packed.append([done&0xffffffff,done>>32]);value=token+1
        else:value=proposal
    done=value*7;packed.append([done&0xffffffff,done>>32]);assert packed==pairs
    return symbols,tokens,rows

scan=read(HERE/'scan.json');report=read(HERE/'extraction.json');dis=read(HERE/'disassembly.json');exe=Path(scan['reports'][0]['path']);data=exe.read_bytes();assert sha(exe)==report['local_executable_sha256']==scan['reports'][0]['sha256']
assert sha(HERE/'disassembly.json')==report['disassembly_sha256'];assert sha(HERE/'preflight.json')==report['preflight_sha256']
for name,h in report['code'].items():assert sha(HERE/name)==h
# Independent PE file-offset/VA mapping.
pe=integer(data[60:64]);assert data[pe:pe+4]==b'PE\0\0';count=integer(data[pe+6:pe+8]);opt=integer(data[pe+20:pe+22]);image=integer(data[pe+24+28:pe+24+32]);sections=pe+24+opt;shifts=[]
for k in range(count):
    at=sections+40*k;offset=integer(data[at+20:at+24]);size=integer(data[at+16:at+20]);rva=integer(data[at+12:at+16])
    if offset<=dis['disassembly_start_file_offset']<offset+size:shifts.append(image+rva-offset)
assert shifts==[report['file_to_va_shift']];shift=shifts[0]
lo,hi=dis['merged_file_ranges'][0];assert hi-lo<=9*4096 and data[lo:hi]==(HERE/'selected_window.bin').read_bytes()
tables,end,target=raw_tables(data,lo,hi);assert len(tables)==9 and end+shift==report['constructor_end_va'] and target+shift==report['common_append_target_va']
corpus=read(ROOT/'data/corpus.json');assert sha(ROOT/'data/corpus.json')==report['corpus_sha256']
source=ROOT/'experiments/input_provenance/resources/xkeeper.php';pinned=[(int(a,16),int(b,16)) for a,b in re.findall(r'\[\s*(0x[0-9a-f]+),\s*(0x[0-9a-f]+)\s*\]',source.read_text())];allpairs=[];checks=[]
for raw,stored,name in zip(tables,report['messages'],corpus['names']):
    assert raw['pairs']==stored['pairs'] and raw['case']==stored['case']
    expected=[(s['va']-shift,s['slot'],s['value']) for s in stored['stores']];assert raw['stores']==expected
    symbols,tokens,rows=codec(raw['pairs']);assert symbols==corpus['full'][name]==stored['decoded']['trigrams'];assert tokens==stored['decoded']['tokens'] and rows==stored['decoded']['glyph_rows']
    allpairs.extend(tuple(p) for p in raw['pairs']);checks.append(dict(name=name,pairs=len(raw['pairs']),tokens=len(tokens),symbols=len(symbols),raw_store_operands=len(raw['stores'])))
assert allpairs==pinned
# Three genuine damaged inputs to the actual validation paths, never disk edits.
negatives=[]
bad=bytearray(data);first=tables[0]['stores'][0][0];bad[first+3]^=1
changed,_,_=raw_tables(bytes(bad),lo,hi)
try:assert [t['pairs'] for t in changed]==[t['pairs'] for t in tables]
except AssertionError:negatives.append('changed actual immediate')
else:raise AssertionError('Damaged immediate accepted')
bad=bytearray(data);second=tables[1]['condition'];assert bad[second:second+3]==b'\x83\xf8\x01';bad[second+2]=2
try:raw_tables(bytes(bad),lo,hi)
except AssertionError:negatives.append('changed case selector')
else:raise AssertionError('Damaged selector accepted')
wrong=copy.deepcopy(tables);wrong[0]['pairs'],wrong[1]['pairs']=wrong[1]['pairs'],wrong[0]['pairs']
try:
    for table,name in zip(wrong,corpus['names']):assert codec(table['pairs'])[0]==corpus['full'][name]
except AssertionError:negatives.append('swapped message arrays')
else:raise AssertionError('Swapped arrays accepted')
result=dict(status='PASS_LOCAL_BINARY_TRACE',executable_sha256=sha(exe),source_table_sha256=sha(source),extraction_sha256=sha(HERE/'extraction.json'),code_sha256=sha(HERE/'check.py'),messages=checks,word_pairs=len(allpairs),trigrams=sum(c['symbols'] for c in checks),raw_case_count=len(tables),constructor_end_file_offset=end,common_append_target_file_offset=target,selected_unique_bytes=hi-lo,negative_checks=negatives,preflight=read(HERE/'preflight.json'),scope='Independent raw C7/LEA/PUSH/CALL/JMP finite grammar, selector/relative branches, all300store operands inclshared tails, base7decode, greedy reencode and full1036trigrams. No Capstone/producer imports, game execution, helper-function proof, pristine depot/original-build/creator authentication or decryption.')
(HERE/'audit.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k!='preflight'},indent=2))

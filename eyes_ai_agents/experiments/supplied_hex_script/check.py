import ast,collections,hashlib,json,struct
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parents[1]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    r=json.loads((P/'result.json').read_bytes());snapshot=P/'script_snapshot.py';source=Path(r['source_path']);assert sha(source)==sha(snapshot)==r['source_sha256']
    for name,digest in r['hashes'].items():assert sha(P/name)==digest
    corpus=json.loads((R/'data/corpus.json').read_bytes());native=json.loads((R/'experiments/installed_binary/extraction.json').read_bytes());assert sha(R/'data/corpus.json')==r['corpus_sha256'] and sha(R/'experiments/installed_binary/extraction.json')==r['native_extraction_sha256']
    text=snapshot.read_text(encoding='utf-8-sig');tree=ast.parse(text);active=[]
    for node in tree.body:
        if isinstance(node,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='hex_vals_from_disassembly' for t in node.targets):active=ast.literal_eval(node.value)
    comments=[]
    for line in text.splitlines():
        if line.lstrip().startswith('#'):
            content=line.lstrip()[1:].strip().rstrip(',')
            if content.startswith('[0x'):comments.append(ast.literal_eval(content))
    assert len(active)==r['active_panels']==1 and len(comments)==r['commented_panels']==8;arrays=active+comments
    exe=Path('D:/SteamLibrary/steamapps/common/Noita/noita.exe').read_bytes();assert hashlib.sha256(exe).hexdigest()==native['local_executable_sha256']
    u16=lambda off:struct.unpack_from('<H',exe,off)[0]
    u32=lambda off:struct.unpack_from('<I',exe,off)[0]
    pe=u32(0x3c);assert exe[pe:pe+4]==b'PE\0\0';optional=pe+24;assert u16(optional)==0x10b;base=u32(optional+28);section_start=optional+u16(pe+20)
    def locate(va):
        rva=va-base
        for k in range(u16(pe+6)):
            s=section_start+40*k;start=u32(s+12);size=u32(s+16)
            if start<=rva<start+size:return u32(s+20)+rva-start
        raise AssertionError('unmapped VA')
    groups=collections.defaultdict(list);pairgroups=collections.defaultdict(list);word_count=field_count=zeros=boundary_checks=symbols=0;MAX=2**64-1
    for index,(record,fields,message,name) in enumerate(zip(r['records'],arrays,native['messages'],corpus['names'])):
        assert record['name']==message['name']==name and record['source_role']==('ACTIVE' if index==0 else 'COMMENTED_REFERENCE')
        assert record['fields']==[f'0x{v:08X}' for v in fields] and fields==[v for pair in message['pairs'] for v in pair]
        observed=[]
        for store in message['stores']:
            code=bytes.fromhex(store['bytes']);offset=locate(store['va']);assert exe[offset:offset+len(code)]==code and int.from_bytes(code[-4:],'little')==store['value'];observed.append(store['value']);field_count+=1
        assert observed==fields;words=[int(w,16) for w in record['words']];tokens=[];lengths=[]
        for i,(lo,hi) in enumerate(message['pairs']):
            word=lo+hi*2**32;assert words[i]==word and 0<word<=MAX;power=1
            while power*7<=word:power*=7
            remaining=word;digits=[]
            while power:
                digit=remaining//power;remaining-=digit*power;digits.append(digit);power//=7
            s=''.join(map(str,digits));assert s==record['base7_words'][i] and digits[-1]==0 and all(1<=d<=6 for d in digits[:-1]);zeros+=digits.count(0);tokens.extend(d-1 for d in digits[:-1]);lengths.append(len(digits)-1);word_count+=1
            assert sum(d*7**j for j,d in enumerate(reversed(digits)))==word
            pairgroups[(lo,hi)].append([name,i]);groups[lo].append([name,i,'low32']);groups[hi].append([name,i,'high32'])
        assert tokens==record['tokens'];rows=[];part=[]
        for value in tokens:
            if value==5:rows.append(part);part=[]
            else:part.append(value)
        assert not part and len(rows)%2==0 and list(map(len,rows))==record['row_lengths'];values=[]
        for top,bottom in zip(rows[::2],rows[1::2]):
            a=b=0;up=True
            while a<len(top) or b<len(bottom):
                if up:x,y,z=top[a],top[a+1],bottom[b];a+=2;b+=1
                else:x,y,z=bottom[b+1],bottom[b],top[a];a+=1;b+=2
                values.append(x*25+y*5+z);up=not up
        assert values==record['decoded_values']==corpus['full'][name];symbols+=len(values)
        # Independent complete re-encoding: direct stride triangle positions,
        # power sums and maximum feasible prefix, not producer's accumulator.
        reconstructed=[]
        for start in range(0,len(values),26):
            block=values[start:start+26];count=len(block);top=[None]*((3*count+1)//2);bottom=[None]*(3*count//2)
            for i,v in enumerate(block):
                x=v//25;y=v//5%5;z=v%5;column=3*(i//2)
                if i%2==0:top[column:column+2]=[x,y];bottom[column]=z
                else:bottom[column+1:column+3]=[y,x];top[column+2]=z
            reconstructed.extend(top+[5]+bottom+[5])
        assert reconstructed==tokens;at=0;rebuilt=[]
        while at<len(tokens):
            choices=[]
            for count in range(1,min(23,len(tokens)-at)+1):
                number=sum((tokens[at+j]+1)*7**(count-j) for j in range(count))
                if number<=MAX:choices.append((count,number))
            count,number=max(choices);rebuilt.extend([number%2**32,number//2**32]);at+=count
        assert rebuilt==fields and record['regenerated_fields']==record['fields']
        at=0
        for i,length in enumerate(lengths):
            at+=length
            if at<len(tokens):assert words[i]*7+(tokens[at]+1)*7>MAX;boundary_checks+=1
    duplicate_dwords=[dict(value=f'0x{v:08X}',occurrences=locations) for v,locations in sorted(groups.items()) if len(locations)>1]
    duplicate_pairs=[dict(low=f'0x{a:08X}',high=f'0x{b:08X}',occurrences=locations) for (a,b),locations in sorted(pairgroups.items()) if len(locations)>1]
    assert duplicate_dwords==r['duplicate_dwords'] and duplicate_pairs==r['duplicate_pairs'] and len(groups)==r['distinct_dword_values']==284
    assert field_count==r['logical_dword_fields']==300 and word_count==r['native_words']==150 and symbols==1036 and boundary_checks==141 and zeros==r['total_base7_zeros']==150 and r['internal_payload_zeros']==0
    example=r['first_example'];assert example['low']=='0x5634505C' and example['high']=='0xACF68674' and int(example['base7'],7)==int(example['uint64'],16)==0xACF686745634505C and example['payload_before_subtract']==example['base7'][:-1]
    counter=r['unrestricted_zero_deletion'];assert counter['integers']==[int(x,7) for x in counter['base7_inputs']] and [s.replace('0','') for s in counter['base7_inputs']]==counter['zero_deleted']==['11','11'] and len(set(counter['integers']))==2
    split=r['chunk_boundary_ambiguity'];assert split['one_word']==[int('1230',7)] and split['two_words']==[int('10',7),int('230',7)] and ''.join(s[:-1] for s in ['10','230'])==split['shared_nonzero_payload']=='123'
    receipt=dict(status='PASS',supplied_script_executed=False,supplied_script_unchanged=True,native_executable_sha256=hashlib.sha256(exe).hexdigest(),logical_native_fields_checked=field_count,native_words=word_count,canonical_symbols=symbols,greedy_boundaries=boundary_checks,base7_zeros=zeros,internal_payload_zeros=0,exact_duplicate_dword_groups=len(duplicate_dwords),exact_duplicate_pair_groups=len(duplicate_pairs),result_sha256=sha(P/'result.json'),checker_sha256=sha(Path(__file__)))
    (P/'check.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8');print(json.dumps(receipt,indent=2))

if __name__=='__main__':main()

import ast,collections,hashlib,json,re
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parents[1]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
canonical=lambda o:json.dumps(o,sort_keys=True,separators=(',',':')).encode()
SOURCE=Path('C:/Users/Seppe/Downloads/build_process_from_bin_hex_to_eye_strings.py')

def read_arrays(text):
    tree=ast.parse(text);active=next(ast.literal_eval(n.value) for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='hex_vals_from_disassembly' for t in n.targets))
    commented=[ast.literal_eval(m[1]) for m in re.finditer(r'^#\s*(\[[^\r\n]+\])[,]?\s*$',text,re.M)]
    return active,commented

def base7(n):
    if not n:return '0'
    out=''
    while n:n,d=divmod(n,7);out=str(d)+out
    return out

def rows(values):
    result=[]
    for start in range(0,len(values),26):
        top=[];bottom=[]
        for i,v in enumerate(values[start:start+26]):
            a,b,c=v//25,v//5%5,v%5
            if i%2==0:top.extend([a,b]);bottom.append(c)
            else:bottom.extend([b,a]);top.append(c)
        result.extend([top,bottom])
    return result

def pack(tokens):
    words=[];current=0
    for t in tokens:
        candidate=7*current+t+1
        if 7*candidate>2**64-1:words.append(7*current);current=t+1
        else:current=candidate
    if current:words.append(7*current)
    return words

def script_steps(fields):
    words=[fields[i]+(fields[i+1]<<32) for i in range(0,len(fields),2)];digits=[base7(w) for w in words];all_digits=''.join(digits);without=all_digits.replace('0','');tokens=[int(c)-1 for c in without];glyphrows=[];start=0
    for i,t in enumerate(tokens):
        if t==5:glyphrows.append(tokens[start:i]);start=i+1
    assert start==len(tokens) and len(glyphrows)%2==0
    top=[v for row in glyphrows[::2] for v in row];bottom=[v for row in glyphrows[1::2] for v in row];triples=[];shift=0
    # Literal indexing used in the supplied script, without executing its code.
    for i in range(len(top)):
        if i%2==0:triples.extend([top[i+shift],top[i+shift+1],bottom[i+shift]])
        else:triples.extend([bottom[i+shift+1],bottom[i+shift],top[i+shift+1]]);shift+=1
        if i+shift+1==len(bottom):break
    values=[25*triples[i]+5*triples[i+1]+triples[i+2] for i in range(0,len(triples),3)]
    return words,digits,tokens,values

def main():
    source=SOURCE.read_bytes();(P/'script_snapshot.py').write_bytes(source);active,commented=read_arrays(source.decode('utf-8-sig'));assert len(active)==1 and len(commented)==8
    corpus=json.loads((R/'data/corpus.json').read_bytes());native=json.loads((R/'experiments/installed_binary/extraction.json').read_bytes());names=corpus['names'];arrays=active+commented;assert [m['name'] for m in native['messages']]==names and sum(map(len,corpus['full'].values()))==1036
    records=[];groups=collections.defaultdict(list);pairgroups=collections.defaultdict(list)
    for index,(name,fields,message) in enumerate(zip(names,arrays,native['messages'])):
        assert fields==[v for pair in message['pairs'] for v in pair]
        words,digits,tokens,values=script_steps(fields);assert values==corpus['full'][name] and len(words)==len(message['pairs'])
        glyphrows=rows(values);expected_tokens=[v for row in glyphrows for v in row+[5]];assert expected_tokens==tokens and pack(tokens)==words
        generated=[part for word in pack(tokens) for part in [word&0xffffffff,word>>32]];assert generated==fields
        for wi,word in enumerate(words):
            text=digits[wi];assert text[-1]=='0' and '0' not in text[:-1] and all(c in '123456' for c in text[:-1]);pairgroups[(fields[2*wi],fields[2*wi+1])].append([name,wi])
            for half in (0,1):groups[fields[2*wi+half]].append([name,wi,'low32' if half==0 else 'high32'])
        records.append(dict(name=name,source_role='ACTIVE' if index==0 else 'COMMENTED_REFERENCE',fields=[f'0x{v:08X}' for v in fields],words=[f'0x{w:016X}' for w in words],base7_words=digits,row_lengths=list(map(len,glyphrows)),tokens=tokens,decoded_values=values,regenerated_fields=[f'0x{v:08X}' for v in generated]))
    duplicates=[dict(value=f'0x{v:08X}',occurrences=locations) for v,locations in sorted(groups.items()) if len(locations)>1];pairs=[dict(low=f'0x{a:08X}',high=f'0x{b:08X}',occurrences=locations) for (a,b),locations in sorted(pairgroups.items()) if len(locations)>1]
    first=records[0];unrestricted=dict(base7_inputs=['1010','110'],integers=[int('1010',7),int('110',7)],zero_deleted=['11','11']);chunking=dict(one_word=[int('1230',7)],two_words=[int('10',7),int('230',7)],shared_nonzero_payload='123')
    result=dict(source_path=str(SOURCE),source_sha256=hashlib.sha256(source).hexdigest(),corpus_sha256=sha(R/'data/corpus.json'),native_extraction_sha256=sha(R/'experiments/installed_binary/extraction.json'),active_panels=1,commented_panels=8,records=records,duplicate_dwords=duplicates,duplicate_pairs=pairs,distinct_dword_values=len(groups),logical_dword_fields=sum(len(a) for a in arrays),native_words=sum(len(r['words']) for r in records),total_base7_zeros=sum(s.count('0') for r in records for s in r['base7_words']),internal_payload_zeros=0,all_words_regenerated=True,first_example=dict(low=first['fields'][0],high=first['fields'][1],uint64=first['words'][0],base7=first['base7_words'][0],payload_before_subtract=first['base7_words'][0][:-1]),unrestricted_zero_deletion=unrestricted,chunk_boundary_ambiguity=chunking,
      hashes={p.name:sha(p) for p in [P/'PLAN.md',P/'run.py',P/'script_snapshot.py']})
    (P/'result.json').write_bytes(canonical(result)+b'\n');print(json.dumps({k:result[k] for k in ['active_panels','commented_panels','logical_dword_fields','native_words','distinct_dword_values','total_base7_zeros','internal_payload_zeros','first_example']},indent=2));print('EXACT DWORD DUPLICATES',json.dumps(duplicates,indent=2));print('EXACT PAIR DUPLICATES',json.dumps(pairs,indent=2))

if __name__=='__main__':main()

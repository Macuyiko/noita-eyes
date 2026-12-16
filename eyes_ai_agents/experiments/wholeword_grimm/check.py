"""Independent scanner and direct mapping audit; does not import producer."""
import array, gzip, hashlib, json, sys, unicodedata
from pathlib import Path
P=Path(__file__).resolve().parent; R=P.parents[1]
sha=lambda b:hashlib.sha256(b).hexdigest()
canonical=lambda x:json.dumps(x,sort_keys=True,separators=(',',':')).encode()

def tokenize(path):
    lines=path.read_bytes().decode('utf-8-sig').splitlines(keepends=True)
    a=next(i for i,s in enumerate(lines) if s.startswith('*** START OF ') and s.rstrip().endswith('***'))
    b=next(i for i,s in enumerate(lines) if s.startswith('*** END OF ') and s.rstrip().endswith('***'))
    assert a<b
    text=unicodedata.normalize('NFC',''.join(lines[a+1:b])).lower()
    result=[]; current=[]
    for c in text:
        if c.isalnum() or c=='_': current.append(c)
        elif current: result.append(''.join(current)); current=[]
    if current: result.append(''.join(current))
    return result

def constraints(row,h):
    groups={}
    for i,c in enumerate(row[h:2*len(row)//3]): groups.setdefault(c,[]).append(i)
    return sorted(([positions[0],i] for positions in groups.values() for i in positions[1:]),key=lambda p:p[1])

def audit_scan(row,source,h,record,certificate=None):
    pairs=constraints(row,h)
    assert record['pairs']==pairs and record['fit_raw']==[h,2*len(row)//3]
    count=max(0,len(source)-len(row)+h+1)
    assert record['count']==count
    if certificate is not None: assert len(certificate)==count
    survivors=[]
    for start in range(count):
        failure=0
        for k,(a,b) in enumerate(pairs,1):
            if source[start+a]!=source[start+b]: failure=k; break
        if certificate is not None: assert certificate[start]==failure
        if not failure: survivors.append(start)
    assert survivors==record['survivors']
    return count

def main():
    result=json.loads((P/'result.json').read_bytes())
    for path,digest in result['inputs'].items(): assert sha((R/path).read_bytes())==digest
    assert sha((P/'run.py').read_bytes())==result['code_sha256']
    assert sha((P/'PLAN.md').read_bytes())==result['plan_sha256']
    corpus=json.loads((R/'data/corpus.json').read_bytes()); rows=corpus['full']
    assert list(rows)==corpus['names'] and sum(map(len,rows.values()))==1036
    ci=json.loads((R/'experiments/omission_actual/inputs.json').read_bytes())
    full=next(c['full'] for c in ci['cases'] if c['name']=='control'); assert len(full)==9
    controls=dict(zip(corpus['names'],full))
    paths=dict(en='experiments/english_grimm_source/raw_2591.txt',fi='experiments/lumikki_rank_source/raw_collection.txt',de='experiments/german_homophony/de.txt')
    sources={k:tokenize(R/path) for k,path in paths.items()}
    checked=0; calibration_windows=0
    assert len(result['calibration'])==2
    for plant in result['calibration']:
        h=plant['h']; key=plant['key']; source=plant['source']
        assert len(key)==83 and len(set(key))==83
        rebuilt=[]; starts={}
        for n,row in rows.items():
            starts[n]=len(rebuilt); rebuilt.extend(key[c] for c in row[h:]); rebuilt.append(f'separator{n}')
        assert source==rebuilt and plant['true_starts']==starts
        for n,row in rows.items():
            calibration_windows+=audit_scan(row,source,h,plant['scans'][n])
            assert starts[n] in plant['scans'][n]['survivors']
        witness=plant['result']; frozen=witness['frozen']; mapping={int(k):v for k,v in frozen['mapping'].items()}
        assert witness['status']=='FROZEN_PREFIX_WITNESS' and sha(canonical(frozen))==witness['frozen_sha256']
        for n,row in rows.items():
            at=frozen['starts'][n]; end=2*len(row)//3
            assert at in plant['scans'][n]['survivors']
            assert [mapping[c] for c in row[h:end]]==source[at:at+end-h]
            reserve=witness['reserve'][n]
            assert reserve['predictions']==[mapping.get(c) for c in row[end:]]
            assert reserve['expected']==source[at+end-h:at+len(row)-h]
            assert reserve['predictions']==reserve['expected']
            assert reserve['correct']==len(row)-end and reserve['unknown']==0
    expected={(lang,label,h) for lang in paths for label in ('actual','control') for h in (0,1)}
    assert {(c['language'],c['input'],c['h']) for c in result['cases']}==expected and len(result['cases'])==12
    for case in result['cases']:
        source=sources[case['language']]; data=rows if case['input']=='actual' else controls; h=case['h']
        assert case['word_count']==len(source) and case['word_sequence_sha256']==sha(canonical(source))
        assert set(case['scans'])==set(rows)
        for n,row in data.items():
            record=case['scans'][n]; raw=(P/record['certificate']).read_bytes()
            assert sha(raw)==record['certificate_sha256']
            certificate=array.array('H'); certificate.frombytes(gzip.decompress(raw))
            assert certificate.itemsize==2
            if sys.byteorder!='little': certificate.byteswap()
            checked+=audit_scan(row,source,h,record,certificate)
        empty=[n for n in corpus['names'] if not case['scans'][n]['survivors']]
        assert case['joint']['status']=='NO_LOCAL_DOMAIN' and set(case['joint']['empty'])==set(empty) and len(empty)==9
    receipt=dict(status='PASS',source_words={k:len(v) for k,v in sources.items()},cases=12,panel_domains=108,checked_source_starts=checked,calibration_windows=calibration_windows,synthetic_suffix_words=696,result_sha256=sha((P/'result.json').read_bytes()),checker_sha256=sha(Path(__file__).read_bytes()))
    (P/'check.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(receipt,indent=2))

if __name__=='__main__': main()

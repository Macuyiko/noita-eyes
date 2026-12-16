import hashlib,json,urllib.request
from datetime import datetime,timezone
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parent.parent
URL='https://www.unicode.org/Public/MAPPINGS/OBSOLETE/EASTASIA/JIS/JIS0208.TXT'
sha=lambda b:hashlib.sha256(b).hexdigest()

def main():
    cache=P/'JIS0208.TXT';receipt=P/'source_receipt.json'
    if cache.exists():
        record=json.loads(receipt.read_text());assert record['url']==URL and sha(cache.read_bytes())==record['sha256']
    else:
        with urllib.request.urlopen(URL,timeout=30) as response:
            data=response.read();assert len(data)<2_000_000
            record=dict(url=URL,resolved_url=response.geturl(),status=response.status,bytes=len(data),sha256=sha(data),retrieved_utc=datetime.now(timezone.utc).isoformat())
        cache.write_bytes(data);receipt.write_text(json.dumps(record,indent=2)+'\n')
    entries=[]
    for line in cache.read_text(encoding='utf-8-sig').splitlines():
        fields=line.partition('#')[0].split()
        if fields:
            sjis,jis,unicode=map(lambda s:int(s,16),fields[:3])
            if jis>>8==0x24:entries.append(dict(shift_jis=sjis,jis=jis,unicode=unicode))
    assert len(entries)==83 and [x['jis'] for x in entries]==list(range(0x2421,0x2474))
    alphabet=''.join(chr(x['unicode']) for x in entries);assert len(set(alphabet))==83
    assert alphabet==''.join(chr(0x3041+i) for i in range(83))
    inverse={ch:i for i,ch in enumerate(alphabet)}
    assert [inverse[ch] for ch in alphabet]==list(range(83))
    phrase='こんにちはせかい';codes=[inverse[ch] for ch in phrase];assert ''.join(alphabet[c] for c in codes)==phrase
    cp=R/'data/corpus.json';raw=cp.read_bytes();assert sha(raw)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    full=json.loads(raw)['full'];assert sum(map(len,full.values()))==1036
    output={n:dict(full=''.join(alphabet[c] for c in row),body=''.join(alphabet[c] for c in row[1:])) for n,row in full.items()}
    result=dict(corpus_sha256=sha(raw),source_sha256=sha(cache.read_bytes()),source_receipt_sha256=sha(receipt.read_bytes()),code_sha256=sha(Path(__file__).read_bytes()),plan_sha256=sha((P/'PLAN.md').read_bytes()),entries=entries,alphabet=alphabet,alphabet_key_sha256=sha(alphabet.encode()),calibration=dict(phrase=phrase,codes=codes,all83roundtrip=True),output=output,interpretation='Fixed unkeyed literal lookup only; no established Japanese meaning, source, alphabet, or cipher mechanism. No shifted/reordered/keyed variants searched.')
    (P/'result.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(repertoire=len(alphabet),alphabet=alphabet,full_E1=output['E1']['full'],all_body_openings={n:o['body'][:12] for n,o in output.items()}),ensure_ascii=False))
if __name__=='__main__':main()

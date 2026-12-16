"""Independent byte/hash/tree/address check; no fitted cipher or imported solver."""
import gzip
import hashlib
import json
import random
from pathlib import Path

H = Path(__file__).resolve().parent
def digest(b): return hashlib.sha256(b).hexdigest()
def git(kind, b): return hashlib.sha1(kind.encode()+b' '+str(len(b)).encode()+b'\0'+b).hexdigest()

def main():
    manifest = json.loads((H/'tree.json').read_text())
    assert manifest['truncated'] is False
    entries = {e['path']:e for e in manifest['tree']}
    commit = json.loads((H/'commit.json').read_text())
    if isinstance(commit,list):
        assert len(commit)==1
        commit=commit[0]
    root_sha = commit['commit']['tree']['sha']
    children = {}
    for path, e in entries.items():
        parent, _, name = path.rpartition('/')
        children.setdefault(parent, []).append((name,e))
    trees = 0
    for parent, items in children.items():
        items.sort(key=lambda item: (item[0]+('/' if item[1]['type']=='tree' else '')).encode())
        body = b''.join(e['mode'].lstrip('0').encode()+b' '+name.encode()+b'\0'+bytes.fromhex(e['sha']) for name,e in items)
        expected = root_sha if not parent else entries[parent]['sha']
        assert git('tree',body)==expected, parent
        trees+=1
    receipt=json.loads((H/'download_receipt.json').read_text())
    assert receipt['commit']==commit['sha']
    for record in receipt['files']:
        b=(H/record['local_file']).read_bytes()
        assert len(b)==record['bytes']==entries[record['source_path']]['size']
        assert digest(b)==record['sha256']
        assert git('blob',b)==record['git_blob_sha1']==entries[record['source_path']]['sha']
    result=json.loads((H/'result.json').read_text())
    for p, expected in result['inputs'].items(): assert digest((H/p).read_bytes())==expected
    raw=(H/'model.bin').read_bytes()
    assert len(raw)==27**5 and digest(raw)==result['sha256']
    # Independent streaming gzip and byte counts.
    counts=[0]*256; size=0; hh=hashlib.sha256()
    with gzip.open(H/'model.gz','rb') as f:
        while block:=f.read(65536):
            size+=len(block); assert size<=27**5
            hh.update(block)
            for x in block: counts[x]+=1
    assert size==len(raw) and hh.hexdigest()==result['sha256'] and counts==result['histogram']
    from scorer import RawFivegrams
    scorer=RawFivegrams()
    rng=random.Random(374001)
    addresses=[0,len(raw)-1]+[rng.randrange(len(raw)) for _ in range(256)]
    abc='ABCDEFGHIJKLMNOPQRSTUVWXYZ '
    for address in addresses:
        q=address; digits=[]
        for _ in range(5): q,r=divmod(q,27); digits.append(r)
        gram=''.join(abc[x] for x in reversed(digits))
        assert scorer.value(gram)==raw[address]
    for bad in ['12345','lower','AAA!A']:
        try: scorer.value(bad)
        except KeyError: pass
        else: raise AssertionError('unsupported character accepted')
    assert scorer.total('')==0
    assert digest((H.parent.parent/'data/corpus.json').read_bytes())==result['corpus_sha256']
    out={'status':'PASS','trees_reconstructed':trees,'root_tree':root_sha,
         'files_checked':len(receipt['files']),'address_checks':len(addresses),
         'resource_sha256':digest(raw),'result_sha256':digest((H/'result.json').read_bytes()),
         'checker_sha256':digest(Path(__file__).read_bytes()),
         'scope':'integrity and format; no cipher or language recovery claim'}
    (H/'check_result.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps(out))

if __name__=='__main__': main()

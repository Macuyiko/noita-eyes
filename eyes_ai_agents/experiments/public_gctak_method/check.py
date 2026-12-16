import hashlib,itertools,json,re
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(o):return hashlib.sha256(json.dumps(o,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def walk(key,plain):
    positions=list(range(3));states=[positions[:]];out=[positions.index(0)]
    for op in plain:
        inverse=[key[op].index(i) for i in range(3)];positions=[inverse[v] for v in positions]
        states.append(positions[:]);out.append(positions.index(0))
    return [[p.index(i) for i in range(3)] for p in states],out
def main():
    receipt=json.loads((P/'receipt.json').read_text());assert len(receipt['objects'])==8
    head=json.loads((P/'source/head.json').read_text());tree=json.loads((P/'source/tree.json').read_text())
    assert receipt['commit']==head['sha']==tree['sha'] and not tree.get('truncated')
    # This commit-addressed tree response echoes the requested commit SHA;
    # it does not expose the raw root-tree object under head.commit.tree.sha.
    oldpath=ROOT/'experiments/public_delta_20261106/hansborr_noita-eye-puzzle-scratchpad_head.json'
    previous=json.loads(oldpath.read_text());assert previous[0]['sha']==head['sha']
    paths={x['path']:x for x in tree['tree']}
    for obj in receipt['objects']:
        p=P/'source'/obj['file'];raw=p.read_bytes();assert len(raw)==obj['bytes'] and sha(p)==obj['sha256'] and obj['status']==200
        if 'path' in obj:
            node=paths[obj['path']];assert node['size']==len(raw) and obj['url'].endswith(receipt['commit']+'/'+obj['path'])
            assert node['sha']==hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
    sources=[(P/f'source/file{i}.rs.txt').read_text() for i in range(6)]
    assert 'HiddenSubgroupKind::Trivial' in sources[0] and 'repeated_phrase_template' in sources[0]
    assert 'fn solve_gctak(' in sources[1] and 'phrase_len: usize' in sources[1] and 'group_order: usize' in sources[1]
    assert 'pairs: &[KnownPlaintextPair]' in sources[3] and 'pub fn recover_known_plaintext_swaps' in sources[4]
    known_context=re.sub(r'\s+',' ',sources[5].replace('//!',' '))
    assert 'no in-repo cleartext' in known_context and 'research/data/practice-puzzles/one' in sources[5]
    r=json.loads((P/'boundary.json').read_text());assert r['key_sha256']==digest(r['key']) and r['code_sha256']==sha(P/'boundary.py')
    states,cipher=walk(r['key'],r['plaintext']);assert states==r['states'] and cipher==r['visible_walk']
    assert walk(r['alternative_key'],r['alternative_plaintext'])[1]==cipher==[0,1,2,0,1]
    assert r['plaintext']==[0,1,0,1] and r['alternative_plaintext']==[0,0,0,0]
    assert cipher[:2]==cipher[3:5] and r['plaintext'][0]!=r['plaintext'][3]
    for deck in itertools.permutations(range(3)):
        assert len({deck[perm[0]] for perm in r['key']})==2
        for perm in r['key']:assert deck[perm[0]]!=deck[0]
    cp=ROOT/'data/corpus.json';assert r['corpus_sha256']==sha(cp) and sum(map(len,json.loads(cp.read_text())['full'].values()))==1036
    out={'status':'PASS','receipt_sha256':sha(P/'receipt.json'),'boundary_sha256':sha(P/'boundary.json'),'checker_sha256':sha(Path(__file__)),
         'previous_head_sha256':sha(oldpath),'same_prior_commit':True,'objects':8,
         'head_declared_tree_sha':head['commit']['tree']['sha'],'tree_response_sha':tree['sha'],
         'scope':'PinnedHTTP bytes/API-listed Gitblob identity, literal source-scope anchors, independent inverse-position tiny demonstration. Root tree object not cryptographically reconstructed; not external tests/fullrepo/authorship/decryption.'}
    (P/'check.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
if __name__=='__main__':main()

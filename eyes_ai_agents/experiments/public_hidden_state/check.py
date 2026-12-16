import hashlib,itertools,json,math
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    r=json.loads((P/'receipt.json').read_text());assert r['commit']=='9751313b6a68758e5f033689014514b88bf0bc7f' and len(r['objects'])==2
    for path,h in r['hashes'].items():assert sha(ROOT/path)==h
    tree={e['path']:e for e in json.loads((ROOT/'experiments/public_gctak_method/source/tree.json').read_text())['tree']}
    for o in r['objects']:
        p=P/'source'/o['file'];raw=p.read_bytes();assert o['status']==200 and o['bytes']==len(raw)==tree[o['path']]['size'] and sha(p)==o['sha256'];assert hashlib.sha1(f'blob {len(raw)}\0'.encode()+raw).hexdigest()==o['git_blob_sha1']==tree[o['path']]['sha']
    a=(P/'source/file0.rs.txt').read_text();b=(P/'source/file1.rs.txt').read_text();flat=' '.join(b.split())
    for anchor in ['const DECK_N: usize = 4','const CLASS_MOD: usize = 3','SYNTH_PHRASE_LEN: usize = 8','SYNTH_PHRASE_REPEATS: usize = 60','fisher_yates(&mut shuffled'] :assert anchor in a
    for anchor in ['const DECK_SIZE: usize = 4','const CLASS_MOD: usize = 3','const NUM_PLAIN_SYMBOLS: usize = 8','Ok((sym / DECK_SIZE + 1, sym % DECK_SIZE))','24 deck states','assumed to know','Nothing here decodes'] :assert anchor in flat
    perms=list(itertools.permutations(range(4)));buckets=[[p for p in perms if p[0]==t] for t in range(4)];assert all(len(v)==6 for v in buckets);checks=0
    for deck in perms:
        for perm in perms:
            post=tuple(deck[perm[i]] for i in range(4));assert deck.index(post[0])==perm[0];checks+=1
            for oldrotor in range(3):
                for eps in [1,2]:
                    newrotor=(oldrotor+eps)%3;visible=3*post[0]+newrotor;assert 0<=visible<12 and (visible%3-oldrotor)%3==eps
                    recovered_symbol=4*(eps-1)+deck.index(visible//3);assert recovered_symbol==4*(eps-1)+perm[0]
    out={'status':'PASS','receipt_sha256':sha(P/'receipt.json'),'checker_sha256':sha(Path(__file__)),'read_files':2,'read_source_bytes':sum(o['bytes'] for o in r['objects']),'deck_states':24,'visible_symbols':12,'plaintext_cosets':8,'per_coset_permutations':6,'structured_key_space':6**8,'structured_key_bits':8*math.log2(6),'deck_composition_cases':checks,'source_performance_locally_replicated':False,'followup_solver_file_fetched':False,'scope':'Exact bytes and cached-tree blob binding; interface prerequisites plus own 4card composition/coset count identity. Not genetic-search recovery, source test execution, root authentication, Noita application or plaintext.'}
    (P/'check.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
if __name__=='__main__':main()

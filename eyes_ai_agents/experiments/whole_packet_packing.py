"""Coexistence of intact packets inferred only from adjacent ciphertext."""
from hashlib import sha256
from itertools import combinations
import json
import os
from pathlib import Path
import random
import subprocess
import tempfile

from reserve_stars import ROOT, graph, independent


def bits(mask):
    while mask:
        bit=mask & -mask
        yield bit.bit_length()-1
        mask-=bit


def pack(groups,k,n):
    # Each postings list records packets using a label. A child search can
    # use only later packets sharing no label with its selected packet.
    size=(len(groups)+7)//8
    posts=[bytearray(size) for _ in range(n)]
    for i,group in enumerate(groups):
        for x in bits(group):
            posts[x][i//8] |= 1<<(i%8)
    masks=[int.from_bytes(b,'little') for b in posts]
    def choose(pool,need):
        if need==1:
            return [groups[(pool&-pool).bit_length()-1]] if pool else None
        while pool:
            bit=pool & -pool
            pool-=bit
            group=groups[bit.bit_length()-1]
            remaining=pool
            for x in bits(group):
                remaining &= ~masks[x]
                if not remaining:
                    break
            if remaining:
                tail=choose(remaining,need-1)
                if tail is not None:
                    return [group]+tail
        return None
    return choose((1<<len(groups))-1,k) if groups else None


def setup():
    rng=random.Random(1837)
    # In every draw choose a different packet from the preceding one.
    # Known packets therefore remain independent. Verify recovery yields a
    # valid packing without requiring the same arbitrary packet labels.
    rows=[]
    for _ in range(5):
        row=[]
        bank=0
        for _ in range(80):
            bank=(bank+rng.randrange(1,4))%4
            row.append(3*bank+rng.randrange(3))
        rows.append(row)
    allowed=graph(rows,12)
    groups=list(independent(allowed,3))
    assert pack(groups,4,12)
    assert native_quartet(groups)
    for _ in range(15):
        n=8
        allowed=graph([rng.sample(range(n),n) for _ in range(2)],n)
        expected=[sum(1<<x for x in g) for g in combinations(range(n),2)
                  if allowed[g[0]]>>g[1]&1]
        groups=list(independent(allowed,2))
        assert set(groups)==set(expected)
        assert bool(pack(groups,3,n))==any((a|b|c).bit_count()==6 for a,b,c in combinations(expected,3))


def native_quartet(groups):
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp)/'groups.txt'
        path.write_text(''.join(f'{g}\n' for g in groups),encoding='ascii')
        env=dict(os.environ,PACKET_GROUPS=str(path),
                 PACKET_CODE=str(Path(__file__).with_name('PacketQuartet.cs').resolve()))
        command="$ErrorActionPreference='Stop'; Add-Type -Path $env:PACKET_CODE -CompilerOptions /optimize+; [PacketQuartet]::Find($env:PACKET_GROUPS)"
        ids=subprocess.check_output(['pwsh','-NoProfile','-NonInteractive','-Command',command],
                                    text=True,env=env).split()
    return [groups[int(i)] for i in ids] or None


def run():
    setup()
    raw=(ROOT/'data/corpus.json').read_bytes()
    data=json.loads(raw)['full']
    allowed=graph([row[1:] for row in data.values()],83)
    details={}
    for h in (17,16,15):
        groups=list(independent(allowed,h))
        witness=native_quartet(groups) if h==15 else pack(groups,4,83)
        entry=dict(candidates=len(groups),four=None)
        if witness:
            assert all(not a&b for a,b in combinations(witness,2))
            for g in witness:
                assert all(allowed[x]>>y&1 for x,y in combinations(bits(g),2))
            entry['four']=[list(bits(g)) for g in witness]
        if h==17:
            pairs=[(i,j) for i,a in enumerate(groups) for j in range(i) if not a&groups[j]]
            entry['disjoint_pairs']=len(pairs)
            entry['disjoint_triples']=sum(not groups[h]&(groups[i]|groups[j])
                                          for i,j in pairs for h in range(j))
        details[h]=entry
        if witness:
            break
    old_path=Path(__file__).with_name('reserve_stars.json')
    if not witness:
        masks=json.loads(old_path.read_bytes())['results']['1']['quartet']
        assert len(masks)==4 and all(g.bit_count()==14 for g in masks)
        assert all(not a&b for a,b in combinations(masks,2))
        assert all(allowed[x]>>y&1 for g in masks for x,y in combinations(bits(g),2))
        details[14]=dict(four=[list(bits(g)) for g in masks],source_sha256=sha256(old_path.read_bytes()).hexdigest())
    return dict(corpus_sha256=sha256(raw).hexdigest(),
                code_sha256=sha256(Path(__file__).read_bytes()).hexdigest(),
                packing_code_sha256=sha256(Path(__file__).with_name('PacketQuartet.cs').read_bytes()).hexdigest(),
                enumeration_sha256=sha256((Path(__file__).parent/'reserve_stars.py').read_bytes()).hexdigest(),
                coordinates='zero-based, body raw[1:end); only within-panel adjacency',
                edges=sum(82-a.bit_count() for a in allowed)//2,
                sizes=details)


if __name__=='__main__':
    print(json.dumps(run(),indent=2))

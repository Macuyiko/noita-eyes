"""Bind every producer tiny-codec result for independent physical replay."""
import hashlib,itertools,json
from pathlib import Path
from codec import decode,encode
P=Path(__file__).resolve().parent;sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
    assert (P/'inputs.json').exists() and not (P/'mechanics_receipt.json').exists();h=hashlib.sha256();count=0
    for n in range(2,6):
        for C in itertools.permutations(range(n)):
            for p in range(n):
                for rs in itertools.product([r for r in range(n) if r!=p],repeat=4):
                    deck=list(C);raw=[deck[p]]
                    for r in rs:raw.append(deck[r]);deck[r],deck[p]=deck[p],deck[r]
                    codes=decode(raw,n);back=encode(C[p],codes,n);h.update((json.dumps([n,list(C),p,list(rs),raw,codes,back],separators=(',',':'))+'\n').encode());count+=1
    out={'words':count,'body_cells':4*count,'rolling_sha256':h.hexdigest(),'codec_sha256':sha(P/'codec.py'),'producer_sha256':sha(Path(__file__)),'inputs_sha256':sha(P/'inputs.json')};(P/'mechanics_receipt.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
if __name__=='__main__':main()

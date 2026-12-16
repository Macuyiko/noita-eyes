import hashlib,itertools,json
from pathlib import Path
from codec import base,decode,encode
P=Path(__file__).resolve().parent;sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
    assert (P/'inputs.json').exists() and not (P/'mechanics_receipt.json').exists();roll=hashlib.sha256();words=0
    for n in range(2,6):
        for C in itertools.permutations(range(n)):
            for iv in range(n):
                for rs in itertools.product(range(1,n),repeat=4):
                    D=list(C);h=D[iv];D[0],D[iv]=D[iv],D[0];raw=[h]
                    for r in rs:raw.append(D[r]);D[0],D[r]=D[r],D[0]
                    b=base(raw,n);codes=decode(raw,C[0],n);back=encode(C[0],h,codes,n);roll.update((json.dumps([n,list(C),iv,list(rs),raw,b,codes,back],separators=(',',':'))+'\n').encode());words+=1
    out={'words':words,'body_cells':4*words,'rolling_sha256':roll.hexdigest(),'codec_sha256':sha(P/'codec.py'),'producer_sha256':sha(Path(__file__)),'inputs_sha256':sha(P/'inputs.json')};(P/'mechanics_receipt.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
if __name__=='__main__':main()

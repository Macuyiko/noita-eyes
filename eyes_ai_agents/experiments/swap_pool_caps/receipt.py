"""Post-run complete binary receipt from the actual producer witness routine."""
import hashlib,itertools,json
from pathlib import Path
from model import witness
P=Path(__file__).resolve().parent
def main():
    roll=hashlib.sha256();count=0
    for n in range(11):
        for word in itertools.product(range(2),repeat=n):
            outcomes=[witness([word],[None],[0],0,1,bag) for bag in (False,True)];roll.update((json.dumps([list(word),outcomes],separators=(',',':'))+'\n').encode());count+=1
    out={'words':count,'rolling_sha256':roll.hexdigest(),'model_sha256':hashlib.sha256((P/'model.py').read_bytes()).hexdigest(),'producer_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'timing':'Post-run mechanics check, not preflight. Original preflight tested equivalent helper rather than actual witness routine.'};(P/'binary_receipt.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
if __name__=='__main__':main()

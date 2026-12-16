"""Post-evaluation comparison only: does not fit, select or alter a model."""
import hashlib
import json
from pathlib import Path
from oracle import encrypt, physical_model

HERE=Path(__file__).resolve().parent

def main():
    source=json.loads((HERE/'controls.json').read_bytes())[0]
    schema=json.loads((HERE/'source0_schema.json').read_bytes())
    fitted=physical_model(schema,(HERE/'source0_returned.bin').read_bytes())
    predicted=encrypt(source['inputs'],fitted['key'],schema['parameter'])
    out=dict(diagnostic_only_no_refit=True,
        key_differences=[dict(slot=i,planted=a,returned=b)for i,(a,b)in enumerate(zip(source['key'],fitted['key']))if a!=b],
        training_head_differences=[dict(panel=r,body_position=i,planted=a,returned=b)for r,(w,v)in enumerate(zip(source['inputs'],fitted['inputs']))for i,(a,b)in enumerate(zip(w,v))if a!=b],
        reserve_mismatches=[dict(panel=r,body_position=i,raw_position=i+1,expected=source['rows'][r][i],predicted=predicted[r][i])for r,n in enumerate(source['cuts'])for i in range(n,len(predicted[r]))if predicted[r][i]!=source['rows'][r][i]],
        training_head_total=sum(map(len,fitted['inputs'])),
        returned_key_sha256=hashlib.sha256(json.dumps(fitted['key'],sort_keys=True,separators=(',',':')).encode()).hexdigest())
    assert len(out['key_differences'])==2 and len(out['training_head_differences'])==7 and len(out['reserve_mismatches'])==6
    (HERE/'differences.json').write_text(json.dumps(out,indent=2)+'\n')
    print('Two root slots differ; 810/817 training heads agree; 204/210 reserve predictions agree.')

if __name__=='__main__':main()

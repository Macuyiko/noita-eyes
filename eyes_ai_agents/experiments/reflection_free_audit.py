import hashlib,json,subprocess,tempfile
from pathlib import Path
from unittest.mock import patch
from pysat.formula import CNF
from pysat.solvers import Solver
from reflection_free_layout import test,ROOT
def certify(rows,stride,depth):
    with tempfile.TemporaryDirectory() as tmp:
        base=Path(tmp);cnf=base/'input.cnf';cert=base/'proof.drat';receipt={}
        class Capture:
            def __init__(self,name,bootstrap_with):
                CNF(from_clauses=bootstrap_with).to_file(str(cnf))
                self.s=Solver(name='glucose4',bootstrap_with=bootstrap_with,with_proof=True)
            def __enter__(self):return self.s
            def __exit__(self,*args):
                if self.s.get_status() is False:
                    cert.write_text('\n'.join(self.s.get_proof())+'\n',encoding='ascii')
                self.s.delete()
        with patch('reflection_free_layout.Solver',Capture):
            result=test(rows,stride,depth,100000,False)
        if result['status'] is not False:return None
        check=subprocess.run([str(Path(tempfile.gettempdir())/'eyes1465-drat.exe'),str(cnf),str(cert)],capture_output=True,check=True)
        assert b's VERIFIED' in check.stdout
        return {'depth':depth,'cnfSHA256':hashlib.sha256(cnf.read_bytes()).hexdigest(),'proofSHA256':hashlib.sha256(cert.read_bytes()).hexdigest(),'lines':len(cert.read_bytes().splitlines())}

if __name__=='__main__':
    raw=(ROOT/'data/corpus.json').read_bytes()
    rows=list(json.loads(raw)['full'].values())[:8]
    source=(ROOT/'experiments/reflection_free_deeper.json').read_bytes()
    data=json.loads(source);out={'corpusSHA256':hashlib.sha256(raw).hexdigest(),'sourceSHA256':hashlib.sha256(source).hexdigest(),'verified':{},'prefixReplays':{}}
    for trim in range(2):
        rs=[r[trim:] for r in rows]
        for stride in [1,82]:
            for d in [32,48,64,100,140]:
                pr=certify(rs,stride,d)
                if pr:
                    out['verified'][f'{trim},{stride}']=pr;break
            assert pr
            print(trim,stride,d,pr['lines'],flush=True)
        count=0
        for stride,v in data['24'][str(trim)].items():
            if v['status'] is not True:continue
            base=[None]*83
            for c,x in v['ranks'].items():base[x]=int(c)
            missing=iter(c for c in range(83) if c not in base)
            # freeze missing labels before mutating base
            missing=iter(list(missing))
            base=[next(missing) if c is None else c for c in base]
            for m,row in enumerate(rs):
                shift=m*int(stride)%83;deck=base[shift:]+base[:shift]
                for c in row[:24]:
                    h=deck.index(c)
                    assert not h or h in v['heads']
                    nxt=[None]*83
                    for i,x in enumerate(deck):nxt[((h==0)-i)%83]=x
                    deck=nxt
            count+=1
        out['prefixReplays'][trim]=count
    (ROOT/'experiments/reflection_free_audit.json').write_text(json.dumps(out,indent=2))

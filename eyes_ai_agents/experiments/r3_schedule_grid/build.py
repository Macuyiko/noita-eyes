from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
source=HERE.parent/'r3_schedule_learning'
sys.path.insert(0,str(source))
s=(source/'learn.py').read_text()
s=s.replace("    clauses=set(E.local())",'''    clauses=set(E.local())
    if kind=='eyes':
        path=ROOT/'experiments/r3_local_schedule/fused2.out'
        row=next(l.split() for l in path.read_text().splitlines() if tuple(map(int,l.split()[:3]))==(family,stride,k))
        assert row[3]=='1'
        for path,flags in zip(E.paths,row[7:],strict=True):
            for edge,m in zip(path,flags):
                if m in ('1','2'):clauses.add((edge if m=='2' else -edge,))
''')
(HERE/'grid_learn.py').write_text(s)

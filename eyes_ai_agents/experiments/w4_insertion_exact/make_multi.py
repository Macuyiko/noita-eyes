from pathlib import Path
p=Path(__file__).resolve().parent;s=(p/'encoder.py').read_text()
s=s.replace('if self.snapshot is not None:self.states[label]=slot[self.snapshot]','if self.snapshot is not None:self.states[label]={t:slot[t] for t in self.snapshot.get(label,())}')
(p/'multi.py').write_text(s)

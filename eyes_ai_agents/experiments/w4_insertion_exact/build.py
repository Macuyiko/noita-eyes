from pathlib import Path
p=Path(__file__).resolve().parent;src=p.parent/'r3_global_tracks'/'track.py'
s=src.read_text()
s=s[:s.index('def run(kind,real')]
s=s.replace('        self.root={}','        self.root={}\n        self.states={}\n        self.snapshot=None')
s=s.replace('        self.root[label]=slot[0]','        self.root[label]=slot[0]\n        if self.snapshot is not None:self.states[label]=slot[self.snapshot]')
(p/'encoder.py').write_text(s)

from pathlib import Path
HERE=Path(__file__).resolve().parent
OLD=HERE.parent/'naugam_passage_slots'
sweep=(OLD/'sweep.cpp').read_text()
ref=(OLD/'reference.cpp').read_text()
body=ref[ref.index('M bit('):ref.index('int main')].replace('int emitted,int d,int s,int K','int emitted,int d,int s').replace('h<K','h<83')
sweep=sweep[:sweep.index('bool step(')]+'using M=Mask;using S=State;\n'+body+sweep[sweep.index('bool solve('):]
sweep=sweep.replace('!step(','!filter(')
solver=(HERE/'search.cpp').read_text().replace('#include "../naugam_passage_slots/sweep.cpp"',sweep)
source=(HERE/'shave.cpp').read_text().replace('#include "search.cpp"',solver)
(HERE/'explicit.cpp').write_text(source)


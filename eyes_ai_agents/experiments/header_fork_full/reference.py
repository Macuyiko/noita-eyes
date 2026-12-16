from pathlib import Path
here=Path(__file__).resolve().parent
base=here.parent/'naugam_passage_slots'
src=(base/'sweep.cpp').read_text()
ref=(base/'reference.cpp').read_text()
step=ref[ref.index('M bit('):ref.index('int main')].replace('int emitted,int d,int s,int K','int emitted,int d,int s').replace('h<K','h<37')
src=src[:src.index('bool step(')]+'using M=Mask;using S=State;\n'+step+src[src.index('bool solve('):]
src=src.replace('!step(','!filter(')
(here/'explicit.cpp').write_text((here/'test.cpp').read_text().replace('#include "../naugam_passage_slots/sweep.cpp"',src))

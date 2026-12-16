from prepare import *
def inputs():
    ms=getmaps();r=json.loads((ROOT/'data/corpus.json').read_text())['full']['E2']
    for a in range(16):
        for b in range(22,33):
            ms[2]=sorted(set(zip(r[39+a:39+b],r[74+a:74+b])))
            make(f'window_{a}_{b}',ms)
if __name__=='__main__':inputs()

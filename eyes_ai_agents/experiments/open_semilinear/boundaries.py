from fields import *
from prepare import ROOT
ms=getmaps();c=json.loads((ROOT/'data/corpus.json').read_text())['full']['E2']
for tag,ix in [('left',range(14,22)),('right',range(15,25)),('skip',list(range(15,22))+[24]),('fit',range(15,24))]:
    ms[2]=sorted({(c[39+i],c[74+i]) for i in ix})
    make(tag+'inv',[sorted((b,a) for a,b in ms[k]) for k in [1,0,2]])

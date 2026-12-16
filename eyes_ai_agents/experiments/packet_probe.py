import packet_opt as M
from column_orbit import *
V=Path(__file__);J=V.with_name('packet_core_check.json');K=V.with_name('packet_core_meta.json')
m=json.loads(K.read_bytes())
keys=[x['key'] for x in json.loads(J.read_bytes())['results'] if x['key']]
assert len(keys)==1
p=keys[0][1]
base=fixed+[(g[0],x,0) for g in (cells[35],cells[43]) for x in g[1:]]
other=[k for k in D if k not in m['ends']]
def ask(panels=(),extra=()):
    M.data=dict(ends={**m['ends'],**{k:1 for k in panels}},triggers={**m['triggers'],**{k:[] for k in panels}})
    M.fixed=base+[(cells[i][0],z,0) for i in extra for z in cells[i][1:]]
    return M.solve(p,range(len(M.fixed)),optional=set(panels))
if __name__=='__main__':
    out={}
    for panels in [[],other]+[[k] for k in other]:
        q=ask(panels)
        print(panels,q['count'],q['capped'],q['nodes'])
        out[' '.join(panels)]=q
    extra={i:ask(extra=[i]) for i in cells}
    print('columns',[(i,x['count']) for i,x in extra.items() if not x['count']])
    V.with_suffix('.json').write_text(json.dumps(dict(hashes={x.name:sha(x.read_bytes()) for x in (V,C,J,K,V.with_name('packet_opt.py'))},coordinates='raw W1 E2 full, separate raw0 probes',headers=out,columns=extra))+'\n')

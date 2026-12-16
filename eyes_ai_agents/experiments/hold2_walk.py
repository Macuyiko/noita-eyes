from hold2_sched import *
src=Path(__file__)
pairs=[tuple(p)for p in json.loads(src.with_name('hold2_pack.json').read_bytes())['pairs']if p!=[1,42]]
def desc(rows):
    tok=trace(rows)
    trie={};nodes=[]
    for k,r in rows.items():
        for i in range(2,len(r)):
            key=tuple(r[1:i+1])
            if key not in trie:
                trie[key]=len(nodes)
                nodes.append((trie.get(key[:-1],-1),tok[k,i]))
    lags=set()
    for k,r in rows.items():
        seen={}
        for i in range(2,len(r)):
            v=tok[k,i]
            if v in seen:lags.add(i-seen[v])
            seen[v]=i
    return str(len(lags))+' '+' '.join(map(str,sorted(lags)))+'\n'+str(len(nodes))+'\n'+''.join(f'{a} {b}\n'for a,b in nodes)
if __name__=='__main__':src.with_suffix('.txt').write_text(desc(D))

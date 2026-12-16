import hashlib,json,re,string,unicodedata
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(o):return hashlib.sha256(json.dumps(o,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def source():
    path=ROOT/'experiments/homophonic_language/resources/en.txt';text=path.read_text(encoding='utf-8-sig');a=re.search(r'^\*\*\* START OF .*\*\*\*\s*$',text,re.M);b=re.search(r'^\*\*\* END OF .*\*\*\*\s*$',text,re.M)
    alphabet=string.ascii_lowercase+string.digits+' ';body=unicodedata.normalize('NFC',text[a.end():b.start()]).lower();body=re.sub(' +',' ',''.join(c if c in alphabet[:-1] else ' ' for c in body)).strip();return body,alphabet,path
def automaton(words,alphabet):
    trie={}
    for word in words:
        node=trie
        for c in word:node=node.setdefault(alphabet.index(c),{})
        node[-1]={}
    registry={};nodes=[]
    def intern(node):
        terminal=-1 in node;children=tuple((c,intern(child)) for c,child in sorted(node.items()) if c!=-1);key=(terminal,children)
        if key not in registry:registry[key]=len(nodes);nodes.append(key)
        return registry[key]
    root=intern(trie);transitions=[]
    for i,(terminal,children) in enumerate(nodes):
        for c,j in children:transitions.append([i,c,j])
        if terminal:transitions.append([i,len(alphabet)-1,root])
    return {'root':root,'states':len(nodes),'transitions':transitions,'final_states':list(range(len(nodes)))}
def main():
    body,alphabet,path=source();words=sorted(set(body.split()));a=automaton(words,alphabet);out={'source_sha256':sha(path),'normalized_sha256':hashlib.sha256(body.encode()).hexdigest(),'alphabet':alphabet,'words':words,'word_sha256':digest(words),'automaton':a,'automaton_sha256':digest(a)}
    assert not (P/'resource.json').exists();(P/'resource.json').write_text(json.dumps(out,indent=2)+'\n');print({'words':len(words),'states':a['states'],'transitions':len(a['transitions'])})
if __name__=='__main__':main()

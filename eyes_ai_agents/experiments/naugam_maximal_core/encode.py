import copy,json
import nested_core
from nested_core import HERE,ROOT,sha,digest,verify_clauses,write,decode_model,values

def additions(z):
    result=[]
    for core in z['cores']:
        seen=set();previous=None
        for t,(code,step)in enumerate(zip(core['prefix'],core['steps'])):
            if previous is not None and code not in seen:
                for i,panel in enumerate(core['panels']):
                    heads=z['heads'][z['paths'][panel][t+1]]
                    for h,v in enumerate(step['main']):
                        result.append((-previous[i],-v,-heads[h],step['alive'][i]))
            previous=step['alive'];seen.add(code)
    return result

def build(rows,param):
    c,z=nested_core.build(rows,param);z['optional_core_clauses']=len(c.clauses)
    extra=additions(z);c.clauses.extend(extra);z['maximal_added_clauses']=len(extra);z['clauses']=len(c.clauses)
    return c,z

def append_file(tag,old_cnf,old_schema):
    assert sha(old_cnf)==old_schema['cnf_sha256']
    z=copy.deepcopy(old_schema);extra=additions(z);z.update(optional_core_clauses=z['clauses'],maximal_added_clauses=len(extra),clauses=z['clauses']+len(extra))
    path=HERE/(tag+'.cnf')
    with old_cnf.open('rb')as source,path.open('wb')as target:
        next(source);target.write(f"p cnf {z['variables']} {z['clauses']}\n".encode())
        while block:=source.read(1024*1024):target.write(block)
        for clause in extra:target.write((' '.join(map(str,clause))+' 0\n').encode())
    z['cnf_sha256']=sha(path);(HERE/(tag+'_schema.json')).write_text(json.dumps(z,separators=(',',':'))+'\n')
    return z

import collections,itertools,json,copy
import causal_core
from causal_core import HERE,ROOT,sha,digest,write,values,verify_clauses,decode_model

def pairs(z):
    grouped=collections.defaultdict(list)
    for channel in z['causal']['channels']:
        for code,v in channel['tests']:grouped[code].append((channel['panel'],v))
    result=[]
    for code,group in sorted(grouped.items()):
        for (i,a),(j,b)in itertools.combinations(sorted(group),2):
            if z['rows'][i][0]!=z['rows'][j][0]:result.append([code,i,j,a,b])
    return result

def build(rows,param):
    c,z=causal_core.build(rows,param);z['uniqueness_base_clauses']=len(c.clauses);added=pairs(z)
    for code,i,j,a,b in added:c.clause(-a,-b)
    z.update(partner_uniqueness=added,unique_added_clauses=len(added),clauses=len(c.clauses))
    return c,z

def append_file(tag,path,schema):
    assert sha(path)==schema['cnf_sha256'];z=copy.deepcopy(schema);added=pairs(z)
    z.update(uniqueness_base_clauses=z['clauses'],partner_uniqueness=added,unique_added_clauses=len(added),clauses=z['clauses']+len(added))
    dest=HERE/(tag+'.cnf')
    with path.open('rb')as source,dest.open('wb')as target:
        next(source);target.write(f"p cnf {z['variables']} {z['clauses']}\n".encode())
        while block:=source.read(1024*1024):target.write(block)
        for code,i,j,a,b in added:target.write(f'{-a} {-b} 0\n'.encode())
    z['cnf_sha256']=sha(dest);(HERE/(tag+'_schema.json')).write_text(json.dumps(z,separators=(',',':'))+'\n')
    return z

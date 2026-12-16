"""Own read-only parser for the observed version0 little-endian index.

Primary format reference: zatherz/luawak read_toc/wak.open, read not executed.
Header word2 is retained as uninterpreted metadata: existing readers don't need
it, and writer conventions differ. All actual index/body ranges are validated.
"""
import struct
from pathlib import PurePosixPath
def parse(data):
    if len(data)<16:raise ValueError('short header')
    version,count,word2,reserved=struct.unpack_from('<4I',data)
    if version!=0 or reserved!=0 or count>100000 or count>(len(data)-16)//13:raise ValueError('unsupported header')
    at=16;entries=[];names=set()
    for index in range(count):
        if at+12>len(data):raise ValueError('short record')
        offset,size,n=struct.unpack_from('<3I',data,at);at+=12
        if not 0<n<=4096 or at+n>len(data):raise ValueError('bad name length')
        name=data[at:at+n].decode('utf-8');at+=n;path=PurePosixPath(name)
        if not name.startswith('data/') or '\\' in name or '\0' in name or path.is_absolute() or '..' in path.parts or name in names:raise ValueError('bad/duplicate path')
        if offset+size>len(data):raise ValueError('body outside archive')
        names.add(name);entries.append(dict(index=index,name=name,offset=offset,size=size))
    if entries and min(e['offset'] for e in entries)<at:raise ValueError('body overlaps index')
    ordered=sorted(entries,key=lambda e:(e['offset'],e['size']))
    for first,second in zip(ordered,ordered[1:]):
        if first['offset']+first['size']>second['offset']:raise ValueError('overlapping bodies')
    return dict(version=version,count=count,header_word2=word2,reserved=reserved,index_end=at,entries=entries)

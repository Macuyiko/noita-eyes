import struct
def va_to_file(m,va):
    for s in m['sections']:
        if m['image_base']+s['rva']<=va<m['image_base']+s['rva']+s['size']:return s['file_offset']+va-m['image_base']-s['rva']
    return None
def file_to_va(m,at):
    for s in m['sections']:
        if s['file_offset']<=at<s['file_offset']+s['size']:return m['image_base']+s['rva']+at-s['file_offset']
    return None
def executable(m,va):
    return any(s['flags']&0x20000000 and m['image_base']+s['rva']<=va<m['image_base']+s['rva']+s['size'] for s in m['sections'])
def references(data,m,address):
    needle=struct.pack('<I',address);out=[]
    for s in m['sections']:
        if s['name'] not in ['.text','.rdata']:continue
        at=s['file_offset'];end=at+s['size']
        while True:
            at=data.find(needle,at,end)
            if at<0:break
            out.append(dict(file_offset=at,va=file_to_va(m,at),section=s['name']));at+=1
    return sorted(out,key=lambda r:r['file_offset'])
def candidates(data,m,ref):
    at=ref['file_offset'];found=[]
    if ref['section']=='.rdata' and at+8<=len(data):
        value=int.from_bytes(data[at+4:at+8],'little')
        if executable(m,value):found.append(dict(kind='ADJACENT_TABLE_CODE_POINTER',pointer_file_offset=at+4,target_va=value,distance=4))
    if ref['section']=='.text':
        for field in range(max(1,at-32),min(len(data)-4,at+33)):
            if data[field-1]!=0x68:continue
            value=int.from_bytes(data[field:field+4],'little')
            if executable(m,value):found.append(dict(kind='NEAR_PUSH_CODE_POINTER',pointer_file_offset=field,target_va=value,distance=abs(field-at)))
    return sorted(found,key=lambda r:(r['distance'],r['pointer_file_offset']))

"""Independent byte radix and pure Python AES128/CTR; no Crypto import."""
import hashlib,json
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parent.parent
sha=lambda b:hashlib.sha256(b).hexdigest()
raw=(P/'result.json').read_bytes();r=json.loads(raw)
cb=(ROOT/'data/corpus.json').read_bytes();rows=json.loads(cb)['full'];assert sha(cb)==r['corpus_sha256']
assert sha((P/'run.py').read_bytes())==r['code_sha256'] and sha((P/'PLAN.md').read_bytes())==r['plan_sha256']
sboxbytes=(ROOT/'experiments/save_aes_identity/sbox.bin').read_bytes();sbox=list(sboxbytes);assert len(sbox)==256
def xtime(x):return ((x<<1)^(0x11b if x&128 else 0))&255
def aes(block,key):
    expanded=list(key);rc=1
    while len(expanded)<176:
        t=expanded[-4:]
        if len(expanded)%16==0:
            t=[sbox[x] for x in t[1:]+t[:1]];t[0]^=rc;rc=xtime(rc)
        for x in t:expanded.append(expanded[-16]^x)
    state=[a^b for a,b in zip(block,expanded[:16])]
    for round in range(1,11):
        state=[sbox[state[4*((c+rr)%4)+rr]] for c in range(4) for rr in range(4)]
        if round<10:
            out=[]
            for c in range(4):
                a=state[4*c:4*c+4];total=a[0]^a[1]^a[2]^a[3]
                out.extend(a[i]^total^xtime(a[i]^a[(i+1)%4]) for i in range(4))
            state=out
        state=[a^b for a,b in zip(state,expanded[16*round:16*(round+1)])]
    return bytes(state)
def ctr(data,key,iv):
    out=bytearray();counter=int.from_bytes(iv,'big')
    for pos in range(0,len(data),16):
        stream=aes(counter.to_bytes(16,'big'),key);out.extend(a^b for a,b in zip(data[pos:pos+16],stream));counter=(counter+1)%2**128
    return bytes(out)
assert aes(bytes.fromhex('00112233445566778899aabbccddeeff'),bytes(range(16))).hex()=='69c4e0d86a7b0430d8cdb78070b4c55a'
v=r['nist'];assert ctr(bytes.fromhex(v['plaintext']),bytes.fromhex(v['key']),bytes.fromhex(v['iv'])).hex()==v['ciphertext']
pairs={p['name']:(bytes.fromhex(p['key_hex']),bytes.fromhex(p['iv_hex'])) for p in r['pairs']}
for p in r['pairs']:
    key,iv=pairs[p['name']];assert sha(key+iv)==p['key_iv_sha256']
def radix(row):
    number=sum(v*83**i for i,v in enumerate(reversed(row)))
    count=1
    while number>=256**count:count+=1
    return bytes(number//256**i%256 for i in range(count-1,-1,-1))
assert len(r['controls'])==len(r['records'])==36
for c in r['controls']:
    cipher=radix(c['row'][c['h']:]);assert cipher.hex()==c['ciphertext_hex']
    plain=ctr(cipher,*pairs[c['pair']]);assert plain.hex()==c['plaintext_hex'] and sha(plain)==c['input_sha256']
for item in r['records']:
    cipher=radix(rows[item['panel']][item['h']:]);assert cipher.hex()==item['ciphertext_hex'] and sha(cipher)==item['input_sha256']
    plain=ctr(cipher,*pairs[item['pair']]);assert plain.hex()==item['plaintext_hex']
    try:plain.decode('utf-8');raise AssertionError('Expected invalid UTF8')
    except UnicodeDecodeError as error:
        assert not item['valid_utf8'] and item['byte_span']==[error.start,error.end] and item['reason']==error.reason
receipt=dict(result_sha256=sha(raw),checker_sha256=sha(Path(__file__).read_bytes()),sbox_sha256=sha(sboxbytes),
             initial_vector_typo_code_sha256=sha((P/'run_before_vector_fix.py').read_bytes()),
             verified='Independent purePythonAES128/BE-CTR versusPyCryptodome; AESblock+NISTCTRvectors; power-sum radix; all36actualbytes/UTF8failures and36fixtureplaintexts/input-key-IV hashes. Native Sbox shared as explicitly pinned input.')
(P/'check_receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps(receipt))

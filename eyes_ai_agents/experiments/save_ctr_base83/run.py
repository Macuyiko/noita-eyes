import hashlib,json
from pathlib import Path
import Crypto
from Crypto.Cipher import AES
P=Path(__file__).resolve().parent;ROOT=P.parent.parent
sha=lambda b:hashlib.sha256(b).hexdigest()
dump=lambda x:json.dumps(x,sort_keys=True,separators=(',',':')).encode()
PAIRS=[('native_stats',b'SecretsOfTheAllS',b'ThreeEyesAreWatc'),('user_session',b'KnowledgeIsTheHi',b'WhoWouldntGiveEv')]
NIST=dict(key='2b7e151628aed2a6abf7158809cf4f3c',iv='f0f1f2f3f4f5f6f7f8f9fafbfcfdfeff',
          plaintext='6bc1bee22e409f96e93d7e117393172aae2d8a571e03ac9c9eb76fac45af8e5130c81c46a35ce411e5fbc1191a0a52eff69f2445df4f9b17ad2b417be66c3710',
          ciphertext='874d6191b620e3261bef6864990db6ce9806f66b7970fdff8617187bb9fffdff5ae4df3edbd5d35e5b4f09020db03eab1e031dda2fbe03d1792170a0f3009cee')
def crypt(data,key,iv):return AES.new(key,AES.MODE_CTR,nonce=b'',initial_value=int.from_bytes(iv,'big')).decrypt(data)
assert crypt(bytes.fromhex(NIST['plaintext']),bytes.fromhex(NIST['key']),bytes.fromhex(NIST['iv'])).hex()==NIST['ciphertext']
def tobytes(digits):
    n=0
    for v in digits:n=n*83+v
    return n.to_bytes(max(1,(n.bit_length()+7)//8),'big')
def todigits(data):
    n=int.from_bytes(data,'big');out=[]
    while n:n,v=divmod(n,83);out.append(v)
    return out[::-1] or [0]
def textcheck(data):
    try:return dict(valid_utf8=True,text=data.decode('utf-8'))
    except UnicodeDecodeError as exc:return dict(valid_utf8=False,byte_span=[exc.start,exc.end],reason=exc.reason)
controls=[]
for name,key,iv in PAIRS:
    assert len(key)==len(iv)==16
    for i in range(9):
        plain=f'THE EYES ARE WATCHING. CASE {i}. 0123456789. Hyvää yötä!'.encode('utf-8')
        cipher=crypt(plain,key,iv);assert cipher[0]!=0
        digits=todigits(cipher);assert tobytes(digits)==cipher
        for h in (0,1):
            row=([i] if h else [])+digits;decoded=crypt(tobytes(row[h:]),key,iv);assert decoded==plain
            controls.append(dict(pair=name,h=h,row=row,plaintext_hex=plain.hex(),ciphertext_hex=cipher.hex(),input_sha256=sha(plain)))
raw=(ROOT/'data/corpus.json').read_bytes();rows=json.loads(raw)['full']
assert sha(raw)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276' and sum(map(len,rows.values()))==1036
records=[]
for name,key,iv in PAIRS:
    for h in (0,1):
        for n,row in rows.items():
            cipher=tobytes(row[h:]);plain=crypt(cipher,key,iv)
            assert todigits(cipher)==row[h:]
            records.append(dict(pair=name,h=h,panel=n,ciphertext_hex=cipher.hex(),plaintext_hex=plain.hex(),input_sha256=sha(cipher),**textcheck(plain)))
result=dict(corpus_sha256=sha(raw),code_sha256=sha(Path(__file__).read_bytes()),plan_sha256=sha((P/'PLAN.md').read_bytes()),
            crypto_version=Crypto.__version__,nist=NIST,pairs=[dict(name=n,key_hex=k.hex(),iv_hex=v.hex(),key_iv_sha256=sha(k+v)) for n,k,v in PAIRS],controls=controls,records=records)
(P/'result.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(dict(decodes=len(records),utf8_valid=sum(r['valid_utf8'] for r in records))))

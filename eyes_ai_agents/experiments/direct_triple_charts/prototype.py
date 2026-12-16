"""Direct triple readout; distinct from movingblank and NOT a recovered cipher."""
import itertools,math
TRIPLES=list(itertools.combinations(range(9),3));HEADS=TRIPLES[1:]
def chart(order,a,b):
    if math.gcd(a,84)!=1:raise ValueError('a must be a unit modulo84')
    triples=TRIPLES if order=='lex'else sorted(TRIPLES,key=lambda t:t[::-1])
    return [triples[(a*c+b)%84]for c in range(84)]
def extract(head,positions):return [head[i]for i in positions]+[x for i,x in enumerate(head)if i not in positions]
def encrypt(word,key,initial=None):
    head=list(range(9))if initial is None else list(initial);inverse={t:c for c,t in enumerate(key)};out=[]
    for command in word:
        positions=HEADS[command];out.append(inverse[tuple(sorted(head[i]for i in positions))]);head=extract(head,positions)
    return out,head
def decrypt(ciphertext,key,initial=None):
    head=list(range(9))if initial is None else list(initial);word=[]
    for c in ciphertext:
        positions=tuple(sorted(head.index(x)for x in key[c]))
        if positions not in HEADS:raise ValueError('collector head is unavailable')
        word.append(HEADS.index(positions));head=extract(head,positions)
    return word,head
def reverse(word,final):
    head=list(final)
    for command in reversed(word):
        positions=HEADS[command];order=list(positions)+[i for i in range(9)if i not in positions];prior=[None]*9
        for new,old in enumerate(order):prior[old]=head[new]
        head=prior
    return head

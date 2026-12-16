import hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    raw=json.loads((ROOT/'data/corpus.json').read_bytes());row=raw['full']['E1']
    z=json.loads((HERE/'actual_schema.json').read_bytes());assert z['parameter']==[83,49,72,38]
    known={(i,t):h for i,t,h in z['condition']['assignments']}
    first,last=4,13;card=row[first];assert card==row[last]==62
    pos=known[0,first];assert pos==18
    board=[None]*83;board[pos]=card;values=iter(c for c in range(83)if c!=card)
    for q in range(83):
        if board[q]is None:board[q]=next(values)
    trace=[]
    for t in range(first,last):
        h=known[0,t];partner=(h+49)%83
        assert (pos==h)==(row[t]==card)
        before=pos
        if pos==h:pos=partner
        elif pos==partner:pos=h
        pos=(pos+72)%83
        board[h],board[partner]=board[partner],board[h];board=board[-72:]+board[:-72]
        assert board.index(card)==pos
        trace.append(dict(raw=t,observed_output=row[t],assumed_head=h,card62_before=before,card62_after=pos))
    assert pos==51>=38
    # Only these guessed inputs, two identical outputs, and fixed update/read
    # semantics enter the proof. No root, nonce, otherpanel, B6 or derived pins.
    proof=dict(status='VERIFIED_OBSTRUCTION',parameter=[83,49,72,38],panel='E1',first_raw=4,next_raw=13,repeated_card=62,
               assumed_raw_interval=[4,13],assumed_heads=[known[0,t]for t in range(4,13)],trace=trace,
               forced_next_head=pos,allowed_heads=[0,38],required_K_at_least=52,
               initial_key_or_nonce_assumption_needed=False,other_panels_or_B6_needed=False,
               corpus_sha256=sha(ROOT/'data/corpus.json'),schema_sha256=sha(HERE/'actual_schema.json'),checker_sha256=sha(HERE/'obstruction.py'),
               coordinates='zero-based/header-inclusive/half-open')
    (HERE/'obstruction.json').write_text(json.dumps(proof,indent=2)+'\n');print(json.dumps(proof,indent=2))
if __name__=='__main__':main()

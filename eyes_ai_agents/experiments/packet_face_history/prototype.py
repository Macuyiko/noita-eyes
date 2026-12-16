"""Illustrative moving-blank packet cipher; NOT a recovered Eyes mechanism."""
def operation(command,packets=28):
    if packets<3 or not 0<=command<2*(packets-1):raise ValueError('invalid command/packet count')
    b=1+command//2;f=1+command%2;c=1+b%(packets-1);p=list(range(3*packets))
    for face in range(3):
        p[face]=3*b+(face+f)%3;p[3*b+face]=3*c+face;p[3*c+face]=face
    return p
def initial(key,packets=28):
    if sorted(key)!=list(range(3*packets-1)):raise ValueError('key must permute all nonblank tile labels')
    return [None]+list(key),list(range(3*packets))
def step(board,frame,command,packets=28):
    p=operation(command,packets);new=[frame[p[x]]for x in range(3*packets)]
    oldblank,target=frame[0],new[0];symbol=board[target]
    assert symbol is not None;board[oldblank],board[target]=board[target],board[oldblank]
    return new,symbol
def undo(board,frame,command,packets=28):
    p=operation(command,packets);inverse=[p.index(x)for x in range(3*packets)];old=[frame[inverse[x]]for x in range(3*packets)]
    board[old[0]],board[frame[0]]=board[frame[0]],board[old[0]]
    return old
def encrypt(commands,key,packets=28):
    board,frame=initial(key,packets);out=[]
    for command in commands:frame,symbol=step(board,frame,command,packets);out.append(symbol)
    return out
def decrypt(ciphertext,key,packets=28):
    board,frame=initial(key,packets);out=[]
    for symbol in ciphertext:
        target=board.index(symbol);head=frame.index(target);b,f=divmod(head,3)
        if b==0 or f==0:raise ValueError('symbol is unavailable in this state')
        command=2*(b-1)+f-1;frame,actual=step(board,frame,command,packets);assert actual==symbol;out.append(command)
    return out

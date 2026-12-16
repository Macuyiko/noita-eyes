"""Constant-clock packet prototype; NOT an established Eyes encoder."""
def operation(command,packets=28,clock=1):
    if packets<3 or clock not in range(3)or not 0<=command<2*(packets-1):raise ValueError('invalid parameters')
    b=1+command//2;f=[v for v in range(3)if v!=clock][command%2];c=1+b%(packets-1);p=[]
    for x in range(3*packets):
        block,face=divmod(x,3);target=b if block==0 else c if block==b else 0 if block==c else block
        p.append(3*target+(face+clock+(f if block==0 else 0))%3)
    return p
def initial(key,packets=28):
    if sorted(key)!=list(range(3*packets-1)):raise ValueError('invalid key')
    return [None]+list(key),list(range(3*packets))
def step(board,frame,command,packets=28,clock=1):
    p=operation(command,packets,clock);new=[frame[p[x]]for x in range(3*packets)];a,b=frame[0],new[0]
    symbol=board[b];assert symbol is not None;board[a],board[b]=board[b],board[a];return new,symbol
def undo(board,frame,command,packets=28,clock=1):
    p=operation(command,packets,clock);inverse=[p.index(x)for x in range(3*packets)];old=[frame[inverse[x]]for x in range(3*packets)]
    board[old[0]],board[frame[0]]=board[frame[0]],board[old[0]];return old
def encrypt(commands,key,packets=28,clock=1):
    board,frame=initial(key,packets);out=[]
    for command in commands:frame,c=step(board,frame,command,packets,clock);out.append(c)
    return out
def decrypt(ciphertext,key,packets=28,clock=1):
    board,frame=initial(key,packets);out=[];allowed=[f for f in range(3)if f!=clock]
    for c in ciphertext:
        head=frame.index(board.index(c));b,h=divmod(head,3);f=(h-clock)%3
        if b==0 or f not in allowed:raise ValueError('unavailable tile')
        command=2*(b-1)+allowed.index(f);frame,actual=step(board,frame,command,packets,clock);assert actual==c;out.append(command)
    return out

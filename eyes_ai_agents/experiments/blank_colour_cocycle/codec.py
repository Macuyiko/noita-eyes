def epsilon(d):
    return -1 if (d//2)%2 else 1


def step(board,blank,direction,d):
    n = len(board)
    if not 0 < d < n:
        raise ValueError('input offset')
    target = (blank+direction*d)%n
    output = board[target]
    assert output != -1
    board[blank],board[target] = board[target],board[blank]
    return output,target,direction*epsilon(d)


def encrypt(word,initial,direction=1):
    board = list(initial); blank = board.index(-1); outputs = []
    for d in word:
        output,blank,direction = step(board,blank,direction,d)
        outputs.append(output)
    return outputs,board,blank,direction


def decrypt(outputs,initial,direction=1,alphabet=None):
    board = list(initial); blank = board.index(-1); word = []
    for output in outputs:
        target = board.index(output)
        d = direction*(target-blank)%len(board)
        if not d or (alphabet is not None and d not in alphabet):
            raise ValueError('input not in alphabet')
        actual,blank,direction = step(board,blank,direction,d)
        assert actual == output
        word.append(d)
    return word,board,blank,direction


def reverse(word,final,blank,direction):
    board = list(final)
    for d in reversed(word):
        direction *= epsilon(d)
        old_blank = (blank-direction*d)%len(board)
        board[blank],board[old_blank] = board[old_blank],board[blank]
        blank = old_blank
    return board,blank,direction

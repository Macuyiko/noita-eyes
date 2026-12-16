import itertools


def geometry(n=9,k=3):
    positions = list(itertools.combinations(range(n),k))
    first = tuple(range(k))
    reverse_inputs = set()
    for p in positions:
        if p == first:
            continue
        order = list(p)+[i for i in range(n) if i not in p]
        reverse_inputs.add(tuple(sorted(order.index(i) for i in first)))
    allowed = [p for p in positions if p != first and p not in reverse_inputs]
    return positions,allowed,reverse_inputs


POSITIONS,INPUTS,FORBIDDEN = geometry()
INDEX = {p:i for i,p in enumerate(POSITIONS)}


def extract(head,p):
    order = list(p)+[i for i in range(len(head)) if i not in p]
    return [head[i] for i in order]


def encrypt(word,initial,head=None):
    board = list(initial); head = list(range(9)) if head is None else list(head)
    assert board[INDEX[tuple(sorted(head[:3]))]] == -1
    out = []
    for command in word:
        p = INPUTS[command]
        before = INDEX[tuple(sorted(head[:3]))]
        head = extract(head,p)
        after = INDEX[tuple(sorted(head[:3]))]
        out.append(board[after]); assert board[after] != -1
        board[before],board[after] = board[after],board[before]
    return out,board,head


def decrypt(outputs,initial,head=None):
    board = list(initial); head = list(range(9)) if head is None else list(head)
    word = []
    for tile in outputs:
        target = POSITIONS[board.index(tile)]
        p = tuple(sorted(head.index(card) for card in target))
        if p not in INPUTS:
            raise ValueError('tile requires excluded input')
        command = INPUTS.index(p); word.append(command)
        before = INDEX[tuple(sorted(head[:3]))]
        head = extract(head,p)
        after = INDEX[tuple(sorted(head[:3]))]
        assert board[after] == tile
        board[before],board[after] = board[after],board[before]
    return word,board,head


def reverse(word,final,head):
    board = list(final); head = list(head)
    for command in reversed(word):
        p = INPUTS[command]
        order = list(p)+[i for i in range(9) if i not in p]
        previous = [None]*9
        for new,old in enumerate(order):
            previous[old] = head[new]
        after = INDEX[tuple(sorted(head[:3]))]
        before = INDEX[tuple(sorted(previous[:3]))]
        board[before],board[after] = board[after],board[before]
        head = previous
    return board,head

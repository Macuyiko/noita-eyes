"""Hypothesis prototype, NOT a recovered Noita cipher.

State is [(card_identity, orientation_mod_3), ...], position0 unread.
Inputs0..3*(n-1)-1 select positions1..n-1 and face offsets0..2.
The last two inputs emit fixed auxiliary symbols and leave state unchanged.
Outputs use normalized card/face codes3*identity+face, then two auxiliaries.
"""


def step(state,selector):
    n = len(state)
    if selector in (3*(n-1),3*(n-1)+1):
        return 3*n+selector-3*(n-1)
    if not 0 <= selector < 3*(n-1):
        raise ValueError('input selector')
    position,face = 1+selector//3,selector%3
    card,orientation = state[position]
    output = 3*card+(orientation+face)%3
    state[position],state[0] = state[0],(card,(orientation+1)%3)
    return output


def encrypt(inputs,initial):
    state = list(initial)
    outputs = [step(state,selector) for selector in inputs]
    return outputs,state


def decrypt(outputs,initial):
    state,inputs = list(initial),[]
    n = len(state)
    for output in outputs:
        if output in (3*n,3*n+1):
            selector = 3*(n-1)+output-3*n
        elif 0 <= output < 3*n:
            card,face = divmod(output,3)
            position = next(i for i,(identity,_) in enumerate(state) if identity == card)
            if position == 0:
                raise ValueError('cannot read pivot card')
            selector = 3*(position-1)+(face-state[position][1])%3
        else:
            raise ValueError('output code')
        assert step(state,selector) == output
        inputs.append(selector)
    return inputs,state


def reverse_step(state,selector):
    n = len(state)
    if selector in (3*(n-1),3*(n-1)+1):
        return
    position = 1+selector//3
    card,orientation = state[0]
    state[0],state[position] = state[position],(card,(orientation-1)%3)

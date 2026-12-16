"""Rollback relative root-slot equations over a cyclic deck."""


class Positions:
    def __init__(self,n):
        self.n = n
        self.parents = list(range(n))
        self.offsets = [0]*n
        self.slots = [1]*n
        self.full = (1<<n)-1

    def root(self,x):
        offset = 0
        while self.parents[x] != x:
            offset += self.offsets[x]
            x = self.parents[x]
        return x,offset % self.n

    def add(self,x,y,delta):
        """Impose position[x] - position[y] = delta, returning an undo token."""
        rx,ox = self.root(x)
        ry,oy = self.root(y)
        offset = (delta-ox+oy) % self.n
        if rx == ry:
            return False if offset else None
        if self.slots[rx].bit_count() > self.slots[ry].bit_count():
            rx,ry = ry,rx
            offset = (-offset) % self.n
        moved = ((self.slots[rx]<<offset)&self.full) | (self.slots[rx]>>(self.n-offset))
        if moved & self.slots[ry]:
            return False
        old = self.slots[ry]
        self.slots[ry] |= moved
        self.parents[rx] = ry
        self.offsets[rx] = offset
        return rx,ry,old

    def undo(self,token):
        if token is not None:
            child,parent,old = token
            self.parents[child] = child
            self.offsets[child] = 0
            self.slots[parent] = old

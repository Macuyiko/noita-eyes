"""Raw quantized fivegram lookup, NOT a full AZdecrypt scoring implementation."""
from pathlib import Path
ALPHABET = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ '

class RawFivegrams:
    def __init__(self, path=Path(__file__).with_name('model.bin')):
        self.table = Path(path).read_bytes()
        if len(self.table) != 27**5: raise ValueError('wrong dense table size')
        self.indices = {c:i for i,c in enumerate(ALPHABET)}

    def value(self, gram):
        if len(gram) != 5: raise ValueError('requires exactly five characters')
        k = 0
        for c in gram: k = 27*k+self.indices[c]
        return self.table[k]

    def total(self, text):
        # Reject unsupported characters even in strings shorter than five.
        for c in text: self.indices[c]
        return sum(self.value(text[i:i+5]) for i in range(len(text)-4))

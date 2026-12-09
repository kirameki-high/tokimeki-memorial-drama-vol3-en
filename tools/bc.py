"""Tokenizer for GAMExx.SZ bytecode (guessed): c0 NN = call, e0 b = u8, e3 hhll = u16, e4 x4 = u32, d0..df = small int."""
def tokens(c):
    i = 0
    while i < len(c):
        b = c[i]
        if b == 0xc0: yield i, 'call', c[i+1]; i += 2
        elif b == 0xe0: yield i, 'u8', c[i+1]; i += 2
        elif b == 0xe3: yield i, 'u16', int.from_bytes(c[i+1:i+3], 'big'); i += 3
        elif b == 0xe4: yield i, 'u32', int.from_bytes(c[i+1:i+5], 'big'); i += 5
        elif 0xd0 <= b <= 0xdf: yield i, 'int', b - 0xd0; i += 1
        else: yield i, 'raw', b; i += 1

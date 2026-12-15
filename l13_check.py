#!/usr/bin/env python3
"""Scratch check for L13: a pure-Python model of leanVM's Keccak-256 (verifier/src/hash.rs) and of its
duplex sponge (verifier/src/transcript.rs), to see which permutation inputs of a crafted leaf coincide with
transcript permutation inputs.  Not leanVM code; written from the cited Rust."""
import os, random

M64 = (1 << 64) - 1
RC = [0x0000000000000001, 0x0000000000008082, 0x800000000000808A, 0x8000000080008000, 0x000000000000808B,
      0x0000000080000001, 0x8000000080008081, 0x8000000000008009, 0x000000000000008A, 0x0000000000000088,
      0x0000000080008009, 0x000000008000000A, 0x000000008000808B, 0x800000000000008B, 0x8000000000008089,
      0x8000000000008003, 0x8000000000008002, 0x8000000000000080, 0x000000000000800A, 0x800000008000000A,
      0x8000000080008081, 0x8000000000008080, 0x0000000080000001, 0x8000000080008008]
RHO = [0, 1, 62, 28, 27, 36, 44, 6, 55, 20, 3, 10, 43, 25, 39, 41, 45, 15, 21, 8, 18, 2, 61, 56, 14]
PI = [i // 5 + 5 * ((2 * (i % 5) + 3 * (i // 5)) % 5) for i in range(25)]
rol = lambda v, n: ((v << n) | (v >> (64 - n))) & M64 if n else v


def keccak_f(a):
    a = list(a)
    for rc in RC:
        c = [a[x] ^ a[x + 5] ^ a[x + 10] ^ a[x + 15] ^ a[x + 20] for x in range(5)]
        d = [c[(x + 4) % 5] ^ rol(c[(x + 1) % 5], 1) for x in range(5)]
        a = [a[i] ^ d[i % 5] for i in range(25)]
        b = [0] * 25
        for i in range(25):
            b[PI[i]] = rol(a[i], RHO[i])
        a = [b[i] ^ ((~b[5 * (i // 5) + (i % 5 + 1) % 5] & M64) & b[5 * (i // 5) + (i % 5 + 2) % 5]) for i in range(25)]
        a[0] ^= rc
    return a


def lanes_of(block):  # 136 bytes -> 17 lanes, LE
    return [int.from_bytes(block[8 * i:8 * i + 8], "little") for i in range(17)]


def keccak256_calls(data):
    """Return (digest, [permutation inputs]) following hash.rs:78-96."""
    st, inputs = [0] * 25, []
    blocks, tail = [data[i:i + 136] for i in range(0, len(data) - len(data) % 136, 136)], data[len(data) - len(data) % 136:]
    last = bytearray(136)
    last[:len(tail)] = tail
    last[len(tail)] ^= 0x01
    last[135] ^= 0x80
    for blk in blocks + [bytes(last)]:
        for i, w in enumerate(lanes_of(blk)):
            st[i] ^= w
        inputs.append(tuple(st))
        st = keccak_f(st)
    dig = b"".join(st[i].to_bytes(8, "little") for i in range(4))
    return dig, inputs


assert keccak256_calls(b"")[0].hex() == "c5d2460186f7233c927e7db2dcc703c0e500b653ca82273b7bfad8045d85a470"
assert keccak256_calls(bytes(i % 256 for i in range(512)))[0].hex() == \
    "f55ba327291604f0e5be6651752398b7be2331aad65f5763ce067df95cc13be1"  # hash.rs:145 vector
print("Keccak-256 model matches the two vectors of hash.rs:134-146 that were tried")


class Sponge:  # transcript.rs:25-88
    def __init__(self, iv, pi):
        st = [0] * 25
        st[0:4] = [int.from_bytes(iv[8 * i:8 * i + 8], "little") for i in range(4)]
        st[4:8] = [int.from_bytes(pi[8 * i:8 * i + 8], "little") for i in range(4)]
        self.calls = [tuple(st)]
        self.state = keccak_f(st)
        self.pending = []

    def duplex(self):
        inp = list(self.state)
        inp[:16] = [0] * 16
        for i, (c0, c1, tag) in enumerate(self.pending):
            inp[4 * i:4 * i + 4] = [c0, c1, 0, tag]
        self.calls.append(tuple(inp))
        self.state = keccak_f(inp)
        self.pending = []

    def observe(self, c0, c1):
        if len(self.pending) == 4:
            self.duplex()
        self.pending.append((c0, c1, 1))


rnd = random.Random(1)
IV, PI_ = os.urandom(32), os.urandom(32)
sp = Sponge(IV, PI_)
for _ in range(8):  # the 8 announced scalars (lib.rs:266)
    sp.observe(rnd.getrandbits(64), 0)
sp.observe(rnd.getrandbits(64), rnd.getrandbits(64))  # root half 1: flushes announced scalars 5..8
sp.observe(rnd.getrandbits(64), rnd.getrandbits(64))
print("transcript permutation calls before the third duplex:", len(sp.calls), "(seed, duplex 1, duplex 2)")
T_seed, T_d1, T_d2 = sp.calls[:3]

# --- item 3: first block = IV || PI || 0^72
M_head = IV + PI_ + bytes(72)
print("seed input as bytes == IV||PI||0^136:", b"".join(w.to_bytes(8, "little") for w in T_seed)[:136] == M_head)

# 256 B leaf (level >= 1): 120 free bytes after the first block
leaf256 = M_head + os.urandom(120)
_, in256 = keccak256_calls(leaf256)
print("level>=1 leaf, 256 B:  Keccak calls =", len(in256), "| call 1 == seed input:", in256[0] == T_seed,
      "| call 2 == duplex 1 input:", in256[1] == T_d1)

# 512 B leaf (level 0, only if lanes = 64): blocks 2, 3 chosen to replay duplex 1 and duplex 2
S0 = keccak_f(list(T_seed))
B2 = [S0[i] ^ T_d1[i] for i in range(16)] + [0]          # lane 16 of the block is 0: duplex keeps lane 16
S1 = keccak_f(list(T_d1))
B3 = [S1[i] ^ T_d2[i] for i in range(16)] + [0]
to_b = lambda ls: b"".join(w.to_bytes(8, "little") for w in ls)
leaf512 = M_head + to_b(B2) + to_b(B3) + os.urandom(104)
assert len(leaf512) == 512
_, in512 = keccak_f and keccak256_calls(leaf512)
print("level-0 leaf, 512 B:   Keccak calls =", len(in512), "| calls 1..3 == seed, duplex 1, duplex 2:",
      [in512[0] == T_seed, in512[1] == T_d1, in512[2] == T_d2])
print("                       call 4 (padded) lane 16 =", hex(in512[3][16]), "(top byte 0x80 pad XOR chain lane 16)")

# --- node hash: 64 B, one padded block
_, innode = keccak256_calls(os.urandom(64))
print("node hash: lane 8 =", hex(innode[0][8]), " lane 16 =", hex(innode[0][16]), " (seed has both 0)")

# --- a message shorter than 136 B never reproduces the seed input
_, inshort = keccak256_calls(M_head[:135])
print("135 B message starting with the seed block: call 1 == seed input:", inshort[0] == T_seed)
_, inexact = keccak256_calls(M_head)
print("136 B message == seed block:  call 1 == seed input:", inexact[0] == T_seed, "| calls =", len(inexact))

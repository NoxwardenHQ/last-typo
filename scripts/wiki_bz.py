"""Module: read a bzip2 file from the middle. Finds block marks at any bit and checks each block's own checksum."""
import bz2
MAG = bytes.fromhex('314159265359')
END = 25779555029136

def blocks(d):
    n = len(d) * 8
    v = int.from_bytes(d, 'big')
    pos = []
    for s in range(8):
        t = (v >> s).to_bytes(len(d), 'big') if s else d
        i = t.find(MAG)
        while i >= 0:
            pos.append(i * 8 - s)
            i = t.find(MAG, i + 1)
    e = END.to_bytes(6, 'big')
    ends = []
    for s in range(8):
        t = (v >> s).to_bytes(len(d), 'big') if s else d
        i = t.find(e)
        while i >= 0:
            ends.append(i * 8 - s)
            i = t.find(e, i + 1)
    pos = sorted((p for p in pos if p >= 0))
    cut = sorted(pos + [p for p in ends if p >= 0])
    out = []
    import bisect
    for p in pos:
        j = bisect.bisect_right(cut, p)
        if j >= len(cut):
            break
        q = cut[j]
        L = q - p
        a = p // 8
        b = (q + 7) // 8
        w = int.from_bytes(d[a:b], 'big') >> b * 8 - q & (1 << L) - 1
        crc = w >> L - 80 & 4294967295
        x = w << 80 | END << 32 | crc
        L += 80
        pad = -L % 8
        raw = b'BZh9' + (x << pad).to_bytes((L + pad) // 8, 'big')
        try:
            out.append(bz2.decompress(raw))
        except (OSError, ValueError):
            out.append(None)
    return out

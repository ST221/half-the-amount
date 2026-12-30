"""Coin change by halving, one long whole number a case (or a few), turned round: place j holds the coefficient of x^(d-j)."""
import os
from math import prod

number = int.from_bytes
P = 1000000007
END = 100                                          # from this amount on the rest is done by a plain table


def lanes(w, v, n):
    """The number v in every place of w bits, for n bits or a little less."""
    return int.from_bytes((v * ((1 << 8 * w) // ((1 << w) - 1))).to_bytes(w, 'little') * (n // (8 * w)), 'little')


# places of 5, 10, 20, 40 bits, or of 4, 8, 16, 32, 64 where few remainders are needed
EVEN = {w: lanes(2 * w, (1 << w) - 1, n) for w, n in (
    (5, 101000), (10, 202000), (20, 404000), (40, 808000), (80, 17600),
    (4, 28000), (8, 56000), (16, 112000), (32, 224000), (160, 26000), (320, 26000))}
HIGH = {w: [(w - h, lanes(w, (1 << h) - 1 << w - h, n)) for h in hs] for w, n, hs in (
    (8, 28000, (3, 1)), (16, 56000, (5, 2)), (32, 112000, (8, 4, 2)), (64, 224000, (24, 12, 4)),
    (10, 101000, (3, 1)), (20, 202000, (6, 2)), (40, 404000, (6, 2)))}
OVER = lanes(40, 1023 << 30, 404000)
QUOT = lanes(40, 2047, 404000)
FACTORIAL = [1]
for i in range(1, 101):
    FACTORIAL.append(FACTORIAL[-1] * i)
LOW = lanes(64, (1 << 34) - 1, 224000)


def less(x, w):
    """The same numbers modulo P in places of w bits, 40 or 64, each below 2 ** 31 or 2 ** 34."""
    if w == 40:
        return x - ((x & OVER) * 17592 >> 44 & QUOT) * P
    x -= ((x >> 30 & LOW) * 17592 >> 14 & LOW) * P
    return x - ((x >> 30 & LOW) * 17592 >> 14 & LOW) * P


def look(parts, w):
    """The least power of two in HIGH that no place reaches, w if none is known."""
    for h, mask in HIGH[w]:
        for x in parts:
            if x & mask:
                break
        else:
            return h
    return w


def ways(a, coins, few):
    """The number of ways to pay a, not yet reduced; no coin is larger than a."""
    if a <= END:
        # no count is larger than the number of partitions of 100, below 2 ** 28
        x = 1 << a * 30
        for c in coins:
            while c <= a:
                x += x >> c * 30
                c += c
        return x & 0x3fffffff
    odd = [c for c in coins if c & 1]
    rest = [c for c in coins if not c & 1]
    m = len(odd)
    # the first round: m different odd numbers have at most 23 (m = 9), 722 (15), 456358 (25) subsets of one sum
    top = 0
    x = 1
    d = i = 0
    if few:
        w, room, full, left = (4, m, 64, 34) if m < 9 else (8, 13, 64, 34)
    else:
        w, room, full, left = (5, m, 40, 31) if m < 10 else (10, 15, 40, 31)
    worn = False                                   # no look is worth it: the places are full of remainders
    for c in odd[:room]:                           # while the powers do not reach a
        if d + c > a:
            break
        x += x << c * w
        d += c
        i += 1
    n = 1
    if i < m:
        x <<= (a - d) * w
        d = a
        for c in odd[i:room]:
            x += x >> c * w
        i = room
        top = w
    else:
        top = min(m, w)
    while True:
        # what is left of the round; d is a here
        if i < m:
            if n == 1:
                while i < m:
                    room = w - top
                    if not room and w <= full and not worn:
                        top = look((x,), w)
                        room = w - top
                    if not room:
                        if w < full:
                            e = EVEN[w]
                            parts = [x & e, x >> w & e]
                            n = 2
                            w += w
                            break
                        if w == full:
                            x = less(x, w)
                            top = left
                            worn = True
                        else:
                            # rare: at most 101 places, one at a time
                            y = 0
                            for q in range(d, -1, -1):
                                y = y << w | (x >> q * w & (1 << w) - 1) % P
                            x = y
                            top = 30
                        room = w - top
                    part = odd[i:i + room]
                    for c in part:
                        x += x >> c * w
                    i += room
                    top += len(part)
            while i < m:
                room = w - top
                if not room:
                    if not worn:
                        top = look(parts, w)
                        room = w - top
                    if not room:
                        if w < full:
                            e = EVEN[w]
                            parts = [y & e for y in parts] + [y >> w & e for y in parts]
                            n += n
                            w += w
                        else:
                            parts = [less(y, w) for y in parts]
                            top = left
                            worn = True
                        room = w - top
                part = odd[i:i + room]
                if n == 2:
                    y, z = parts
                    for c in part:
                        s = (c >> 1) * w
                        y, z = y + (z >> s), z + (y >> s + w)
                    parts = y, z
                else:
                    for c in part:
                        parts = [y + (parts[c + q & n - 1] >> (c + q) // n * w) for q, y in enumerate(parts)]
                i += room
                top += len(part)
        # every other place stays, those with the parity of a
        h = a >> 1
        if n > 1:
            parts = parts[::2]
            n >>= 1
            if n == 1:
                x, = parts
            d = h
        else:
            if a - d & 1:
                if not d:
                    return 0
                x >>= w
                d -= 1
            d >>= 1
            if w == 64:
                x = number(memoryview(x.to_bytes(16 * d + 16, 'little')).cast('Q')[::2].tobytes(), 'little')
            elif w == 40 and h > END:
                b = x.to_bytes(10 * d + 10, 'little')
                g = bytearray(5 * d + 5)
                for i in range(5):
                    g[i::5] = b[i::10]
                x = int.from_bytes(g, 'little')
            else:
                x &= EVEN[w]
                w += w
        a = h
        odd = [c for c in odd if c <= a]
        if rest:
            rest = [c >> 1 for c in rest]
            odd += [c for c in rest if c & 1]
            rest = [c for c in rest if not c & 1]
        if a <= END and n == 1:
            odd += rest
            if w == full and not worn:
                top = look((x,), w)
            # the lists that pay at most a: fewer than the volume of the simplex that holds their unit cubes
            m = len(odd)
            if (a + sum(odd)) ** m >> w - top < FACTORIAL[m] * prod(odd):
                if d < a:
                    x <<= (a - d) * w
                for c in odd:
                    while c <= a:
                        x += x >> c * w
                        c += c
                return x & (1 << w) - 1
            odd = [c for c in odd if c & 1]
        i = 0
        m = len(odd)
        odd.sort(reverse=d == a)
        if d < a and m:
            # still short: grow while the powers do not reach a
            for c in odd:
                if d + c > a or top == w:
                    x <<= (a - d) * w
                    d = a
                    break
                x += x << c * w
                d += c
                top += 1
                i += 1


def main():
    source = os.environ.get('MAKEFUN_INPUT_DIR', '/input')
    target = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    for name in os.listdir(source):
        if name.endswith('.in'):
            with open(source + '/' + name) as f:
                lines = f.read().split('\n')
            out = []
            for i in range(1, 2 * int(lines[0]), 2):
                a = int(lines[i].split()[1])
                coins = [c for c in map(int, lines[i + 1].split()) if c <= a]
                out.append(ways(a, coins, a < 3000 and len(coins) < 40) % P if coins else 0)
            with open(target + '/' + name[:-3] + '.out', 'w') as f:
                f.write('\n'.join(map(str, out)) + '\n')


main()
os._exit(0)

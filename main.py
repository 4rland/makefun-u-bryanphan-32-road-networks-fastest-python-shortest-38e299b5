import os
from _heapq import heappop, heappush

INF = 1 << 62
_WS_TO_COMMA = bytes.maketrans(b" \t\n\r\x0b\x0c", b",,,,,,")


def parse(data):
    # For large inputs the C JSON scanner beats map(int, split()) by enough
    # to pay for importing json; for small ones it does not.  Any input the
    # JSON route cannot read exactly (leading zeros, repeated blanks, ...)
    # falls back to the plain route.
    if len(data) > 650000:
        try:
            from json import loads

            body = data.translate(_WS_TO_COMMA)
            if body[-1:] == b",":
                body = body[:-1]
            return loads(b"[" + body + b"]")
        except Exception:
            pass
    return list(map(int, data.split()))


def solve(data):
    a = parse(data)
    if not a:
        return ""
    t = a[0]
    p = 1
    out = []
    append_out = out.append
    pop = heappop
    push = heappush
    for _ in range(t):
        n = a[p]
        m = a[p + 1]
        s = a[p + 2]
        p += 3
        hubs = a[p:p + s]
        p += s
        adj = [[] for _ in range(n)]
        cmax = -1
        if m:
            q = p + 3 * m
            # Sample the first weights: only if they are all small is it
            # worth confirming the exact maximum for Dial's algorithm.
            if max(a[p + 2:p + 146:3]) <= 64:
                cmax = max(a[p + 2:q:3])
            # Edge encoded as one int: (v << 20) | w  (w <= 10^6 < 2^20)
            it = iter(a[p:q])
            for u, v, w in zip(it, it, it):
                adj[u].append((v << 20) | w)
            p = q
        dist = [INF] * n
        if 0 <= cmax <= 64:
            # Dial's algorithm: circular buckets, heap only over the
            # distinct bucket distances currently present.
            mod = cmax + 1
            buckets = [[] for _ in range(mod)]
            b0 = buckets[0]
            for h in hubs:
                if dist[h]:
                    dist[h] = 0
                    b0.append(h)
            bh = [0]
            while bh:
                d = pop(bh)
                b = buckets[d % mod]
                while b:
                    v = b.pop()
                    if dist[v] != d:
                        continue
                    for x in adj[v]:
                        nd = d + (x & 1048575)
                        to = x >> 20
                        if nd < dist[to]:
                            dist[to] = nd
                            nb = buckets[nd % mod]
                            if not nb:
                                push(bh, nd)
                            nb.append(to)
        else:
            heap = []
            for h in hubs:
                if dist[h]:
                    dist[h] = 0
                    heap.append(h)  # (0 << 13) | h
            # Heap entry encoded as one int: (d << 13) | v  (v < 5000 < 2^13)
            while heap:
                e = pop(heap)
                d = e >> 13
                v = e & 8191
                if d != dist[v]:
                    continue
                for x in adj[v]:
                    nd = d + (x & 1048575)
                    to = x >> 20
                    if nd < dist[to]:
                        dist[to] = nd
                        push(heap, (nd << 13) | to)
        unreach = dist.count(INF)
        append_out("%d %d" % (n - unreach, sum(dist) - unreach * INF))
    return "\n".join(out) + "\n"


def main():
    if os.path.isdir("/input"):
        in_dir, out_dir = "/input", "/output"
    else:
        in_dir, out_dir = "input", "output"
    os.makedirs(out_dir, exist_ok=True)
    for name in sorted(os.listdir(in_dir)):
        if name.endswith(".in"):
            with open(os.path.join(in_dir, name), "rb") as f:
                data = f.read()
            with open(os.path.join(out_dir, name[:-3] + ".out"), "w") as f:
                f.write(solve(data))


main()

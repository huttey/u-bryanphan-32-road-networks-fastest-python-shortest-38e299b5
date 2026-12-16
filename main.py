import os
from _heapq import heappush, heappop


def solve(data):
    a = list(map(int, data.split()))
    if not a:
        return ""
    t = a[0]
    p = 1
    out = []
    push = heappush
    pop = heappop
    for _ in range(t):
        n = a[p]
        m = a[p + 1]
        s = a[p + 2]
        p += 3
        hubs = a[p:p + s]
        p += s
        adj = [[] for _ in range(n)]
        end = p + 3 * m
        ws = a[p + 2:end:3]
        for u, v, w in zip(a[p:end:3], a[p + 1:end:3], ws):
            adj[u].append((w << 13) | v)
        p = end
        count = 0
        total = 0
        # Benchmarked dispatch (practice + synthetic 78-80k-road maps):
        # small weights -> Dial buckets; dense maps -> dist-pruned heap
        # (duplicate pushes hurt the settled-only heap there); else the
        # settled-only packed heap, which wins on sparse maps.
        wmax = max(ws) if m >= 3000 and m >= 2 * n else 999
        if wmax <= 16:
            # Dial: queued distances span at most wmax, so wmax+1 circular
            # buckets suffice. m >= 2n guard keeps long thin chains (where
            # empty-bucket scanning would dominate) on the heap path.
            dist = [1 << 62] * n
            size = wmax + 1
            buckets = [[] for _ in range(size)]
            for h in hubs:
                if dist[h]:
                    dist[h] = 0
                    buckets[0].append(h)
            pending = len(buckets[0])
            d = 0
            idx = 0
            while pending:
                bucket = buckets[idx]
                while bucket:
                    node = bucket.pop()
                    pending -= 1
                    if dist[node] != d:
                        continue
                    count += 1
                    total += d
                    for e in adj[node]:
                        v = e & 8191
                        w = e >> 13
                        nd = d + w
                        if nd < dist[v]:
                            dist[v] = nd
                            j = idx + w
                            if j >= size:
                                j -= size
                            buckets[j].append(v)
                            pending += 1
                d += 1
                idx += 1
                if idx == size:
                    idx = 0
        elif m >= 4 * n:
            dist = [1 << 62] * n
            heap = []
            for h in hubs:
                if dist[h]:
                    dist[h] = 0
                    heap.append(h)
            while heap:
                x = pop(heap)
                node = x & 8191
                d = x >> 13
                if d != dist[node]:
                    continue
                count += 1
                total += d
                base = x & -8192
                for e in adj[node]:
                    v = e & 8191
                    nd = d + (e >> 13)
                    if nd < dist[v]:
                        dist[v] = nd
                        push(heap, base + e)
        else:
            settled = bytearray(n)
            # heapify not needed: hub keys are ids (<8192), distance 0
            heap = list(hubs)
            while heap:
                x = pop(heap)
                node = x & 8191
                if settled[node]:
                    continue
                settled[node] = 1
                count += 1
                total += x >> 13
                base = x & -8192
                for e in adj[node]:
                    if not settled[e & 8191]:
                        push(heap, base + e)
        out.append(f"{count} {total}")
    return "\n".join(out) + "\n"


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    for name in sorted(os.listdir(in_dir)):
        if name.endswith(".in"):
            with open(os.path.join(in_dir, name), "rb") as f:
                data = f.read()
            with open(os.path.join(out_dir, name[:-3] + ".out"), "w") as f:
                f.write(solve(data))


if __name__ == "__main__":
    main()

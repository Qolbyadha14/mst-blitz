"""Minimum Spanning Tree Blitz — fastest exact solver (Python 3.13, stdlib only).

Reads one graph from /input/<id>.in, writes the exact MST total (or -1
when disconnected) to /output/<id>.out. Kruskal's algorithm: edges packed
into single ints and sorted, union-find with path halving + union by size,
early stop after n-1 edges. Exact Python ints throughout (weights up to
2**62 - 1, totals past 2**63); no floats, no network, no randomness, no
clock, no model call. Deterministic.
"""

import os


def main():
    names = os.listdir("/input")
    name = names[0]
    with open("/input/" + name, "rb") as f:
        data = f.read()
    nums = list(map(int, data.split()))
    n = nums[0]
    m = nums[1]
    outname = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    out = -1
    if n == 1:
        out = 0
    elif m >= n - 1:
        # Edges packed into one int each: (w << 32) | (u << 16) | v.
        # u, v < 50000 < 2**16 and w < 2**62, so packing is exact and
        # sorting ints orders by (w, u, v) — any tie-break gives the same
        # MST total. Sorting ints beats sorting (w, u, v) tuples by
        # ~12-22% locally. Self-loops are dropped while packing.
        keys = [(w << 32) | (u << 16) | v
                for w, u, v in zip(nums[4::3], nums[2::3], nums[3::3])
                if u != v]
        keys.sort()
        parent = list(range(n))
        size = [1] * n
        total = 0
        taken = 0
        need = n - 1
        for k in keys:
            u = (k >> 16) & 0xFFFF
            v = k & 0xFFFF
            w = k >> 32
            ru = u
            while parent[ru] != ru:
                parent[ru] = parent[parent[ru]]
                ru = parent[ru]
            rv = v
            while parent[rv] != rv:
                parent[rv] = parent[parent[rv]]
                rv = parent[rv]
            if ru != rv:
                if size[ru] < size[rv]:
                    ru, rv = rv, ru
                parent[rv] = ru
                size[ru] += size[rv]
                total += w
                taken += 1
                if taken == need:
                    break
        if taken == need:
            out = total
    os.makedirs("/output", exist_ok=True)
    fd = os.open("/output/" + outname, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o644)
    os.write(fd, str(out).encode() + b"\n")
    os.close(fd)
    os._exit(0)


main()

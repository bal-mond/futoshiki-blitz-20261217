import os
import sys

# Precomputed geometry per board size N: peers (row+col mates), units
# (rows then columns), and each cell's (row-unit, column-unit) indices.
_GEO = {}


def geometry(n):
    g = _GEO.get(n)
    if g is None:
        peers = []
        for r in range(n):
            for c in range(n):
                p = [r * n + cc for cc in range(n) if cc != c]
                p += [rr * n + c for rr in range(n) if rr != r]
                peers.append(p)
        units = [[r * n + c for c in range(n)] for r in range(n)]
        units += [[r * n + c for r in range(n)] for c in range(n)]
        cell_units = [(i // n, n + i % n) for i in range(n * n)]
        g = (peers, units, cell_units)
        _GEO[n] = g
    return g


def solve_one(n, givens, succ, pred, degree):
    """succ[i]: cells that must exceed i; pred[i]: cells that must be below i."""
    peers, units, cell_units = geometry(n)
    full = (1 << n) - 1
    start = [full] * (n * n)
    for i, v in enumerate(givens):
        if v:
            start[i] = 1 << (v - 1)

    def propagate(dom, stack):
        # Queue propagation (singleton elimination, inequality bound
        # trimming), then hidden singles / naked pairs -- but only in
        # rows/columns touched since the last scan. The parent state was
        # fully propagated, so untouched units stay exhausted.
        touched = bytearray(2 * n)
        for x in stack:
            a, b = cell_units[x]
            touched[a] = 1
            touched[b] = 1
        while True:
            while stack:
                x = stack.pop()
                d = dom[x]
                if not d:
                    return False
                if d & (d - 1) == 0:  # singleton: clear value from peers
                    for p in peers[x]:
                        if dom[p] & d:
                            dom[p] &= ~d
                            if not dom[p]:
                                return False
                            stack.append(p)
                            a, b = cell_units[p]
                            touched[a] = 1
                            touched[b] = 1
                # x < y  =>  y > min(x);   y < x  =>  y < max(x). Trimming
                # with current bounds carries inequality information
                # through still-empty cells.
                if succ[x]:
                    lo = (d & -d).bit_length()  # minimum value in domain
                    keep_above = full ^ ((1 << lo) - 1)
                    for y in succ[x]:
                        ny = dom[y] & keep_above
                        if ny != dom[y]:
                            if not ny:
                                return False
                            dom[y] = ny
                            stack.append(y)
                            a, b = cell_units[y]
                            touched[a] = 1
                            touched[b] = 1
                if pred[x]:
                    hi = d.bit_length()  # maximum value in domain
                    keep_below = (1 << (hi - 1)) - 1
                    for y in pred[x]:
                        ny = dom[y] & keep_below
                        if ny != dom[y]:
                            if not ny:
                                return False
                            dom[y] = ny
                            stack.append(y)
                            a, b = cell_units[y]
                            touched[a] = 1
                            touched[b] = 1
            if not any(touched):
                return True
            scan = [u for u in range(2 * n) if touched[u]]
            touched = bytearray(2 * n)
            for ui in scan:
                unit = units[ui]
                counts = [0] * (n + 1)
                last = [0] * (n + 1)
                pairs = {}
                for cell in unit:
                    d = dom[cell]
                    if d & (d - 1):
                        if d.bit_count() == 2:
                            pairs.setdefault(d, []).append(cell)
                        while d:
                            b = d & -d
                            v = b.bit_length()
                            counts[v] += 1
                            last[v] = cell
                            d ^= b
                    else:
                        v = d.bit_length()
                        counts[v] += 1
                        last[v] = cell
                for v in range(1, n + 1):
                    cv = counts[v]
                    if cv == 0:
                        return False
                    if cv == 1:
                        cell = last[v]
                        bit = 1 << (v - 1)
                        if dom[cell] != bit:
                            dom[cell] = bit
                            stack.append(cell)
                            a, b = cell_units[cell]
                            touched[a] = 1
                            touched[b] = 1
                for d, cells in pairs.items():
                    if len(cells) > 2:
                        return False
                    if len(cells) == 2:
                        a1, b1 = cells
                        for cell in unit:
                            if cell != a1 and cell != b1:
                                nd = dom[cell] & ~d
                                if nd != dom[cell]:
                                    if not nd:
                                        return False
                                    dom[cell] = nd
                                    stack.append(cell)
                                    a, b = cell_units[cell]
                                    touched[a] = 1
                                    touched[b] = 1

    def search(dom, stack):
        if not propagate(dom, stack):
            return None
        # MRV branching, ties broken by inequality degree.
        best = -1
        best_size = n + 1
        best_deg = -1
        for i, d in enumerate(dom):
            s = d.bit_count()
            if 1 < s < best_size or (s == best_size and degree[i] > best_deg):
                best = i
                best_size = s
                best_deg = degree[i]
        if best < 0:
            return dom
        d = dom[best]
        while d:
            b = d & -d
            d ^= b
            child = dom[:]
            child[best] = b
            got = search(child, [best])
            if got is not None:
                return got
        return None

    return search(start, list(range(n * n)))


def run(data):
    nums = list(map(int, data.split()))
    if not nums:
        return ""
    t = nums[0]
    pos = 1
    out_lines = []
    append = out_lines.append
    for _ in range(t):
        n = nums[pos]
        k = nums[pos + 1]
        pos += 2
        nn = n * n
        givens = nums[pos:pos + nn]
        pos += nn
        succ = [[] for _ in range(nn)]
        pred = [[] for _ in range(nn)]
        degree = [0] * nn
        for _ in range(k):
            a = nums[pos] * n + nums[pos + 1]
            b = nums[pos + 2] * n + nums[pos + 3]
            pos += 4
            succ[a].append(b)
            pred[b].append(a)
            degree[a] += 1
            degree[b] += 1
        sol = solve_one(n, givens, succ, pred, degree)
        for r in range(n):
            base = r * n
            append(" ".join(str(sol[base + c].bit_length()) for c in range(n)))
    return "\n".join(out_lines) + "\n"


def main():
    try:
        names = os.listdir("/input")
    except OSError:
        names = []
    names = [x for x in names if x.endswith(".in")]
    if names:
        name = names[0]
        with open("/input/" + name, "rb") as f:
            data = f.read()
        result = run(data)
        os.makedirs("/output", exist_ok=True)
        with open("/output/" + name[:-3] + ".out", "w") as f:
            f.write(result)
    else:
        sys.stdout.write(run(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()

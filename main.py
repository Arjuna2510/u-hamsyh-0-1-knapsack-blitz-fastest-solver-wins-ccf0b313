import sys
import os
from bisect import bisect_right

SHIFT = 47
MASK = (1 << SHIFT) - 1
# item packing: (weight << 30) | value  (weights <= 1e12, values <= 1e9)
ITEM_MASK = (1 << 30) - 1
FRONTIER_CAP = 16384


class _Blowup(Exception):
    pass


from itertools import chain


def _frontier(W, items, cap=FRONTIER_CAP):
    """Pareto-frontier solver. items: packed ints, sorted by weight desc
    (packed-int order groups equal weights, values desc within a group).
    Items of one weight are taken as a group: taking m of them means taking
    the m most valuable, so one merged update per group replaces m single
    updates. Returns the pruned frontier list of packed (weight, value)
    pairs. Raises _Blowup if the frontier grows past the cap."""
    fr = [0]
    n = len(items)
    i = 0
    while i < n:
        wi = items[i] >> 30
        vals = []
        j = i
        while j < n and (items[j] >> 30) == wi:
            vals.append(items[j] & ITEM_MASK)
            j += 1
        i = j
        M = len(vals)
        maxm = W // wi
        if M > maxm:
            M = maxm
        if M == 0:
            continue
        parts = [fr]
        s = 0
        for m in range(1, M + 1):
            s += vals[m - 1]
            mw = m * wi
            lim = ((W - mw) << SHIFT) | MASK
            cut = bisect_right(fr, lim)
            if cut == 0:
                break
            parts.append([k + ((mw << SHIFT) + s) for k in fr[:cut]])
        if len(parts) == 1:
            continue
        merged = sorted(chain.from_iterable(parts))
        out = []
        best = -1
        for k in merged:
            v = k & MASK
            if v > best:
                out.append(k)
                best = v
        fr = out
        if len(fr) > cap:
            raise _Blowup()
    return fr


def _dp_cap(W, items):
    """Classic DP over capacities, tight loop. Only called when n*W is small."""
    dp = [0] * (W + 1)
    for p in items:
        wi = p >> 30
        vi = p & ITEM_MASK
        if wi > W or vi == 0:
            continue
        for c in range(W, wi - 1, -1):
            nv = dp[c - wi] + vi
            if nv > dp[c]:
                dp[c] = nv
    return dp[W]


def _dp_val(W, items, total_v):
    """DP over values: dp[v] = min weight achieving value v."""
    INF = 1 << 62
    dp = [INF] * (total_v + 1)
    dp[0] = 0
    for p in items:
        wi = p >> 30
        vi = p & ITEM_MASK
        if wi > W or vi == 0:
            continue
        for v in range(total_v, vi - 1, -1):
            nw = dp[v - vi] + wi
            if nw < dp[v]:
                dp[v] = nw
    for v in range(total_v, -1, -1):
        if dp[v] <= W:
            return v
    return 0


def _mitm(W, items):
    """Meet in the middle for n <= 30. items: packed ints."""
    n = len(items)
    h = n // 2

    left = _frontier(W, sorted(items[:h], reverse=True), 1 << 20)
    right = _frontier(W, sorted(items[h:], reverse=True), 1 << 20)
    rw = [k >> SHIFT for k in right]
    rv = [k & MASK for k in right]
    best = 0
    for k in left:
        w = k >> SHIFT
        v = k & MASK
        i = bisect_right(rw, W - w) - 1
        if i >= 0:
            tot = v + rv[i]
            if tot > best:
                best = tot
    return best


def _solve_case(W, items, total_v):
    """items: packed ints of usable positive-value items; total weight > W."""
    n = len(items)
    if n == 0 or W == 0:
        return 0
    items.sort(reverse=True)  # heaviest first: keeps the frontier small early
    try:
        fr = _frontier(W, items)
        return fr[-1] & MASK if fr else 0
    except _Blowup:
        pass
    # Frontier blew up: fall back to the cheapest exact method the case allows.
    nw = n * W
    nv = n * total_v
    if n <= 30 and (1 << (n // 2 + 1)) < nw and (1 << (n // 2 + 1)) < nv:
        return _mitm(W, items)
    if nw <= 2000000 and nw <= nv:
        return _dp_cap(W, items)
    return _dp_val(W, items, total_v)


def main(argv):
    if len(argv) >= 3:
        in_path, out_path = argv[1], argv[2]
    else:
        names = os.listdir('/input')
        name = names[0]
        in_path = '/input/' + name
        out_path = '/output/' + (name[:-3] + '.out' if name.endswith('.in') else name + '.out')
    with open(in_path, 'rb') as f:
        data = f.read()
    nums = list(map(int, data.split()))
    t = nums[0]
    i = 1
    out = []
    for _ in range(t):
        n = nums[i]
        W = nums[i + 1]
        i += 2
        items = []
        tot_w = 0
        tot_v = 0
        for _ in range(n):
            w = nums[i]
            v = nums[i + 1]
            i += 2
            if w <= W and v > 0:
                items.append((w << 30) | v)
                tot_w += w
                tot_v += v
        if tot_w <= W:
            out.append(str(tot_v))
        else:
            out.append(str(_solve_case(W, items, tot_v)))
    d = os.path.dirname(out_path)
    if d:
        os.makedirs(d, exist_ok=True)
    with open(out_path, 'w') as f:
        f.write('\n'.join(out))
        if out:
            f.write('\n')


if __name__ == '__main__':
    main(sys.argv)

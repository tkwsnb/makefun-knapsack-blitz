from bisect import bisect_right
from operator import itemgetter
import os

IN_DIR = "/input"
OUT_DIR = "/output"

_get0 = itemgetter(0)
_get1 = itemgetter(1)


def _solve_cap(items, W):
    if W <= 100_000 and len(items) > 8 * (W + 1):
        tmp = [(w, -v) for w, v in items]
        tmp.sort()
        pruned = []
        prev_w = -1
        rem = 0
        for w, nv in tmp:
            if w != prev_w:
                prev_w = w
                rem = W // w
            if rem:
                pruned.append((w, -nv))
                rem -= 1
        items = pruned
    else:
        items.sort(key=_get0)

    dp = [0] * (W + 1)
    cur = 0
    for w, v in items:
        nxt = cur + w
        if nxt > W:
            nxt = W
        if nxt > cur:
            dp[cur + 1 : nxt + 1] = [dp[cur]] * (nxt - cur)
        dp[w : nxt + 1] = map(max, dp[w : nxt + 1], [x + v for x in dp[: nxt + 1 - w]])
        cur = nxt
    return dp[cur]


def _solve_val(items, W, tv):
    items.sort(key=_get1)
    dp = [W + 1] * (tv + 1)
    dp[0] = 0
    cur = 0
    for w, v in items:
        nxt = cur + v
        dp[v : nxt + 1] = map(min, dp[v : nxt + 1], [x + w for x in dp[: cur + 1]])
        cur = nxt
    a = tv
    while dp[a] > W:
        a -= 1
    return a


def _enum_subsets(part, W):
    subs = [(0, 0)]
    for w, v in part:
        lim = W - w
        subs += [(cw + w, cv + v) for cw, cv in subs if cw <= lim]
    return subs


def _solve_mitm(items, W):
    mid = (len(items) + 1) >> 1
    left = _enum_subsets(items[:mid], W)
    right = _enum_subsets(items[mid:], W)
    right.sort()

    rw = []
    rv = []
    best_v = -1
    for w, v in right:
        if v > best_v:
            if rw and rw[-1] == w:
                rv[-1] = v
            else:
                rw.append(w)
                rv.append(v)
            best_v = v

    ans = 0
    for w, v in left:
        tot = v + rv[bisect_right(rw, W - w) - 1]
        if tot > ans:
            ans = tot
    return ans


def _solve_frontier(items, W):
    front = [(0, 0)]
    for w, v in items:
        lim = W - w
        shifted = [(cw + w, cv + v) for cw, cv in front if cw <= lim]
        if not shifted:
            continue
        merged = []
        i = 0
        j = 0
        na = len(front)
        nb = len(shifted)
        best_v = -1
        while i < na and j < nb:
            aw, av = front[i]
            bw, bv = shifted[j]
            if aw < bw:
                cw, cv = aw, av
                i += 1
            elif bw < aw:
                cw, cv = bw, bv
                j += 1
            else:
                cw = aw
                cv = av if av >= bv else bv
                i += 1
                j += 1
            if cv > best_v:
                merged.append((cw, cv))
                best_v = cv
        while i < na:
            cw, cv = front[i]
            i += 1
            if cv > best_v:
                merged.append((cw, cv))
                best_v = cv
        while j < nb:
            cw, cv = shifted[j]
            j += 1
            if cv > best_v:
                merged.append((cw, cv))
                best_v = cv
        front = merged
    return front[-1][1]


def solve(ws, vs, W):
    items = [(w, v) for w, v in zip(ws, vs) if v and w <= W]
    if not items:
        return 0

    tw = sum(map(_get0, items))
    tv = sum(map(_get1, items))
    if tw <= W:
        return tv

    n = len(items)
    inf = 1 << 60
    cap_cost = n * (W + 1) if W <= 2_000_000 else inf
    val_cost = n * (tv + 1) if tv <= 2_000_000 else inf
    mitm_cost = (1 << (n >> 1)) * 10 if n <= 32 else inf

    best = cap_cost
    if val_cost < best:
        best = val_cost
    if mitm_cost < best:
        best = mitm_cost

    if best == inf:
        return _solve_frontier(items, W)
    if best == cap_cost:
        return _solve_cap(items, W)
    if best == val_cost:
        return _solve_val(items, W, tv)
    return _solve_mitm(items, W)


def main():
    in_name = next(name for name in os.listdir(IN_DIR) if name.endswith(".in"))
    stem = in_name[:-3]

    with open(os.path.join(IN_DIR, in_name), "rb") as f:
        nums = list(map(int, f.read().split()))

    t = nums[0]
    idx = 1
    ans = []
    append_ans = ans.append
    for _ in range(t):
        n = nums[idx]
        W = nums[idx + 1]
        idx += 2
        end = idx + 2 * n
        if n == 0 or W == 0:
            append_ans(0)
        else:
            append_ans(solve(nums[idx:end:2], nums[idx + 1 : end : 2], W))
        idx = end

    os.makedirs(OUT_DIR, exist_ok=True)
    with open(os.path.join(OUT_DIR, stem + ".out"), "w", encoding="ascii") as f:
        f.write("\n".join(map(str, ans)) + "\n")


if __name__ == "__main__":
    main()

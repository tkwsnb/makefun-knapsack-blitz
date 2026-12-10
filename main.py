import os
from bisect import bisect_right
from operator import itemgetter

IN_DIR = "/input"
OUT_DIR = "/output"

_GET0 = itemgetter(0)
_GET1 = itemgetter(1)
_INF = 1 << 60


def _mitm(items, W):
    mid = len(items) >> 1
    left = [(0, 0)]
    for iw, iv in items[:mid]:
        lim = W - iw
        left += [(w + iw, v + iv) for w, v in left if w <= lim]
    right = [(0, 0)]
    for iw, iv in items[mid:]:
        lim = W - iw
        right += [(w + iw, v + iv) for w, v in right if w <= lim]
    right.sort()
    rw = []
    rv = []
    rw_app = rw.append
    rv_app = rv.append
    best = -1
    for w, v in right:
        if v > best:
            best = v
            if rw and rw[-1] == w:
                rv[-1] = v
            else:
                rw_app(w)
                rv_app(v)
    br = bisect_right
    ans = 0
    for w, v in left:
        cand = v + rv[br(rw, W - w) - 1]
        if cand > ans:
            ans = cand
    return ans


def _frontier(items, W):
    front = [(0, 0)]
    for iw, iv in items:
        lim = W - iw
        cand = [(w + iw, v + iv) for w, v in front if w <= lim]
        if not cand:
            continue
        merged = []
        append = merged.append
        i = 0
        j = 0
        nf = len(front)
        nc = len(cand)
        best = -1
        while i < nf and j < nc:
            fw, fv = front[i]
            cw, cv = cand[j]
            if fw < cw:
                if fv > best:
                    best = fv
                    append((fw, fv))
                i += 1
            elif cw < fw:
                if cv > best:
                    best = cv
                    append((cw, cv))
                j += 1
            else:
                v = fv if fv >= cv else cv
                if v > best:
                    best = v
                    append((fw, v))
                i += 1
                j += 1
        while i < nf:
            fw, fv = front[i]
            if fv > best:
                best = fv
                append((fw, fv))
            i += 1
        while j < nc:
            cw, cv = cand[j]
            if cv > best:
                best = cv
                append((cw, cv))
            j += 1
        front = merged
    return front[-1][1]


def solve(ws, vs, W):
    if W <= 0 or not ws:
        return 0
    items = [(w, v) for w, v in zip(ws, vs) if v and w <= W]
    if not items:
        return 0
    tw = sum(map(_GET0, items))
    tv = sum(map(_GET1, items))
    if tw <= W:
        return tv
    n = len(items)
    c_cap = n * (W + 1) if W <= 2_000_000 else _INF
    c_val = n * (tv + 1) if tv <= 2_000_000 else _INF
    c_mitm = (1 << (n >> 1)) * 6 if n <= 32 else _INF
    best_cost = min(c_cap, c_val, c_mitm)
    if best_cost == _INF:
        return _frontier(items, W)
    if best_cost == c_cap:
        if n > 8 * (W + 1) and W <= 100_000:
            pairs = [(w, -v) for w, v in items]
            pairs.sort()
            pruned = []
            append = pruned.append
            prev_w = -1
            rem = 0
            for w, neg_v in pairs:
                if w != prev_w:
                    prev_w = w
                    rem = W // w
                if rem:
                    append((w, -neg_v))
                    rem -= 1
            items = pruned
        W1 = W + 1
        dp = [0] * W1
        for w, v in items:
            dp[w:] = map(max, dp[w:], [x + v for x in dp[: W1 - w]])
        return dp[W]
    if best_cost == c_val:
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
    return _mitm(items, W)


def main():
    name = next(f for f in os.listdir(IN_DIR) if f.endswith(".in"))
    stem = name[:-3]
    with open(os.path.join(IN_DIR, name), "rb") as f:
        nums = list(map(int, f.read().split()))
    T = nums[0]
    i = 1
    ans = []
    append = ans.append
    for _ in range(T):
        N = nums[i]
        W = nums[i + 1]
        i += 2
        end = i + (N << 1)
        seg = nums[i:end]
        i = end
        append(solve(seg[0::2], seg[1::2], W))
    os.makedirs(OUT_DIR, exist_ok=True)
    with open(os.path.join(OUT_DIR, stem + ".out"), "w") as f:
        f.write("\n".join(map(str, ans)) + "\n")


if __name__ == "__main__":
    main()

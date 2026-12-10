import os
from bisect import bisect_right
from operator import itemgetter

IN_DIR = "/input"
OUT_DIR = "/output"

_get0 = itemgetter(0)
_get1 = itemgetter(1)


def _cap_dp(items, W):
    n = len(items)
    if n > 8 * (W + 1) and W <= 100_000:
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
        nxt1 = nxt + 1
        dp[w:nxt1] = map(max, dp[w:nxt1], [x + v for x in dp[: nxt1 - w]])
        cur = nxt
    return dp[cur]


def _val_dp(items, W, tv):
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


def _enum_half(half, W):
    subs = [(0, 0)]
    for w, v in half:
        lim = W - w
        subs += [(sw + w, sv + v) for sw, sv in subs if sw <= lim]
    return subs


def _mitm(items, W):
    mid = len(items) >> 1
    left = _enum_half(items[:mid], W)
    right = _enum_half(items[mid:], W)
    right.sort()
    rw = []
    rv = []
    max_v = -1
    for w, v in right:
        if v > max_v:
            rw.append(w)
            rv.append(v)
            max_v = v
    best = 0
    for sw, sv in left:
        cand = sv + rv[bisect_right(rw, W - sw) - 1]
        if cand > best:
            best = cand
    return best


def _frontier(items, W):
    cur = [(0, 0)]
    for dw, dv in items:
        lim = W - dw
        nxt = [(w + dw, v + dv) for w, v in cur if w <= lim]
        res = []
        i = 0
        j = 0
        la = len(cur)
        lb = len(nxt)
        max_v = -1
        while i < la and j < lb:
            aw, av = cur[i]
            bw, bv = nxt[j]
            if aw < bw:
                if av > max_v:
                    res.append((aw, av))
                    max_v = av
                i += 1
            elif bw < aw:
                if bv > max_v:
                    res.append((bw, bv))
                    max_v = bv
                j += 1
            else:
                v = av if av >= bv else bv
                if v > max_v:
                    res.append((aw, v))
                    max_v = v
                i += 1
                j += 1
        while i < la:
            aw, av = cur[i]
            if av > max_v:
                res.append((aw, av))
                max_v = av
            i += 1
        while j < lb:
            bw, bv = nxt[j]
            if bv > max_v:
                res.append((bw, bv))
                max_v = bv
            j += 1
        cur = res
    return cur[-1][1]


def solve(ws, vs, W):
    if sum(ws) <= W:
        return sum(vs)
    items = [(w, v) for w, v in zip(ws, vs) if v and w <= W]
    if not items:
        return 0
    tw = sum(map(_get0, items))
    tv = sum(map(_get1, items))
    if tw <= W:
        return tv

    n = len(items)
    best_method = 0
    best_cost = 10**18
    if W <= 2_000_000:
        c = n * (W + 1)
        if c < best_cost:
            best_cost = c
            best_method = 1
    if tv <= 2_000_000:
        c = n * (tv + 1)
        if c < best_cost:
            best_cost = c
            best_method = 2
    if n <= 32:
        c = (1 << (n >> 1)) * 10
        if c < best_cost:
            best_cost = c
            best_method = 3

    if best_method == 1:
        return _cap_dp(items, W)
    if best_method == 2:
        return _val_dp(items, W, tv)
    if best_method == 3:
        return _mitm(items, W)
    return _frontier(items, W)


def main():
    name = next(f for f in os.listdir(IN_DIR) if f.endswith(".in"))
    stem = name[:-3]
    with open(os.path.join(IN_DIR, name), "rb") as f:
        nums = list(map(int, f.read().split()))

    T = nums[0]
    ans = []
    i = 1
    for _ in range(T):
        n = nums[i]
        W = nums[i + 1]
        i += 2
        if n == 0:
            ans.append(0)
            continue
        end = i + 2 * n
        if W == 0:
            ans.append(0)
            i = end
            continue
        ans.append(solve(nums[i:end:2], nums[i + 1 : end : 2], W))
        i = end

    os.makedirs(OUT_DIR, exist_ok=True)
    with open(os.path.join(OUT_DIR, stem + ".out"), "w") as f:
        f.write("\n".join(map(str, ans)) + "\n")


if __name__ == "__main__":
    main()

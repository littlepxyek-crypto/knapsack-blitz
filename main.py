"""Exact 0/1 knapsack solver for the make.fun Knapsack Blitz bounty.

Reads every /input/<id>.in batch file and writes /output/<id>.out with one
line per case: the maximum total value achievable within capacity W.

Each case is dispatched to the fastest exact method for its shape:
  - everything fits          -> sum of values
  - n * W small              -> DP over capacities (slice-comprehension update)
  - n * total value small    -> DP over values (min weight per value)
  - n <= 30                  -> meet in the middle with a Pareto frontier
Standard library only, no network.
"""

import os
from bisect import bisect_right

LIMIT = 2_000_000
INF = 1 << 62


def solve_dp_capacity(items, cap):
    dp = [0] * (cap + 1)
    for w, v in items:
        dp[w:] = [a if a >= b + v else b + v for a, b in zip(dp[w:], dp)]
    return dp[cap]


def solve_dp_value(items, cap, total_value):
    dp = [INF] * (total_value + 1)
    dp[0] = 0
    for w, v in items:
        dp[v:] = [a if a <= b + w else b + w for a, b in zip(dp[v:], dp)]
    for value in range(total_value, -1, -1):
        if dp[value] <= cap:
            return value
    return 0


def _subsets(items):
    res = [(0, 0)]
    for w, v in items:
        res += [(w + sw, v + sv) for sw, sv in res]
    return res


def solve_mitm(items, cap):
    half = len(items) // 2
    left = _subsets(items[:half])
    right = _subsets(items[half:])
    right.sort()
    ws = []
    vs = []
    best = -1
    for w, v in right:
        if v > best:
            ws.append(w)
            vs.append(v)
            best = v
    ans = 0
    for w, v in left:
        if w > cap:
            continue
        i = bisect_right(ws, cap - w) - 1
        if i >= 0:
            total = v + vs[i]
            if total > ans:
                ans = total
        elif v > ans:
            ans = v
    return ans


def solve_sparse(items, cap):
    """Exact DP over reachable weights only, Pareto-pruned.

    Used when no bounded regime matches: a dense table would need up to
    cap or total-value entries (cap can be 10**18), while the reachable
    state set stays as small as the instance allows.
    """
    states = {0: 0}
    for w, v in items:
        new = dict(states)
        for sw, sv in states.items():
            nw = sw + w
            if nw <= cap:
                nv = sv + v
                if nv > new.get(nw, -1):
                    new[nw] = nv
        states = {}
        best = -1
        for sw in sorted(new):
            sv = new[sw]
            if sv > best:
                states[sw] = sv
                best = sv
    return max(states.values())


def solve_case(items, cap):
    takeable_w = 0
    takeable_v = 0
    usable = []
    base = 0
    for w, v in items:
        if w > cap:
            continue
        takeable_w += w
        takeable_v += v
        if v == 0:
            continue
        if w == 0:
            base += v
            continue
        usable.append((w, v))
    if takeable_w <= cap:
        return takeable_v
    n = len(usable)
    if n == 0:
        return base
    total_value = 0
    for _, v in usable:
        total_value += v
    cost_cap = n * cap
    cost_val = n * total_value
    best_method = None
    best_cost = None
    if cost_cap <= LIMIT:
        best_method = 1
        best_cost = cost_cap
    if cost_val <= LIMIT and (best_cost is None or cost_val < best_cost):
        best_method = 2
        best_cost = cost_val
    if n <= 30:
        cost_mitm = (1 << (n // 2)) * n
        if best_cost is None or cost_mitm < best_cost:
            best_method = 3
            best_cost = cost_mitm
    if best_method == 1:
        return base + solve_dp_capacity(usable, cap)
    if best_method == 2:
        return base + solve_dp_value(usable, cap, total_value)
    if best_method == 3:
        return base + solve_mitm(usable, cap)
    # No bounded regime matched (outside the brief's guarantee): stay exact
    # without risking an astronomical dense table — the sparse DP over
    # reachable weights is bounded by the instance, not by cap or value.
    return base + solve_sparse(usable, cap)


def solve_text(text):
    nums = list(map(int, text.split()))
    pos = 0
    t = nums[pos]
    pos += 1
    out = []
    for _ in range(t):
        n = nums[pos]
        cap = nums[pos + 1]
        pos += 2
        items = []
        for _ in range(n):
            items.append((nums[pos], nums[pos + 1]))
            pos += 2
        out.append(str(solve_case(items, cap)))
    return "\n".join(out) + "\n"


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    for name in sorted(os.listdir(in_dir)):
        if not name.endswith(".in"):
            continue
        with open(os.path.join(in_dir, name), "r") as fh:
            result = solve_text(fh.read())
        out_name = name[:-3] + ".out"
        with open(os.path.join(out_dir, out_name), "w") as fh:
            fh.write(result)


if __name__ == "__main__":
    main()

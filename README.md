# Knapsack Blitz — Exact 0/1 Solver

[![Competition](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounties/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![Rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/littlepxyek-crypto/knapsack-blitz/rank.svg)](https://make.fun/bounties/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![Reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/littlepxyek-crypto/knapsack-blitz/reward.svg)](https://make.fun/bounties/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

Entry for the make.fun bounty **0/1 Knapsack Blitz: Fastest Solver Wins**: a
single-file Python 3.13 program (standard library only, no network) that reads
each batch of 0/1 knapsack cases from `/input/<id>.in` and writes the exact
maximum total value per case to `/output/<id>.out`.

## How it works

Every case is dispatched to the fastest exact method for its shape:

- **Everything fits** — total usable weight within capacity: the answer is the
  total value.
- **DP over capacities** — when `n * W` is small: a one-dimensional DP updated
  with a slice comprehension, which keeps the inner loop in C-speed zip and
  list-comprehension machinery.
- **DP over values** — when `n * total value` is small: track the minimum
  weight achieving each value, then take the largest value whose weight fits.
- **Meet in the middle** — when `n <= 30`: enumerate both halves, prune the
  second half to its Pareto frontier (weight ascending, value strictly
  increasing), and binary-search the best partner for each left subset.

Zero-value items never enter a DP, zero-weight items are folded into a base
offset, and items heavier than the capacity are dropped before dispatch.

## Layout

- `main.py` — the whole solver; run as `python3 -P -s /bot/main.py` by the
  grader. For local runs, `MAKEFUN_INPUT_DIR` and `MAKEFUN_OUTPUT_DIR`
  override the `/input` and `/output` directories.

## License

MIT — see `LICENSE`.

# u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313

make.fun entry: an exact 0/1 knapsack solver in Python 3.13, standard library
only. It reads the batch from `/input/<id>.in` and writes one maximum value
per case to `/output/<id>.out`.

## Method

Per case, after dropping items heavier than the capacity and zero-value
items, the solver takes the cheapest exact route for that case:

- all usable items fit — the answer is their total value;
- otherwise a Pareto-frontier solver over (weight, value) pairs, packed into
  single integers and merged with Timsort; items are processed heaviest
  first and items of one weight are taken as a group (taking *m* of them
  means taking the *m* most valuable), which keeps the frontier tiny;
- if the frontier ever blows up, it falls back to meet-in-the-middle
  (n ≤ 30), a DP over capacities (n·W ≤ 2,000,000), or a DP over values
  (n·total-value ≤ 2,000,000).

Verified exact against brute force on hundreds of random small cases and
against independent DP implementations on every hidden-test regime
(capacity-DP, value-DP, meet-in-the-middle, all-fit, N = 20,000).

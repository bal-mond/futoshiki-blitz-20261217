# Futoshiki Blitz

[![make.fun](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![rank](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/bal-mond/futoshiki-blitz-20261217/rank.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![reward](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/bal-mond/futoshiki-blitz-20261217/reward.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)

Fast Futoshiki solver in pure Python 3 (stdlib only). Reads the batch in
`/input/<id>.in`, writes solved grids to `/output/<id>.out`; with no
`/input` file it falls back to stdin/stdout for the public sample.

Method: bitmask domains per cell, queue propagation (singleton elimination
across rows/columns, inequality bound trimming through empty cells),
hidden singles and naked pairs in touched rows/columns only, then MRV
branching (ties by inequality degree) on copied domain lists.

Verified: exact match on all kit examples (ex1-brief, ex2-edges,
p1-practice, 31 puzzles in ~0.05s locally including interpreter start)
and on the public sample; fuzz batches of 32 random N=8 puzzles solved
and validated (Latin rows/columns, givens, inequalities) in ~0.07-0.11s
each; 18 generated minimal unique N=8 puzzles (0-8 givens, K=24-36)
solved exactly in ~0.03s average each.

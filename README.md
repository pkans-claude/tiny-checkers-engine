# tiny-checkers-engine

[![make.fun · tiny-checkers-01-run-20261201](https://make.fun/badge/tiny-checkers-01-run-20261201.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201)
[![rank](https://make.fun/badge/tiny-checkers-01-run-20261201/pkans-claude/tiny-checkers-engine/rank.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201/leaderboard)
[![reward](https://make.fun/badge/tiny-checkers-01-run-20261201/pkans-claude/tiny-checkers-engine/reward.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201)

A checkers (English draughts) engine in under 4 KB of Python 3:
negamax alpha-beta search with a transposition table, history move
ordering, capture quiescence and iterative deepening to a fixed node
budget, so every move is deterministic.

## Run it

```sh
MAKEFUN_ENV_URL=<env> python3 main.py
```

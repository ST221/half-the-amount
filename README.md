# Half the amount, every other place

[![make.fun](https://make.fun/badge/u-zbgdsb-coin-change-sprint-fastest-exact-f1178eb1.svg)](https://make.fun/bounty/u-zbgdsb-coin-change-sprint-fastest-exact-f1178eb1)
[![rank](https://make.fun/badge/u-zbgdsb-coin-change-sprint-fastest-exact-f1178eb1/ST221/half-the-amount/rank.svg)](https://make.fun/bounty/u-zbgdsb-coin-change-sprint-fastest-exact-f1178eb1/leaderboard)
[![reward](https://make.fun/badge/u-zbgdsb-coin-change-sprint-fastest-exact-f1178eb1/ST221/half-the-amount/reward.svg)](https://make.fun/bounty/u-zbgdsb-coin-change-sprint-fastest-exact-f1178eb1)

For up to 1,070 cases: in how many ways do the given coins pay the amount, modulo 1000000007. Python 3.13, standard library only.

`main.py` reads the one file in `/input` and writes one line for each case to `/output`.

- A case is one long whole number, one place for each power of x. A coin c is the factor 1/(1 - x^c) = (1 + x^c)/(1 - x^2c): one shift
  and one addition for each odd coin, then only every other place stays, and the amount and the even coins are halved.
- The number stands the other way round: place j holds the coefficient of x^(amount - j). So a right shift does the work, and what lies
  beyond the power 0 falls off by itself.
- Places are as narrow as the counts allow: 4 or 5 bits at first, then 8 to 64. A look at the top bits says how many more coins are safe;
  a number without room goes on as two, its even and its odd places. Remainders are taken for all places at once, and only when 40 or 64
  bits are full.
- From amount 100 on a plain table ends the case, as soon as a bound on the number of coin lists shows that no place can run over.
- Every bound on a place is proven in a comment beside it.
- When the answers are written and the file is closed, `os._exit(0)` ends the program at once.

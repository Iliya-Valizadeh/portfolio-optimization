# portfolio-optimization

**I built a stock portfolio with 26% less risk than an equal split of 49 US industries. It had less risk in 17 of 17 years, on data it had never seen.**

I wrote the rules down before the code that scores them and picked every setting on earlier
years. Then I ran the test once.

![Risk in each year: the equal split and the lowest-risk mix](reports/figures/risk_by_year.png)

| 2010 to 2026, after trading costs | Equal split | Lowest-risk mix |
|---|---|---|
| How much it swings in a year ([volatility](docs/glossary.md#volatility)) | 18.0% | **13.3%** |
| Average return in the equal split's 10 worst months | -9.5% | **-5.7%** |
| Worst drop from a peak ([drawdown](docs/glossary.md#drawdown)) | 38.3% | **34.5%** |
| Return for each unit of risk ([Sharpe ratio](docs/glossary.md#sharpe-ratio)) | 0.68 | 0.71 |
| Return a year | **12.7%** | 10.5% |

- The lower risk has a price, about two points of return a year. Return for each unit of risk held
  up, and 0.71 against 0.68 is too close to call a win.
- I tested five methods in all. On return for each unit of risk, which was my main question, none
  clearly beat the equal split.
- The test caught a false winner. [Momentum](docs/glossary.md#momentum) led in practice, 0.70
  against 0.53, and that lead was gone on new years.

## In plain words

Say you have $1,000 and want to own a piece of every US industry. The easy way is to put the
same amount in each one. I built a mix that leans on the calmer industries, and it moved up and
down about a quarter less. In the worst months it lost much less money. It also grew more slowly.
I tuned it on old years and checked it on later years it had never seen, with every trade paid for.

## Try it

```bash
make setup
make demo      # made-up returns, no download
make verify    # rebuilds every test number from the committed daily results
make data      # downloads the industry returns from Kenneth French's site
make practice  # scores all 23 settings on the practice years again
```

`make test-years` refuses to run, because the test years were already scored.

## Result

The test covers 4,233 trading days, from January 2010 to October 2026. Each dollar traded costs
10 [basis points](docs/glossary.md#basis-point). The Sharpe ratio is the return above cash for each unit of risk. A
rule wins only if its whole interval is above zero. The lowest-risk mix above is the shrunk
[minimum variance](docs/glossary.md#minimum-variance) row.

| Rule | Return a year | Volatility | Sharpe ratio | Worst [drawdown](docs/glossary.md#drawdown) | [Turnover](docs/glossary.md#turnover) a year | Change in Sharpe ratio (95% interval) |
|---|---|---|---|---|---|---|
| **Equal split** | 12.7% | 18.0% | 0.68 | 38.3% | 40% |  |
| [Minimum variance](docs/glossary.md#minimum-variance), plain | 10.6% | 13.3% | 0.72 | 34.3% | 177% | +0.04 (-0.31 to +0.39) |
| Minimum variance, [shrunk](docs/glossary.md#shrinkage) | 10.5% | 13.3% | 0.71 | 34.5% | 173% | +0.03 (-0.32 to +0.39) |
| [Risk parity](docs/glossary.md#risk-parity) | 12.4% | 16.7% | 0.70 | 36.6% | 43% | +0.02 (-0.03 to +0.08) |
| [Volatility target](docs/glossary.md#volatility-target) | 10.3% | 14.4% | 0.65 | 28.5% | 121% | -0.02 (-0.15 to +0.11) |
| [Momentum](docs/glossary.md#momentum) | 13.3% | 20.1% | 0.65 | 35.1% | 574% | -0.02 (-0.28 to +0.23) |

- The intervals are wide, so this doesn't prove that the rules are useless. It shows that 202
  months can't tell them from an equal split.
- Costs didn't decide it. With no costs at all, still no rule passes.
- The whole US market, weighted by company size, had a Sharpe ratio of 0.75 with no costs. That
  is higher than all six rows here.

![Each rule's lead over the equal split, in practice and in the test](reports/figures/leads.png)

[Every rule, cost level and year](docs/study_results.md).

## How I worked

1. The [plan](docs/study_plan.md) came first, built on these [papers](docs/papers.md). It is the first
   commit, before any code that scores a portfolio.
2. I scored 23 settings on 1975 to 2009 and kept the best one for each rule.
3. I tested the test. On 400 histories with no true winner, it named a false one in 0.5%.
   But its "loses" calls were wrong too often for the volatility target. I wrote down
   how I would read that before I saw any result.
4. I committed the settings and scored the test years once. The code refuses a second run.

Before the test I wrote three guesses. Minimum variance and the volatility target would cut
volatility, momentum would trade the most, and no rule would pass. All three came true.

## How it works

- At the last close of each month, a rule looks at past returns and decides what to hold. It
  trades one day later. In between, the amounts drift with prices.
- [rules.py](src/portfolio_optimization/rules.py) has the five rules. Three of them need a
  [covariance](docs/glossary.md#covariance), which [covariance.py](src/portfolio_optimization/covariance.py) estimates in two ways.
- [simulate.py](src/portfolio_optimization/simulate.py) walks through the days and charges the costs. There is an
  [example you can check by hand](docs/worked_example.md).
- [stats.py](src/portfolio_optimization/stats.py) has the [block bootstrap](docs/glossary.md#block-bootstrap). It widens the five
  intervals together, because the best of five can look good by luck.
- The tests change future prices and check that no past decision moves.

## What's weak

- About seventeen years is short. For minimum variance, even a true gain of 0.6 would often be missed.
- These are portfolios on paper. I haven't traded them, and nobody can buy these exact
  industries.
- The cost is my guess. It leaves out taxes, fund fees and the effect of big orders.
- The commit dates come from my own computer.

[The full list](docs/whats_weak.md).

## Docs

| Page | What it has |
|---|---|
| [Plan](docs/study_plan.md) | The rules and the test, committed first |
| [Results](docs/study_results.md) | Every rule, cost level, block length and year |
| [Worked example](docs/worked_example.md) | Two industries and four days, by hand |
| [Papers](docs/papers.md) | The papers behind the plan, and what each one gave it |
| [What's weak](docs/whats_weak.md) | Every limit, the biggest first |
| [Model card](MODEL_CARD.md) | What this is for, and what it isn't |
| [Claims](CLAIMS.md) | Where each number comes from |
| [Glossary](docs/glossary.md) | The terms in plain words |

The data code started in my [bank-var-backtest](https://github.com/Iliya-Valizadeh/bank-var-backtest),
which forecasts risk on the same industries.

## Repo map

<!-- repo-map:start -->
| Path | What it holds |
|---|---|
| `.github/` | CI: tests, docs checks and web links |
| `CLAIMS.md` | Every number in the docs, with its source file and command |
| `data/` | How to get the returns. They are not committed |
| `docs/` | Plan, results, example, papers, limits and glossary |
| `Makefile` | One command for each step |
| `reports/` | Practice scores, locked settings, test results and daily returns |
| `src/` | The package code |
| `tests/` | Checks for look-ahead, costs, weights and the statistics |
| `tools/` | Checks for claims, readability, writing style and links |
<!-- repo-map:end -->

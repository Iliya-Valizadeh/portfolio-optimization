# Results of the second study

The [plan](funds_plan.md) was committed and pushed before the code that scores these portfolios. The
settings were locked on 1996 to 2009. Then January 2010 to November 2026 was scored once.

## The answer

**The trend portfolio had 40% less risk than 60/40, and its worst fall was 14.8% against
21.6%. It also earned less, 5.3% a year against 9.3%.**

On the main measure, the data can't tell the two apart. The trend portfolio's [Sharpe ratio](glossary.md#sharpe-ratio) was
0.60 and that of 60/40 was 0.76. The change is -0.16, with a 95% interval from -0.55 to +0.23.

![What $1,000 became, and how far each portfolio fell below its own high](../reports/figures/funds_growth.png)

## All five rules

After a cost of 10 [basis points](glossary.md#basis-point) for each dollar traded, over 4,253 trading days. The ranges are 95%
intervals from the [block bootstrap](glossary.md#block-bootstrap), each for one number at a time.

| Rule | Return a year | [Volatility](glossary.md#volatility) | Sharpe ratio | Worst [drawdown](glossary.md#drawdown) | [Turnover](glossary.md#turnover) a year |
|---|---|---|---|---|---|
| 60/40 | 9.3% (5.1 to 13.6) | 10.4% (8.8 to 12.3) | 0.76 (0.36 to 1.21) | 21.6% (11.5 to 32.8) | 18% (16 to 21) |
| Equal split | 7.1% (3.0 to 11.1) | 9.8% (8.7 to 11.1) | 0.59 (0.19 to 1.02) | 20.4% (11.9 to 33.9) | 33% (31 to 36) |
| Equal risk | 5.8% (2.6 to 8.9) | 7.1% (6.3 to 8.0) | 0.61 (0.17 to 1.07) | 17.9% (9.4 to 25.7) | 73% (67 to 79) |
| Lowest risk | 6.2% (3.2 to 9.3) | 6.7% (5.9 to 7.6) | 0.71 (0.26 to 1.21) | 17.2% (8.9 to 24.5) | 120% (109 to 135) |
| Trend | 5.3% (2.6 to 7.9) | 6.3% (5.7 to 7.1) | 0.60 (0.19 to 1.02) | 14.8% (7.8 to 21.3) | 182% (158 to 207) |

| Rule | Change in volatility against 60/40 | Average return in the 10 worst months of 60/40 | $1,000 became |
|---|---|---|---|
| 60/40 |  | -5.2% | $4,513 |
| Equal split | -6% (-11 to 1) | -4.5% | $3,184 |
| Equal risk | -32% (-37 to -25) | -3.1% | $2,579 |
| Lowest risk | -36% (-40 to -30) | -2.6% | $2,759 |
| Trend | -40% (-45 to -33) | -2.4% | $2,377 |

## Each rule against 60/40

The trend portfolio has the main test to itself. The other three intervals are widened together,
because they are a second question with three tries.

| Rule | Change in Sharpe ratio | 95% interval | p | Verdict |
|---|---|---|---|---|
| Trend | -0.16 | -0.55 to +0.23 | 0.42 | Can't tell |
| Equal split | -0.17 | -0.48 to +0.14 | 0.35 | Can't tell |
| Equal risk | -0.15 | -0.57 to +0.26 | 0.62 | Can't tell |
| Lowest risk | -0.06 | -0.53 to +0.42 | 0.96 | Can't tell |

No rule beat 60/40, and none clearly lost to it.

## What the lower risk cost

There is a simpler way to have less risk: keep part of the money in cash. I added this yardstick
after the test, so it is not one of the rules.

With 60% of the money in 60/40 and the rest in cash, the risk is the same as in the trend portfolio. (Nobody
knows that share ahead of time.) That mix returned 6.3% a year, and the trend portfolio returned 5.3%. **So in these years the simple way was
better by about one point a year.** The gap says the same thing as the two Sharpe ratios.

The trend portfolio did help in 2022, when stocks and bonds fell together. It lost 2.1% and 60/40
lost 15.9%. It did worse in 2018, with a loss of 9.6% against 2.3%.

## Did the trend signal and the slow trading help?

These side tests take one part away. They can't win anything.

| The trend portfolio against | Change in Sharpe ratio | 95% interval |
|---|---|---|
| Itself without its signal | +0.023 | -0.26 to +0.31 |
| Itself, trading the whole way | +0.002 | -0.04 to +0.05 |

- The signal added almost nothing. Without it the Sharpe ratio is 0.58 and turnover is only 37% a year.
- Slow trading cut turnover from 251% to 182% and changed the Sharpe ratio very little.

So most of the lower risk comes from the mix of assets, the risk target and the cash.

## Costs

The change in Sharpe ratio against 60/40 at each cost. The trend portfolio trades more slowly when the
cost is higher. No interval leaves zero.

| Cost in basis points | Trend | Equal split | Equal risk | Lowest risk |
|---|---|---|---|---|
| 0 | -0.12 | -0.17 | -0.14 | -0.04 |
| 10 | -0.16 | -0.17 | -0.15 | -0.06 |
| 25 | -0.19 | -0.17 | -0.17 | -0.08 |
| 50 | -0.22 | -0.18 | -0.19 | -0.12 |

## Other block lengths and the two halves

With blocks of 21 days the main interval is -0.54 to +0.22. With 126 days it is -0.53 to +0.21.

| Sharpe ratio | 60/40 | Equal split | Equal risk | Lowest risk | Trend |
|---|---|---|---|---|---|
| 2010 to May 2018 | 1.06 | 0.68 | 0.98 | 1.23 | 0.86 |
| June 2018 to 2026 | 0.57 | 0.52 | 0.36 | 0.35 | 0.38 |

## Each year

Return after costs. 2026 runs to November.

| Year | 60/40 | Equal split | Equal risk | Lowest risk | Trend |
|---|---|---|---|---|---|
| 2010 | 11.9% | 15.7% | 13.9% | 11.4% | 6.9% |
| 2011 | 4.5% | 4.4% | 11.8% | 17.4% | 7.3% |
| 2012 | 11.1% | 10.8% | 7.5% | 6.0% | 6.1% |
| 2013 | 17.5% | 2.3% | 0.8% | 5.7% | 7.1% |
| 2014 | 10.5% | 2.2% | 3.6% | 5.9% | 5.7% |
| 2015 | 1.1% | -6.3% | -5.1% | -2.6% | 0.4% |
| 2016 | 8.2% | 9.1% | 7.2% | 7.1% | -0.4% |
| 2017 | 14.1% | 15.5% | 13.2% | 11.5% | 14.0% |
| 2018 | -2.3% | -6.7% | -3.2% | -2.4% | -9.6% |
| 2019 | 21.9% | 19.1% | 15.6% | 17.2% | 17.1% |
| 2020 | 14.6% | 12.4% | 5.8% | 6.4% | 3.4% |
| 2021 | 15.7% | 11.9% | 6.2% | 7.2% | 3.4% |
| 2022 | -15.9% | -9.2% | -11.6% | -10.5% | -2.1% |
| 2023 | 17.6% | 9.0% | 7.1% | 4.1% | 5.2% |
| 2024 | 15.0% | 7.4% | 6.4% | 6.2% | 6.9% |
| 2025 | 13.5% | 20.8% | 15.9% | 7.0% | 14.8% |
| 2026 | 5.0% | 7.3% | 6.9% | 10.7% | 6.0% |

## What they held on average

| Rule | US stocks | Foreign stocks | Government bonds | Gold and commodities | Cash |
|---|---|---|---|---|---|
| Equal split | 25% | 25% | 25% | 25% | 0% |
| Equal risk | 20% | 15% | 45% | 20% | 0% |
| Lowest risk | 34% | 2% | 43% | 21% | 0% |
| Trend | 23% | 12% | 23% | 13% | 29% |

Every month's weights of the trend portfolio are in [one file](../reports/funds/test_trend_weights.csv).

## Practice, 1996 to 2009

I tried 33 settings in all. These won, by Sharpe ratio after costs.

| Rule | Setting | Practice | Test |
|---|---|---|---|
| 60/40 | None | 0.29 | 0.76 |
| Equal split | None | 0.45 | 0.59 |
| Equal risk | Learn from 125 days | 0.69 | 0.61 |
| Lowest risk | Learn from 250 days | 0.56 | 0.71 |
| Trend | 12-month signal, 6% risk target, patience of 0.75 | 0.82 | 0.60 |

- The lead didn't last. In practice the trend portfolio led 60/40 by a wide margin. Practice included
  two long falls in stocks, from 2000 and from 2007. The test years had none that long.
- The winning risk target and patience sit at the edge of what I let the trend rule try. A lower
  target or faster trading might have scored even better in practice. I kept the plan's list.

## How good is the main test?

I checked it on 400 histories redrawn from the practice years, before the test.

- With no true gap, it called a winner or a loser in 4.25% of them. It should be 5%.
- It is weak. A true gain of 0.5 is found 48% of the time, and one of 0.6 in 67%.

So "can't tell" doesn't mean "no difference". It means these years are too few to know.

## What I guessed before

Less risk, a smaller worst fall, a lower return, "can't tell" on the main test, and a higher Sharpe
ratio for 60/40. All five came true.

## Can this be checked?

- `make verify` rebuilds every number here from the committed daily results.
- A separate rewrite of three rules gave the same practice scores to four decimals. It was a one-time
  check and isn't in the repo.
- The code refuses to score the test years again. The commit it ran on is in the results file.
- I don't publish Yahoo's prices. The file with the results has a hash of the ones I used.

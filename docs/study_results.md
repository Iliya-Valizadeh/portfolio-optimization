# Results

The [plan](study_plan.md) was committed before this. The test years were scored once, on
December 23, 2026. `make verify` rebuilds every test number on this page from the committed
daily results.

The lowest-risk mix cut [volatility](glossary.md#volatility) by 26% against the equal split. On the main
measure, return for each unit of risk, no rule clearly beat the equal split and none clearly lost.

## The main test

The number is the change in yearly [Sharpe ratio](glossary.md#sharpe-ratio) against the equal split, after 10
[basis points](glossary.md#basis-point) for each dollar traded. The five intervals are widened together, so the best of five gets no
free luck.

| Rule | Change in Sharpe ratio | 95% interval | p-value | Verdict |
|---|---|---|---|---|
| [Minimum variance](glossary.md#minimum-variance), plain | +0.040 | -0.31 to +0.39 | 0.996 | Can't tell |
| Minimum variance, shrunk | +0.033 | -0.32 to +0.39 | 0.998 | Can't tell |
| [Risk parity](glossary.md#risk-parity) | +0.023 | -0.03 to +0.08 | 0.656 | Can't tell |
| [Volatility target](glossary.md#volatility-target) | -0.024 | -0.15 to +0.11 | 0.976 | Can't tell |
| [Momentum](glossary.md#momentum) | -0.024 | -0.28 to +0.23 | 0.998 | Can't tell |

![Each rule's lead over the equal split, in practice and in the test](../reports/figures/leads.png)

Three rules came out a little ahead and two a little behind. Every interval includes zero. For
minimum variance it runs from -0.31 to +0.39, so a large gain and a large loss both still fit the data.
The one narrow interval is for risk parity. It holds almost the same portfolio as the
equal split, so there is little to gain or lose.

## Each rule, with its range

The ranges are 95% [block bootstrap](glossary.md#block-bootstrap) intervals for one rule at a time.
All numbers are after costs.

| Rule | Sharpe ratio | Return a year | Volatility | Change in volatility |
|---|---|---|---|---|
| Equal split | 0.68 (0.25 to 1.15) | 12.7% (4.5% to 20.8%) | 18.0% (15.2% to 21.4%) |  |
| Minimum variance, plain | 0.72 (0.32 to 1.17) | 10.6% (5.2% to 15.7%) | 13.3% (10.9% to 16.6%) | 25.9% lower (20.4% to 31.4%) |
| Minimum variance, shrunk | 0.71 (0.32 to 1.17) | 10.5% (5.1% to 15.6%) | 13.3% (10.9% to 16.6%) | 26.0% lower (20.5% to 31.5%) |
| Risk parity | 0.70 (0.27 to 1.17) | 12.4% (5.0% to 19.7%) | 16.7% (14.0% to 20.1%) | 7.0% lower (5.9% to 8.1%) |
| Volatility target | 0.65 (0.21 to 1.15) | 10.3% (3.4% to 17.4%) | 14.4% (13.1% to 16.1%) | 19.6% lower (11.5% to 26.3%) |
| Momentum | 0.65 (0.26 to 1.08) | 13.3% (5.0% to 22.3%) | 20.1% (17.6% to 22.9%) | 12.0% higher (4.0% to 22.0%) |

| Rule | Worst [drawdown](glossary.md#drawdown) | [Turnover](glossary.md#turnover) a year | Industries held | Biggest holding | $1,000 became |
|---|---|---|---|---|---|
| Equal split | 38.3% (19.7% to 56.9%) | 40% (38% to 43%) | 49 | 2% | $7,454 |
| Minimum variance, plain | 34.3% (13.3% to 44.7%) | 177% (153% to 204%) | 10 | 31% | $5,437 |
| Minimum variance, shrunk | 34.5% (13.0% to 45.4%) | 173% (148% to 200%) | 10 | 31% | $5,343 |
| Risk parity | 36.6% (18.2% to 53.1%) | 43% (40% to 47%) | 49 | 4% | $7,158 |
| Volatility target | 28.5% (17.2% to 49.2%) | 121% (99% to 144%) | 49 | 2% | $5,194 |
| Momentum | 35.1% (22.2% to 56.3%) | 574% (533% to 623%) | 10 | 10% | $8,188 |

- Minimum variance held about ten industries at a time, mostly food, beer, utilities and drug
  companies. Its [volatility](glossary.md#volatility) was about a quarter lower. That is the clearest result here,
  though this range is not widened for the five tries.
- It also earned about two points less a year. So it was a calmer portfolio and not a better one.
- The volatility target had the smallest [drawdown](glossary.md#drawdown). After the 2020 crash it was still
  partly in cash and missed much of the rebound. It made 2.3% that year, against 20.8%.
- Momentum traded 574% of its value a year. It ended with the most money, but with more
  risk, so its Sharpe ratio was lower.

![What $1,000 became under each rule](../reports/figures/growth.png)

## How steady was the lower risk?

I added this view after the test. It describes the same run and changes no setting.

![Risk in each year: the equal split and the lowest-risk mix](../reports/figures/risk_by_year.png)

- [Minimum variance](glossary.md#minimum-variance), plain and shrunk, had lower volatility than the equal split in
  17 of 17 years. So did [risk parity](glossary.md#risk-parity). The [volatility target](glossary.md#volatility-target) had it in 16.
- In the equal split's 10 worst months it lost 9.5% on average. Shrunk minimum variance lost 5.7%.
- Those months were picked because the equal split did badly, so any other rule looks a bit
  better in them.

## From practice to the test

| Rule | Setting that practice picked | Practice Sharpe ratio | Test Sharpe ratio |
|---|---|---|---|
| Equal split | None | 0.53 | 0.68 |
| Minimum variance, plain | Last 500 days | 0.62 | 0.72 |
| Minimum variance, shrunk | Last 500 days | 0.62 | 0.71 |
| Risk parity | Last 500 days | 0.55 | 0.70 |
| Volatility target | Last 21 days, aim for 15% a year | 0.56 | 0.65 |
| Momentum | Rank on 252 days, skip 0, hold 10 | 0.70 | 0.65 |

Practice liked momentum most, at 0.70 against 0.53. In the test it fell behind the equal split. I
picked its setting because it was the best of eight on those years, and part of that was luck.

## Costs

The change in Sharpe ratio at each cost, in basis points:

| Rule | No cost | 10 | 25 | 50 | Cost where the lead ends |
|---|---|---|---|---|---|
| Minimum variance, plain | +0.051 | +0.040 | +0.023 | -0.005 | 45.5 basis points |
| Minimum variance, shrunk | +0.044 | +0.033 | +0.017 | -0.011 | 40.4 basis points |
| Risk parity | +0.024 | +0.023 | +0.023 | +0.022 | None up to 500 |
| Volatility target | -0.018 | -0.024 | -0.033 | -0.049 | It had no lead |
| Momentum | +0.002 | -0.024 | -0.063 | -0.129 | 0.8 basis points |

Costs matter most for momentum, because it has the highest [turnover](glossary.md#turnover). At every cost level, all
five intervals still include zero.

## Other ways to cut it

Sharpe ratios in each half of the test, and without spring 2020 (late February to the end of April):

| Rule | 2010 to May 2018 | June 2018 to October 2026 | Without spring 2020 |
|---|---|---|---|
| Equal split | 0.83 | 0.56 | 0.81 |
| Minimum variance, plain | 1.13 | 0.42 | 0.89 |
| Minimum variance, shrunk | 1.15 | 0.39 | 0.89 |
| Risk parity | 0.88 | 0.55 | 0.83 |
| Volatility target | 0.85 | 0.47 | 0.79 |
| Momentum | 0.76 | 0.57 | 0.74 |

Minimum variance led in the first half and trailed in the second. Looking only at the first half
would have given a much happier story.

The interval for each rule with other block lengths:

| Rule | 21 days | 63 days (main) | 126 days |
|---|---|---|---|
| Minimum variance, plain | -0.32 to +0.40 | -0.31 to +0.39 | -0.30 to +0.38 |
| Minimum variance, shrunk | -0.33 to +0.40 | -0.32 to +0.39 | -0.31 to +0.38 |
| Risk parity | -0.03 to +0.08 | -0.03 to +0.08 | -0.03 to +0.07 |
| Volatility target | -0.18 to +0.13 | -0.15 to +0.11 | -0.15 to +0.10 |
| Momentum | -0.30 to +0.25 | -0.28 to +0.23 | -0.27 to +0.23 |

## Side tests

These two could not win. They are minimum variance with short selling allowed. After costs the
plain one was +0.03 against the equal split and the shrunk one +0.01. [Shrinkage](glossary.md#shrinkage) cut the trading
from 510% to 448% a year. It did not raise the Sharpe ratio. With no short selling, it changed almost
nothing. Jagannathan and Ma explain why: a ban on short selling already works like shrinkage.

The whole US market had a Sharpe ratio of 0.75, a return of 14.1% a year and a worst drawdown of
34.3%, with no costs. Cash made 1.4% a year.

## How far to trust the test

Before the test I ran the method on 400 histories redrawn from the practice years, where no rule
was truly better or worse.

| Rule | False winner | False loser | True gain found 80% of the time |
|---|---|---|---|
| Minimum variance, plain | 0.25% | 0.50% | More than 0.6 |
| Minimum variance, shrunk | 0.00% | 0.50% | More than 0.6 |
| Risk parity | 0.00% | 1.25% | 0.16 |
| Volatility target | 0.00% | 12.00% | 0.37 |
| Momentum | 0.25% | 0.50% | 0.54 |

- It almost never names a false winner. All five together had one in 0.5% of the histories.
- At least one interval was wrong in 14.2% of them. The plan promised about 5%. Almost all of it is the
  volatility target "losing" when it had not. On made-up normal days the same code was wrong in 6.5%.
- The last column shows how weak the test is. Every gain in practice was smaller than that. So
  "can't tell" was the likely answer from the start.

## Year by year

Return after costs:

| Year | Equal split | Minimum variance, plain | Minimum variance, shrunk | Risk parity | Volatility target | Momentum |
|---|---|---|---|---|---|---|
| 2010 | 20.7% | 14.1% | 13.8% | 19.3% | 15.9% | 20.0% |
| 2011 | -0.4% | 12.9% | 12.9% | 2.5% | 1.3% | -5.7% |
| 2012 | 17.3% | 9.7% | 10.2% | 16.6% | 15.1% | 19.2% |
| 2013 | 34.5% | 24.7% | 26.1% | 33.4% | 32.3% | 40.8% |
| 2014 | 7.5% | 20.8% | 20.9% | 9.2% | 7.1% | 10.4% |
| 2015 | -5.5% | -0.3% | -0.2% | -3.6% | -7.5% | 2.7% |
| 2016 | 18.8% | 12.2% | 12.2% | 16.8% | 14.3% | 7.5% |
| 2017 | 22.6% | 20.0% | 19.8% | 21.6% | 22.6% | 16.2% |
| 2018 | -10.9% | -9.8% | -8.9% | -10.3% | -9.0% | -9.0% |
| 2019 | 26.8% | 26.2% | 25.9% | 26.9% | 21.0% | 25.8% |
| 2020 | 20.8% | 9.2% | 7.1% | 21.3% | 2.3% | 32.4% |
| 2021 | 26.1% | 11.8% | 12.2% | 23.7% | 23.9% | 21.0% |
| 2022 | -12.5% | 1.0% | 0.3% | -11.5% | -10.7% | -4.7% |
| 2023 | 19.3% | -0.8% | -1.0% | 14.8% | 18.1% | 19.0% |
| 2024 | 15.1% | 11.6% | 11.5% | 14.5% | 14.4% | 8.8% |
| 2025 | 16.2% | 5.3% | 4.7% | 13.5% | 12.8% | 15.4% |
| 2026 (to October) | 10.9% | 16.3% | 15.5% | 11.8% | 10.2% | 16.6% |

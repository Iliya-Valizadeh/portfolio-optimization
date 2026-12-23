# Plan for the portfolio study

I committed this page before any code that scores a portfolio existed. The git history shows the
order. The results page is written later and links back here.

## The question

After trading costs, do optimized portfolios beat an equal split across 49 US industries?

An equal split needs no forecast. An optimizer needs one, and every forecast has errors.
DeMiguel, Garlappi and Uppal showed in 2009 that those errors can eat the whole gain. I test it
again on years that came after their paper.

## Data

The returns are Kenneth French's 49 industry portfolios, daily, with dividends. Inside each
industry the companies are weighted by size. The cash return is the one-month Treasury bill from
the same library. I use his monthly bill file, because the daily one is rounded to 0.01% a day. <!-- not-a-claim -->
That rounding can add up to more than 1% a year. <!-- not-a-claim -->

All 49 industries have a full history from January 1970, so none is added or dropped later.

## Years

- Practice is January 1975 to December 2009. Every setting is chosen on these years.
- The test is January 2010 to October 2026. It is scored once and never run again.

The papers behind these rules mostly use data from before 2010. So the test years are new for
the ideas as well as for my settings.

Two things I can't undo. I know roughly what markets did after 2010. I also used the same
industries and years in an earlier study, to forecast risk and not returns. No setting here comes
from either one.

## The rules

| Rule | What it holds | Settings practice can choose |
|---|---|---|
| Equal split | The same amount in all 49 industries | None |
| [Minimum variance](glossary.md#minimum-variance), plain | The mix with the lowest forecast risk, from the plain [covariance](glossary.md#covariance) | Learn from the last 250, 500 or 1,000 days | <!-- not-a-claim -->
| Minimum variance, shrunk | The same, after Ledoit and Wolf's [shrinkage](glossary.md#shrinkage) | The same three |
| [Risk parity](glossary.md#risk-parity) | A mix where each industry adds the same risk, from the shrunk covariance | The same three |
| [Volatility target](glossary.md#volatility-target) | The equal split, partly moved to cash when markets are rough | Learn from 21 or 63 days. Aim for 10%, 12% or 15% a year |
| [Momentum](glossary.md#momentum) | An equal amount in the industries that rose most | Rank on 126 or 252 days, skip the last 0 or 21 days, hold 10 or 16 industries | <!-- not-a-claim -->

No rule may borrow or sell short. Every rule is fully invested except the volatility target,
which can hold cash.

Momentum is the only rule that forecasts returns. It is my test of a simple trading signal.

## Trading

1. Each rule looks at prices up to the close of the last trading day of the month.
2. It trades at the close of the next trading day. That leaves a full day to act.
3. Between trades the amounts drift with prices.

The equal split trades on the same days, because it has to be reset too.

Each dollar bought or sold costs 10 [basis points](glossary.md#basis-point). That is my guess for
large US companies today. I also report 0, 25 and 50. The first purchase is charged as well.
Moving money in or out of Treasury bills is free.

## The one main measure

The main measure is the change in yearly [Sharpe ratio](glossary.md#sharpe-ratio) against the
equal split, after the 10 [basis point](glossary.md#basis-point) cost. The Sharpe ratio is the return above cash divided by
its [volatility](glossary.md#volatility), from daily returns.

The interval comes from the method of Ledoit and Wolf (2008). It is a
[block bootstrap](glossary.md#block-bootstrap) with blocks of 63 trading days, about three months,
so a crisis stays in one piece. There are 10,000 redraws. <!-- not-a-claim -->

Five rules get a try against the equal split. The best of five can look good by luck. So the
five intervals are widened together, using the largest miss in each redraw (Romano and Wolf).
The chance that even one of the five intervals is wrong is then about 5%. <!-- not-a-claim -->

- A rule beats the equal split if its whole interval is above zero.
- A rule loses to it if its whole interval is below zero.
- If the interval includes zero, I say that the data can't tell them apart.

## Choosing the settings

For each rule, practice picks the setting with the highest Sharpe ratio after the 10 basis point
cost. All 23 practice scores are published. The settings go into a file that is committed before
the test runs.

Before the test I also check the method itself on redrawn practice years. How often does it name
a winner when there is none? How big must a real gain be before it is found?

## Also reported, whatever it shows

- Return, volatility, worst [drawdown](glossary.md#drawdown) and [turnover](glossary.md#turnover)
  for every rule, with block bootstrap intervals
- The change in volatility against the equal split
- The cost level at which a rule's lead is gone
- Results at each cost, in two halves of the test, in each year and without spring 2020
- Blocks of 21 and 126 days instead of 63

Two side tests can't win. They are minimum variance with short selling, plain and shrunk. They
show what shrinkage does when no other limit helps. The whole US market, weighted by size and
with no costs, is shown for reference.

## What I expect

I wrote this before any result. Minimum variance and the volatility target will cut volatility.
Momentum will trade the most. No rule will pass the main test, because about 17 years is short <!-- not-a-claim -->
for telling two Sharpe ratios apart.

## If the equal split wins

Then that is the headline.

## Changes after the first commit

1. December 23, 2026, before any portfolio was scored on real data. The plan says that every
   industry has a full history. One value is missing: Software on March 11, 1971. My loader <!-- not-a-claim -->
   stopped on it. That day now gets the average of the other 48 industries. It is before the <!-- not-a-claim -->
   practice years, and only the first look-back windows can see it. Any other gap still stops the
   run. <!-- not-a-claim -->
2. December 23, 2026, after practice and before the test. I checked the method on 400 histories
   redrawn from the practice years, with no true gap between the rules. It named a false winner
   in 0.5% of them. But at least one of the five intervals was wrong in 14%, not 5%. Almost all
   of those were the volatility target "losing" when it had not. That rule earns its keep in rare
   crises, and a history without one makes it look worse than it is. On made-up normal days the
   same code was wrong in 6.5%, so I trust the code. I keep the planned method. If the
   volatility target "loses" in the test, I will print its 12% error rate beside it. <!-- not-a-claim -->
3. The same check shows how large a true gain must be before the test finds it 80% of the time.
   It is 0.16 for risk parity, 0.37 for the volatility target and 0.54 for momentum. For minimum
   variance it is above 0.6. Every gain in practice was smaller than that. So "can't tell" is the
   likely answer, and I know that before I run it. <!-- not-a-claim -->

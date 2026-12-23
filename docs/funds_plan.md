# Plan for the second study: stocks, bonds, gold and other countries

I committed and pushed this page before any code that scores these portfolios existed. GitHub
shows when it arrived. The results page is written later and links back here.

## The question

After trading costs, does a portfolio that follows trends and aims for steady risk beat the
plain 60/40 portfolio? That is 60% US stocks and 40% US bonds, and many people really hold it.

The [first study](study_plan.md) used stocks only. Nobody can buy its industries as they are. This
one uses funds that anyone can buy, from four classes that don't always move together.

## Data

Daily prices with dividends from Yahoo Finance. Fund fees are already inside the prices.

| Class | Test funds | Practice funds |
|---|---|---|
| US stocks, nine sectors | XLB, XLE, XLF, XLI, XLK, XLP, XLU, XLV, XLY | FSDPX, FSENX, FIDSX, FSDAX, FSPTX, FDFAX, FSUTX, FSPHX, FSCPX |
| Foreign stocks: Europe, Pacific, emerging markets | VGK, VPL, VWO | VEURX, VPACX, VEIEX |
| US government bonds, medium and long | IEF, TLT | VFITX, VUSTX |
| Gold and commodities | GLD, DBC | FSAGX |
| The 60/40 portfolio | SPY and AGG | VFINX and VBMFX |

- The test funds are [exchange-traded funds (ETFs)](glossary.md#exchange-traded-fund-etf). Most of them are too young for the practice
  years. So practice uses older mutual funds of the same kinds.
- There was no simple gold or commodity fund in 1996. FSAGX holds gold mining companies, which
  swing more than gold.
- DBC holds commodity futures. Its price includes the cost of rolling them and the interest on
  its cash.
- FSDAX holds aerospace and defense companies. It stands in for all industrial companies.
- I left out a fund of very short bonds. It is almost cash, and the two rules that look only at
  risk would put most of the money there.
- Cash earns the 13-week Treasury bill rate. <!-- not-a-claim -->

Before writing this page I checked the prices for gaps, missing payouts and matching dates. I
compared each test fund with a sister fund, but only the gap between the two. Practice starts in
1996 because Yahoo's bond fund payouts have errors in 1992 and 1993, and because the emerging
markets fund starts in 1994.

## Years

- Practice is January 1996 to December 2009. Every setting is chosen on these years.
- The test is January 2010 to November 2026. It is scored once and never run again.

I chose 2010 as the start because the first study starts there too. Starting in 2008 would
flatter any rule that sells in a crash.

This test is weaker proof than a live one. I know in general terms what markets did after 2010:
US stocks did very well, bonds fell in 2022 and gold rose lately. I tried to keep that out of
the rules, but I can't unlearn it. That is why the same rules also run live, on months that
nobody has seen.

## Trading

1. Each rule looks at prices up to the close of the second to last trading day of the month.
2. It trades at the last close of the month. So each result covers exactly one calendar month.
3. Between trades the amounts drift with prices.

The live portfolio works the same way. Each dollar bought or sold costs 10 [basis points](glossary.md#basis-point). I also
report 0, 25 and 50. The first purchase is charged as well. No rule may borrow or sell short.

## The rules

| Rule | What it holds | Settings practice can choose |
|---|---|---|
| 60/40 | 60% US stocks and 40% US bonds, reset each month | None |
| Equal split | A quarter in each class, split evenly inside it | None |
| Equal risk | Each class adds a quarter of the risk ([risk parity](glossary.md#risk-parity)) | Learn from the last 125 or 250 days |
| Lowest risk | The [minimum variance](glossary.md#minimum-variance) mix, with at most 25% in one fund | The same two |
| Trend | Described below | A signal, a risk target and a trading speed, 27 mixes in all | <!-- not-a-claim -->

All risk forecasts use the shrunk [covariance](glossary.md#covariance) from the first study. The 25% limit is there because
one bond fund would take most of the money without it.

### The trend rule, step by step

1. Start from the equal risk weights, learned from the last 250 days.
2. Give each fund a [trend signal](glossary.md#trend-signal) from 0 to 1. It is the share of look-back periods in which the fund
   beat cash. Practice picks the periods: 12 months alone, or 1, 3 and 12 months, or 3, 6 and 12. <!-- not-a-claim -->
3. Multiply the two. A fund with no upward trend gets nothing.
4. Scale the result up or down until its forecast risk is 6%, 8% or 10% a year. Stop earlier if <!-- not-a-claim -->
   all the money is used. No fund gets more than 25%. The rest stays in cash.
5. Trade only part of the way there. The part is smaller when trading costs more:
   `(sqrt(1 + 4k) - 1) / (2k)`, where `k` is the patience setting times the cost over 10 basis
   points. Practice picks a patience of 0.75, 2 or 6. At the main cost that means going two
   thirds, half or a third of the way. The first purchase goes the whole way.

Step 5 is the trading rate in Gârleanu and Pedersen (2013), with the future counted in full.
Their costs grow with the size of a trade and mine don't, so I borrow the idea and not the proof.

The trend signal is the part that tries to forecast returns. The rest only controls risk and cost.

## The one main measure

The main measure is the change in yearly [Sharpe ratio](glossary.md#sharpe-ratio), trend rule against 60/40, after the 10
[basis point](glossary.md#basis-point) cost. It has one 95% interval, from the same [block bootstrap](glossary.md#block-bootstrap) as the first study, with
blocks of 63 trading days and 10,000 redraws. <!-- not-a-claim -->

- The trend rule beats 60/40 if the whole interval is above zero.
- It loses if the whole interval is below zero.
- If the interval includes zero, I say that the data can't tell them apart.

The other three rules are compared with 60/40 too. They are not my proposal, so they are a second
question. Their three intervals are widened together.

## Choosing the settings

For each rule, practice picks the setting with the highest Sharpe ratio after the 10 basis point
cost. All practice scores are published. The settings are committed and pushed before the test.
Before the test I also check on redrawn practice years how often the main test is wrong, and how
big a gain it can find.

## Also reported, whatever it shows

- Return, [volatility](glossary.md#volatility), worst [drawdown](glossary.md#drawdown) and [turnover](glossary.md#turnover) for every rule, with intervals
- The average return of each rule in the ten worst months of 60/40
- Every cost level. The trend rule trades more slowly when the cost is higher
- Two halves, each year, and blocks of 21 and 126 days
- Two side tests that can't win. One is the trend rule without its signal, to see if the trend
  adds anything. The other always trades the whole way, to see if the slow trading helps

## The live portfolio

All five rules also run live, whatever the test shows. Each month's weights are published before
the month starts and scored after it ends. The trend rule and 60/40 are shown first. No rule and
no setting changes because of a live result. If one ever has to change, it gets a new name and a
new start.

## What I expect

I wrote this before any result. The trend rule will have less risk and a smaller worst drawdown
than 60/40, and it will earn less. The main test will say "can't tell". 60/40 may well have the
higher Sharpe ratio, because US stocks did so well in these years.

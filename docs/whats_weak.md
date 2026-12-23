# What's weak

The full list of limits, with the one that could change the result most at the top.

| Rank | Weakness | How much it could change the result | What was done |
|---|---|---|---|
| 1 | The test is short: 202 months. | Large. A true gain in [Sharpe ratio](glossary.md#sharpe-ratio) of 0.37 for the [volatility target](glossary.md#volatility-target) or 0.54 for [momentum](glossary.md#momentum) is found 80% of the time. For [minimum variance](glossary.md#minimum-variance) even 0.6 is often missed. | I measured this before the test and wrote it in the [plan](study_plan.md). "Can't tell" doesn't mean "equal". |
| 2 | Nothing outside my computer proves the order of the commits in the first study. Git dates can be set by hand. | None for the numbers. It matters for how far you trust that the plan came first. | The plan, the settings and the results are separate commits. In the second study I pushed each one to GitHub before the next step. |
| 3 | I knew roughly what markets did after 2010, and I used the same industries and years in an earlier study of risk. | Hard to measure. It could have shaped which rules I chose to test. | The rules come from papers that mostly use older data. No setting comes from the test years or from the other study. |
| 4 | These are portfolios on paper. Kenneth French's 49 industries can't be bought as they are. | Real funds have fees and hold slightly different companies. Fees would hurt every row in the table. | Said on the first page. I have not traded any of this. |
| 5 | The cost of 10 [basis points](glossary.md#basis-point) is my guess. It leaves out taxes and the effect of big orders on prices. | Small for the verdict. With costs of 0, 25 and 50 every interval still includes zero. For momentum the cost matters most. | All four levels are in the [results](study_results.md#costs). |
| 6 | The intervals for the volatility target miss too often on one side. With no true gap, it "lost" in 12% of the check's histories. | None here, because it did not lose or win. | Found before the test on redrawn practice years, and kept with a warning in the plan. |
| 7 | [Volatility](glossary.md#volatility) changes, returns and [drawdowns](glossary.md#drawdown) have intervals for one rule at a time. | With five tries, one of those ranges could be wrong by luck. The cut of about 26% for minimum variance is far from zero, so it would survive a wider range. | Only the main measure is corrected for five tries. The [results page](study_results.md) says so. |
| 8 | Five rules are not all rules. A better forecast of returns, more assets or a limit on trading could do better. | Unknown. | The plan fixed the five before any score. New ideas need new years. |
| 9 | Practice starts in 1975, when some small stocks traded late. Late prices make a daily series look smoother than it is. | Practice Sharpe ratios are likely a bit too high. The test years show no sign of it. | Blocks of three months keep nearby days together. The choice of settings compares rules on the same days. |
| 10 | The first study has only US stocks. | The answer could differ with other assets. | The second study adds bonds, gold and other countries. |
| 11 | French's library is revised now and then. | A new download could move the numbers a little. | The hash of each raw file is in `reports/test.json`, and `make verify` needs no download. | <!-- not-a-claim -->
| 12 | One industry value is missing, on March 11, 1971. I filled it with the average of the others. | None for the test. Only the first practice months can see it. | Written in the plan as a change before any score. | <!-- not-a-claim -->
| 13 | The two side tests with short selling pay no fee for borrowing stocks. | They would look worse with one. | They can't win, and the page says what they are for. | <!-- not-a-claim -->
| 14 | The yearly risk view was added after the test, when I knew the lower risk was the clear result. | Small. The cut in volatility was one of the three guesses written before the test. | The [results page](study_results.md#how-steady-was-the-lower-risk) says so. |

## The second study and the live portfolio

| Rank | Weakness | How much it could change the result | What was done |
|---|---|---|---|
| 1 | The test finds a true gain of 0.5 only about half the time. | Large. "Can't tell" was the likely answer from the start. | I measured it before the test. The live months add new data, but slowly. |
| 2 | I knew in general that US stocks did well after 2010 and that bonds fell in 2022. | Hard to measure. It could have shaped the choice of funds and rules. | The plan says so. The live portfolio is the answer to it. |
| 3 | 60/40 keeps 60% in US stocks. The other rules hold about a third or less in them on average, and US stocks beat every other class in these years. | Large. It explains part of the gap in return. | 60/40 was named in the plan because many people hold it. |
| 4 | The practice funds are not the test funds. Gold miners stand in for gold, and some funds had managers who picked stocks. | It could have led to the wrong settings. | The older funds were the only ones for those years. Only the settings come from them. |
| 5 | Some practice funds charged a fee to buy them, and I left it out. | Practice scores are too high for rules that trade a lot. | None. The test funds have no such fee. |
| 6 | The prices come from Yahoo, which has errors in old payouts. | Small in the test years. Each fund moved with a sister fund. | The code stops on gaps and on moves above 30% in a day. | <!-- not-a-claim -->
| 7 | The study decides one day and trades at the next day's close. A real order would not get exactly that price. | Small for big funds and small orders. | The cost of 10 basis points covers some of it. |
| 8 | The live job depends on GitHub and Yahoo being up in the last days of the month. | A month could be missed. | It tries several times. A missed month stays empty and the page says so. |

# What's weak

The full list of limits, with the one that could change the result most at the top.

| Rank | Weakness | How much it could change the result | What was done |
|---|---|---|---|
| 1 | The test is short: 202 months. | Large. A true gain in [Sharpe ratio](glossary.md#sharpe-ratio) of 0.37 for the [volatility target](glossary.md#volatility-target) or 0.54 for [momentum](glossary.md#momentum) is found 80% of the time. For [minimum variance](glossary.md#minimum-variance) even 0.6 is often missed. | I measured this before the test and wrote it in the [plan](study_plan.md). "Can't tell" doesn't mean "equal". |
| 2 | Nothing outside my computer proves the order of the commits. Git dates can be set by hand. | None for the numbers. It matters for how far you trust that the plan came first. | The plan, the settings and the results are separate commits, and `reports/test.json` names the commit it ran on. |
| 3 | I knew roughly what markets did after 2010, and I used the same industries and years in an earlier study of risk. | Hard to measure. It could have shaped which rules I chose to test. | The rules come from papers that mostly use older data. No setting comes from the test years or from the other study. |
| 4 | These are portfolios on paper. Kenneth French's 49 industries can't be bought as they are. | Real funds have fees and hold slightly different companies. Fees would hurt every row in the table. | Said on the first page. I have not traded any of this. |
| 5 | The cost of 10 [basis points](glossary.md#basis-point) is my guess. It leaves out taxes and the effect of big orders on prices. | Small for the verdict. With costs of 0, 25 and 50 every interval still includes zero. For momentum the cost matters most. | All four levels are in the [results](study_results.md#costs). |
| 6 | The intervals for the volatility target miss too often on one side. With no true gap, it "lost" in 12% of the check's histories. | None here, because it did not lose or win. | Found before the test on redrawn practice years, and kept with a warning in the plan. |
| 7 | [Volatility](glossary.md#volatility) changes, returns and [drawdowns](glossary.md#drawdown) have intervals for one rule at a time. | With five tries, one of those ranges could be wrong by luck. The cut of about 26% for minimum variance is far from zero, so it would survive a wider range. | Only the main measure is corrected for five tries. The [results page](study_results.md) says so. |
| 8 | Five rules are not all rules. A better forecast of returns, more assets or a limit on trading could do better. | Unknown. | The plan fixed the five before any score. New ideas need new years. |
| 9 | Practice starts in 1975, when some small stocks traded late. Late prices make a daily series look smoother than it is. | Practice Sharpe ratios are likely a bit too high. The test years show no sign of it. | Blocks of three months keep nearby days together. The choice of settings compares rules on the same days. |
| 10 | Only US stocks. | The answer could differ with bonds, other countries or single stocks. | Not tested. |
| 11 | French's library is revised now and then. | A new download could move the numbers a little. | The hash of each raw file is in `reports/test.json`, and `make verify` needs no download. | <!-- not-a-claim -->
| 12 | One industry value is missing, on March 11, 1971. I filled it with the average of the others. | None for the test. Only the first practice months can see it. | Written in the plan as a change before any score. | <!-- not-a-claim -->
| 13 | The two side tests with short selling pay no fee for borrowing stocks. | They would look worse with one. | They can't win, and the page says what they are for. | <!-- not-a-claim -->

# Papers

The papers behind the [plan](study_plan.md), how much of each was read for this study, and what the study
takes from it. "In full" means every page. Most of them are about
[minimum variance](glossary.md#minimum-variance), [covariance](glossary.md#covariance) and the
[Sharpe ratio](glossary.md#sharpe-ratio).

| Paper | How much was read | What the study takes from it |
|---|---|---|
| Ledoit and Wolf, [Honey, I Shrunk the Sample Covariance Matrix](http://www.ledoit.net/honey.pdf) (2004) | In full, the authors' 2003 version | The [shrinkage](glossary.md#shrinkage) formula in [covariance.py](../src/portfolio_optimization/covariance.py) |
| Ledoit and Wolf, [their paper on testing two Sharpe ratios](http://www.ledoit.net/jef_2008pdf.pdf) (2008) | In full | The main test: a [block bootstrap](glossary.md#block-bootstrap) of the change in [Sharpe ratio](glossary.md#sharpe-ratio), divided by its error in each redraw |
| Maillard, Roncalli and Teiletche, [On the Properties of Equally-Weighted Risk Contributions Portfolios](http://www.thierry-roncalli.com/download/erc.pdf) (2010) | The main text of the 2009 version, not the appendix | [Risk parity](glossary.md#risk-parity), and a small example that my code has to match |
| DeMiguel, Garlappi and Uppal, Optimal Versus Naive Diversification (2009) | Part of the authors' 2005 version: introduction, method, data, start of the results, simulations. The final paper only as a summary | The question itself, and the equal split as the one to beat |
| Romano and Wolf, Stepwise Multiple Testing as Formalized Data Snooping (2005) | The first three sections of the 2003 working paper | Widening all intervals together with the largest miss in each redraw |
| Cederburg, O'Doherty, Wang and Yan, On the Performance of Volatility-Managed Portfolios (2020) | The abstract and introduction | A reason to doubt the [volatility target](glossary.md#volatility-target). In their work it helped about as often as it hurt |
| Moskowitz and Grinblatt, Do Industries Explain [Momentum](glossary.md#momentum)? (1999) | A summary page only | Industry [momentum](glossary.md#momentum) as the one rule that forecasts returns |
| Jagannathan and Ma, Risk Reduction in Large Portfolios (2003) | The abstract only | A ban on short selling works like shrinkage. So I added two side tests that may sell short |
| Moreira and Muir, Volatility-Managed Portfolios (2017) | Only what the 2020 paper says about it | The idea behind the volatility target |

### For the second study

| Paper | How much was read | What the study takes from it |
|---|---|---|
| Moskowitz, Ooi and Pedersen, Time Series Momentum (2012) | The abstract, the introduction and the part that builds the signal | The [trend signal](glossary.md#trend-signal): compare a fund's own past return with cash |
| Hurst, Ooi and Pedersen, A Century of Evidence on Trend-Following Investing (2017) | The first pages: data and method | Averaging several look-back periods, and scaling to a risk target |
| Gârleanu and Pedersen, Dynamic Trading with Predictable Returns and Transaction Costs (2013) | The introduction and the second proposition | Trading only part of the way, and less when it costs more |
| Harvey and others, The Impact of Volatility Targeting (2018) | The first pages | A reason to expect that a risk target makes bad months milder |
| Faber, A Quantitative Approach to Tactical Asset Allocation (2013 update) | The first part | A simple trend rule on stocks, bonds and commodities that holds cash when there is no trend |

## How my result compares

- DeMiguel, Garlappi and Uppal found that no model was consistently better than the equal split.
  I found the same on later years.
- Maillard and his coauthors compared ten US sectors from 1973 to 2008 with no trading costs.
  Minimum variance had the best Sharpe ratio, then risk parity, then the equal split. My test
  years give the same order, but the gaps are too small to call. <!-- not-a-claim -->
- Ledoit and Wolf tested shrinkage on groups of 30 to 500 single stocks. My 49 industries are <!-- not-a-claim -->
  averages of many stocks, and I learn from 500 days. So there is less error to remove.
- Hurst and his coauthors found that following trends paid off over a century. They used 67 markets
  and could also bet on falling prices. My trend portfolio has 16 funds and never sells short, <!-- not-a-claim -->
  and its signal added almost nothing.

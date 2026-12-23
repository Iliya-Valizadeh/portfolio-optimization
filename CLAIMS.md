# Claims

Every number in this repo's Markdown files has a row here. Each row says where the number comes
from and which command makes or checks that file. `make check-docs` fails if a number in the docs has no row, or if a row does not
match its source.

Small whole numbers (0 to 10), years and dates are skipped. To skip one line by hand, add the
comment `<!-- not-a-claim -->` to it. Minus signs are left out of the values here.

`make verify` rebuilds the test numbers from the daily results in `reports/`. It does not run
the test again.

| Claim | Value | Source | Command |
|---|---|---|---|
| Industries | 49 | `src/portfolio_optimization/settings.py` | `make data` |
| Interval level | 95% | `src/portfolio_optimization/settings.py` | `make verify` |
| Days and months in the test | 4,233 days, 202 months | `reports/test.json` | `make verify` |
| Main cost in basis points | 10 | `reports/test.json#main_cost_bp` | `make verify` |
| Other costs in basis points | 0, 10, 25, 50 | `src/portfolio_optimization/settings.py` | `make verify` |
| Block lengths in days | 21, 63, 126 | `src/portfolio_optimization/settings.py` | `make verify` |
| Highest cost searched for a break-even | 500 | `src/portfolio_optimization/study.py` | `make verify` |
| Settings tried on the practice years | 23 | `reports/practice.json#settings_tried` | `make practice` |
| Equal split, practice [Sharpe ratio](docs/glossary.md#sharpe-ratio) | 0.53 | `reports/practice.json#rules.equal.best.sharpe` | `make practice` |
| [Minimum variance](docs/glossary.md#minimum-variance), plain, practice Sharpe ratio | 0.62 | `reports/practice.json#rules.minvar_plain.best.sharpe` | `make practice` |
| Minimum variance, plain, setting | 500 | `reports/locked_settings.json#minvar_plain` | `make practice` |
| Minimum variance, shrunk, practice Sharpe ratio | 0.62 | `reports/practice.json#rules.minvar_shrunk.best.sharpe` | `make practice` |
| Minimum variance, shrunk, setting | 500 | `reports/locked_settings.json#minvar_shrunk` | `make practice` |
| [Risk parity](docs/glossary.md#risk-parity), practice Sharpe ratio | 0.55 | `reports/practice.json#rules.risk_parity.best.sharpe` | `make practice` |
| Risk parity, setting | 500 | `reports/locked_settings.json#risk_parity` | `make practice` |
| [Volatility target](docs/glossary.md#volatility-target), practice Sharpe ratio | 0.56 | `reports/practice.json#rules.vol_target.best.sharpe` | `make practice` |
| Volatility target, setting | 21 days, 15 | `reports/locked_settings.json#vol_target` | `make practice` |
| [Momentum](docs/glossary.md#momentum), practice Sharpe ratio | 0.70 | `reports/practice.json#rules.momentum.best.sharpe` | `make practice` |
| Momentum, setting | 252, 0, 10 | `reports/locked_settings.json#momentum` | `make practice` |
| Equal split: return, volatility, Sharpe ratio, [drawdown](docs/glossary.md#drawdown), [turnover](docs/glossary.md#turnover), value of $1,000 | 12.7% (4.5% to 20.8%); 18.0% (15.2% to 21.4%); 0.68 (0.25 to 1.15); 38.3% (19.7% to 56.9%); 40% (38% to 43%); $7,454 | `reports/test.json#rules.equal` | `make verify` |
| Minimum variance, plain: return, volatility, Sharpe ratio, drawdown, turnover, value of $1,000 | 10.6% (5.2% to 15.7%); 13.3% (10.9% to 16.6%); 0.72 (0.32 to 1.17); 34.3% (13.3% to 44.7%); 177% (153% to 204%); $5,437 | `reports/test.json#rules.minvar_plain` | `make verify` |
| Minimum variance, plain: change in volatility | 25.9% (20.4% to 31.4%) | `reports/test.json#rules.minvar_plain` | `make verify` |
| Minimum variance, shrunk: return, volatility, Sharpe ratio, drawdown, turnover, value of $1,000 | 10.5% (5.1% to 15.6%); 13.3% (10.9% to 16.6%); 0.71 (0.32 to 1.17); 34.5% (13.0% to 45.4%); 173% (148% to 200%); $5,343 | `reports/test.json#rules.minvar_shrunk` | `make verify` |
| Minimum variance, shrunk: change in volatility | 26.0% (20.5% to 31.5%) | `reports/test.json#rules.minvar_shrunk` | `make verify` |
| Risk parity: return, volatility, Sharpe ratio, drawdown, turnover, value of $1,000 | 12.4% (5.0% to 19.7%); 16.7% (14.0% to 20.1%); 0.70 (0.27 to 1.17); 36.6% (18.2% to 53.1%); 43% (40% to 47%); $7,158 | `reports/test.json#rules.risk_parity` | `make verify` |
| Risk parity: change in volatility | 7.0% (5.9% to 8.1%) | `reports/test.json#rules.risk_parity` | `make verify` |
| Volatility target: return, volatility, Sharpe ratio, drawdown, turnover, value of $1,000 | 10.3% (3.4% to 17.4%); 14.4% (13.1% to 16.1%); 0.65 (0.21 to 1.15); 28.5% (17.2% to 49.2%); 121% (99% to 144%); $5,194 | `reports/test.json#rules.vol_target` | `make verify` |
| Volatility target: change in volatility | 19.6% (11.5% to 26.3%) | `reports/test.json#rules.vol_target` | `make verify` |
| Momentum: return, volatility, Sharpe ratio, drawdown, turnover, value of $1,000 | 13.3% (5.0% to 22.3%); 20.1% (17.6% to 22.9%); 0.65 (0.26 to 1.08); 35.1% (22.2% to 56.3%); 574% (533% to 623%); $8,188 | `reports/test.json#rules.momentum` | `make verify` |
| Momentum: change in volatility | 12.0% (4.0% to 22.0%) | `reports/test.json#rules.momentum` | `make verify` |
| Minimum variance, shrunk: change in volatility, rounded | 26% | `reports/test.json#rules.minvar_shrunk.volatility_change_pct` | `make verify` |
| Minimum variance, plain: change in Sharpe ratio, interval, p | 0.040, 0.04 (0.31 to 0.39), 0.996 | `reports/test.json#main_test.minvar_plain` | `make verify` |
| Minimum variance, plain: change at each cost | 0.051, 0.040, 0.023, 0.005 | `reports/test.json#other_costs` | `make verify` |
| Minimum variance, plain: interval with 21-day and 126-day blocks | 0.32, 0.40, 0.30, 0.38 | `reports/test.json#other_blocks` | `make verify` |
| Minimum variance, plain: cost where the lead ends | 45.5 | `reports/test.json#rules.minvar_plain.break_even_cost_bp` | `make verify` |
| Minimum variance, plain: false winner, false loser in the method check | 0.25%, 0.50% | `reports/method_check.json` | `make method` |
| Minimum variance, shrunk: change in Sharpe ratio, interval, p | 0.033, 0.03 (0.32 to 0.39), 0.998 | `reports/test.json#main_test.minvar_shrunk` | `make verify` |
| Minimum variance, shrunk: change at each cost | 0.044, 0.033, 0.017, 0.011 | `reports/test.json#other_costs` | `make verify` |
| Minimum variance, shrunk: interval with 21-day and 126-day blocks | 0.33, 0.40, 0.31, 0.38 | `reports/test.json#other_blocks` | `make verify` |
| Minimum variance, shrunk: cost where the lead ends | 40.4 | `reports/test.json#rules.minvar_shrunk.break_even_cost_bp` | `make verify` |
| Minimum variance, shrunk: false winner, false loser in the method check | 0.00%, 0.50% | `reports/method_check.json` | `make method` |
| Risk parity: change in Sharpe ratio, interval, p | 0.023, 0.02 (0.03 to 0.08), 0.656 | `reports/test.json#main_test.risk_parity` | `make verify` |
| Risk parity: change at each cost | 0.024, 0.023, 0.023, 0.022 | `reports/test.json#other_costs` | `make verify` |
| Risk parity: interval with 21-day and 126-day blocks | 0.03, 0.08, 0.03, 0.07 | `reports/test.json#other_blocks` | `make verify` |
| Risk parity: false winner, false loser in the method check | 0.00%, 1.25% | `reports/method_check.json` | `make method` |
| Risk parity: true gain found 80% of the time | 0.16 | `reports/method_check.json#gain_found_80_pct_of_the_time.risk_parity` | `make method` |
| Volatility target: change in Sharpe ratio, interval, p | 0.024, 0.02 (0.15 to 0.11), 0.976 | `reports/test.json#main_test.vol_target` | `make verify` |
| Volatility target: change at each cost | 0.018, 0.024, 0.033, 0.049 | `reports/test.json#other_costs` | `make verify` |
| Volatility target: interval with 21-day and 126-day blocks | 0.18, 0.13, 0.15, 0.10 | `reports/test.json#other_blocks` | `make verify` |
| Volatility target: false winner, false loser in the method check | 0.00%, 12.00% | `reports/method_check.json` | `make method` |
| Volatility target: true gain found 80% of the time | 0.37 | `reports/method_check.json#gain_found_80_pct_of_the_time.vol_target` | `make method` |
| Momentum: change in Sharpe ratio, interval, p | 0.024, 0.02 (0.28 to 0.23), 0.998 | `reports/test.json#main_test.momentum` | `make verify` |
| Momentum: change at each cost | 0.002, 0.024, 0.063, 0.129 | `reports/test.json#other_costs` | `make verify` |
| Momentum: interval with 21-day and 126-day blocks | 0.30, 0.25, 0.27, 0.23 | `reports/test.json#other_blocks` | `make verify` |
| Momentum: cost where the lead ends | 0.8 | `reports/test.json#rules.momentum.break_even_cost_bp` | `make verify` |
| Momentum: false winner, false loser in the method check | 0.25%, 0.50% | `reports/method_check.json` | `make method` |
| Momentum: true gain found 80% of the time | 0.54 | `reports/method_check.json#gain_found_80_pct_of_the_time.momentum` | `make method` |
| Largest true gain tried in the method check, and the share that counts as found | 0.6, 80% | `src/portfolio_optimization/study.py` | `make method` |
| Equal split: industries held and biggest holding | 49, 2% | `reports/test.json#holdings.equal` | `make test-years` |
| Minimum variance, plain: industries held and biggest holding | 10, 31% | `reports/test.json#holdings.minvar_plain` | `make test-years` |
| Minimum variance, shrunk: industries held and biggest holding | 10, 31% | `reports/test.json#holdings.minvar_shrunk` | `make test-years` |
| Risk parity: industries held and biggest holding | 49, 4% | `reports/test.json#holdings.risk_parity` | `make test-years` |
| Volatility target: industries held and biggest holding | 49, 2% | `reports/test.json#holdings.vol_target` | `make test-years` |
| Momentum: industries held and biggest holding | 10, 10% | `reports/test.json#holdings.momentum` | `make test-years` |
| Sharpe ratios, 2010 to May 2018, equal split first | 0.83, 1.13, 1.15, 0.88, 0.85, 0.76 | `reports/test.json#halves_sharpe.2010 to May 2018` | `make verify` |
| Sharpe ratios, June 2018 to 2026, equal split first | 0.56, 0.42, 0.39, 0.55, 0.47, 0.57 | `reports/test.json#halves_sharpe.June 2018 to 2026` | `make verify` |
| Sharpe ratios without spring 2020, equal split first | 0.81, 0.89, 0.89, 0.83, 0.79, 0.74 | `reports/test.json#without_spring_2020_sharpe` | `make verify` |
| Side tests: change in Sharpe ratio | 0.03, 0.01 | `reports/test.json#side_tests_change_in_sharpe` | `make verify` |
| Side test, plain: turnover | 510% | `reports/test.json#rules.short_plain.turnover_pct` | `make verify` |
| Side test, shrunk: turnover | 448% | `reports/test.json#rules.short_shrunk.turnover_pct` | `make verify` |
| US market: Sharpe ratio, return, drawdown | 0.75, 14.1%, 34.3% | `reports/test.json#market` | `make verify` |
| Cash return a year | 1.4% | `reports/test.json#cash_yearly_return_pct` | `make verify` |
| Method check: histories, any wrong interval, any false winner, wrong on normal days | 400, 14.2%, 0.5%, 6.5% | `reports/method_check.json` | `make method` |
| Method check, any wrong interval, rounded | 14% | `reports/method_check.json#any_interval_wrong_pct` | `make method` |
| Return in 2010, equal split first | 20.7%, 14.1%, 13.8%, 19.3%, 15.9%, 20.0% | `reports/test.json#yearly_return_by_year_pct.2010` | `make verify` |
| Return in 2011, equal split first | 0.4%, 12.9%, 12.9%, 2.5%, 1.3%, 5.7% | `reports/test.json#yearly_return_by_year_pct.2011` | `make verify` |
| Return in 2012, equal split first | 17.3%, 9.7%, 10.2%, 16.6%, 15.1%, 19.2% | `reports/test.json#yearly_return_by_year_pct.2012` | `make verify` |
| Return in 2013, equal split first | 34.5%, 24.7%, 26.1%, 33.4%, 32.3%, 40.8% | `reports/test.json#yearly_return_by_year_pct.2013` | `make verify` |
| Return in 2014, equal split first | 7.5%, 20.8%, 20.9%, 9.2%, 7.1%, 10.4% | `reports/test.json#yearly_return_by_year_pct.2014` | `make verify` |
| Return in 2015, equal split first | 5.5%, 0.3%, 0.2%, 3.6%, 7.5%, 2.7% | `reports/test.json#yearly_return_by_year_pct.2015` | `make verify` |
| Return in 2016, equal split first | 18.8%, 12.2%, 12.2%, 16.8%, 14.3%, 7.5% | `reports/test.json#yearly_return_by_year_pct.2016` | `make verify` |
| Return in 2017, equal split first | 22.6%, 20.0%, 19.8%, 21.6%, 22.6%, 16.2% | `reports/test.json#yearly_return_by_year_pct.2017` | `make verify` |
| Return in 2018, equal split first | 10.9%, 9.8%, 8.9%, 10.3%, 9.0%, 9.0% | `reports/test.json#yearly_return_by_year_pct.2018` | `make verify` |
| Return in 2019, equal split first | 26.8%, 26.2%, 25.9%, 26.9%, 21.0%, 25.8% | `reports/test.json#yearly_return_by_year_pct.2019` | `make verify` |
| Return in 2020, equal split first | 20.8%, 9.2%, 7.1%, 21.3%, 2.3%, 32.4% | `reports/test.json#yearly_return_by_year_pct.2020` | `make verify` |
| Return in 2021, equal split first | 26.1%, 11.8%, 12.2%, 23.7%, 23.9%, 21.0% | `reports/test.json#yearly_return_by_year_pct.2021` | `make verify` |
| Return in 2022, equal split first | 12.5%, 1.0%, 0.3%, 11.5%, 10.7%, 4.7% | `reports/test.json#yearly_return_by_year_pct.2022` | `make verify` |
| Return in 2023, equal split first | 19.3%, 0.8%, 1.0%, 14.8%, 18.1%, 19.0% | `reports/test.json#yearly_return_by_year_pct.2023` | `make verify` |
| Return in 2024, equal split first | 15.1%, 11.6%, 11.5%, 14.5%, 14.4%, 8.8% | `reports/test.json#yearly_return_by_year_pct.2024` | `make verify` |
| Return in 2025, equal split first | 16.2%, 5.3%, 4.7%, 13.5%, 12.8%, 15.4% | `reports/test.json#yearly_return_by_year_pct.2025` | `make verify` |
| Return in 2026, equal split first | 10.9%, 16.3%, 15.5%, 11.8%, 10.2%, 16.6% | `reports/test.json#yearly_return_by_year_pct.2026` | `make verify` |
| Worked example | $990, $989.01, $1,018.6803 | `tests/test_simulate.py` | `make test` |
| Worked example, starting value and cost | $1,000 | `tests/test_simulate.py` | `make test` |
| Years with lower volatility than the equal split: minimum variance and risk parity | 17 of 17 | `reports/risk_by_year.json#calmer_years` | `make verify` |
| Years with lower volatility than the equal split: volatility target | 16 | `reports/risk_by_year.json#calmer_years.vol_target` | `make verify` |
| Average return in the equal split's 10 worst months: equal split, shrunk minimum variance | 9.5%, 5.7% | `reports/risk_by_year.json#average_return_in_worst_months_pct` | `make verify` |
| Second study, look-back days for risk | 125, 250 | `src/portfolio_optimization/fund_settings.py` | `make funds-practice` |
| Second study: days and months in the test | 4,253 days, 203 months | `reports/funds/test.json` | `make verify` |
| Funds, 60/40: return, volatility, Sharpe ratio, drawdown, turnover | 9.3% (5.1 to 13.6); 10.4% (8.8 to 12.3); 0.76 (0.36 to 1.21); 21.6% (11.5 to 32.8); 18% (16 to 21) | `reports/funds/test.json#rules.mix` | `make verify` |
| Funds, Equal split: return, volatility, Sharpe ratio, drawdown, turnover | 7.1% (3.0 to 11.1); 9.8% (8.7 to 11.1); 0.59 (0.19 to 1.02); 20.4% (11.9 to 33.9); 33% (31 to 36) | `reports/funds/test.json#rules.equal` | `make verify` |
| Funds, Equal risk: return, volatility, Sharpe ratio, drawdown, turnover | 5.8% (2.6 to 8.9); 7.1% (6.3 to 8.0); 0.61 (0.17 to 1.07); 17.9% (9.4 to 25.7); 73% (67 to 79) | `reports/funds/test.json#rules.equal_risk` | `make verify` |
| Funds, Lowest risk: return, volatility, Sharpe ratio, drawdown, turnover | 6.2% (3.2 to 9.3); 6.7% (5.9 to 7.6); 0.71 (0.26 to 1.21); 17.2% (8.9 to 24.5); 120% (109 to 135) | `reports/funds/test.json#rules.lowest_risk` | `make verify` |
| Funds, Trend: return, volatility, Sharpe ratio, drawdown, turnover | 5.3% (2.6 to 7.9); 6.3% (5.7 to 7.1); 0.60 (0.19 to 1.02); 14.8% (7.8 to 21.3); 182% (158 to 207) | `reports/funds/test.json#rules.trend` | `make verify` |
| Funds, 60/40: worst months, value of $1,000 | 5.2%, $4,513 | `reports/funds/test.json#rules.mix` | `make verify` |
| Funds, Equal split: change in volatility, worst months, value of $1,000 | 6% (11 to 1), 4.5%, $3,184 | `reports/funds/test.json#rules.equal` | `make verify` |
| Funds, Equal risk: change in volatility, worst months, value of $1,000 | 32% (37 to 25), 3.1%, $2,579 | `reports/funds/test.json#rules.equal_risk` | `make verify` |
| Funds, Lowest risk: change in volatility, worst months, value of $1,000 | 36% (40 to 30), 2.6%, $2,759 | `reports/funds/test.json#rules.lowest_risk` | `make verify` |
| Funds, Trend: change in volatility, worst months, value of $1,000 | 40% (45 to 33), 2.4%, $2,377 | `reports/funds/test.json#rules.trend` | `make verify` |
| Funds, Trend: change in Sharpe ratio, interval, p | 0.16 (0.55 to 0.23), 0.42 | `reports/funds/test.json#main_test.trend` | `make verify` |
| Funds, Equal split: change in Sharpe ratio, interval, p | 0.17 (0.48 to 0.14), 0.35 | `reports/funds/test.json#other_rules.equal` | `make verify` |
| Funds, Equal risk: change in Sharpe ratio, interval, p | 0.15 (0.57 to 0.26), 0.62 | `reports/funds/test.json#other_rules.equal_risk` | `make verify` |
| Funds, Lowest risk: change in Sharpe ratio, interval, p | 0.06 (0.53 to 0.42), 0.96 | `reports/funds/test.json#other_rules.lowest_risk` | `make verify` |
| Second study: 60/40 with cash at the same risk | 60%, 6.3%, 5.3% | `reports/funds/same_risk.json` | `make verify` |
| Side test, Trend without its signal: change in Sharpe ratio, interval | 0.023, 0.02 (0.26 to 0.31) | `reports/funds/test.json#side_tests.trend_no_signal` | `make verify` |
| Side test, Trend without its signal: Sharpe ratio, turnover, drawdown | 0.58, 37%, 15.8% | `reports/funds/test.json#rules.trend_no_signal` | `make verify` |
| Side test, Trend, trading the whole way: change in Sharpe ratio, interval | 0.002, 0.00 (0.04 to 0.05) | `reports/funds/test.json#side_tests.trend_all_at_once` | `make verify` |
| Side test, Trend, trading the whole way: Sharpe ratio, turnover, drawdown | 0.60, 251%, 15.3% | `reports/funds/test.json#rules.trend_all_at_once` | `make verify` |
| Funds: change in Sharpe ratio at a cost of 0, trend | 0.12 | `reports/funds/test.json#main_test_at_other_costs.0.trend.change_in_sharpe` | `make verify` |
| Funds: change in Sharpe ratio at a cost of 0, the other three | 0.17, 0.14, 0.04 | `reports/funds/test.json#other_rules_at_other_costs.0` | `make verify` |
| Funds: change in Sharpe ratio at a cost of 10, trend | 0.16 | `reports/funds/test.json#main_test_at_other_costs.10.trend.change_in_sharpe` | `make verify` |
| Funds: change in Sharpe ratio at a cost of 10, the other three | 0.17, 0.15, 0.06 | `reports/funds/test.json#other_rules_at_other_costs.10` | `make verify` |
| Funds: change in Sharpe ratio at a cost of 25, trend | 0.19 | `reports/funds/test.json#main_test_at_other_costs.25.trend.change_in_sharpe` | `make verify` |
| Funds: change in Sharpe ratio at a cost of 25, the other three | 0.17, 0.17, 0.08 | `reports/funds/test.json#other_rules_at_other_costs.25` | `make verify` |
| Funds: change in Sharpe ratio at a cost of 50, trend | 0.22 | `reports/funds/test.json#main_test_at_other_costs.50.trend.change_in_sharpe` | `make verify` |
| Funds: change in Sharpe ratio at a cost of 50, the other three | 0.18, 0.19, 0.12 | `reports/funds/test.json#other_rules_at_other_costs.50` | `make verify` |
| Funds: main interval with 21-day and 126-day blocks | 0.54, 0.22, 0.53, 0.21 | `reports/funds/test.json#main_test_with_other_blocks` | `make verify` |
| Funds: Sharpe ratios, 2010 to May 2018, 60/40 first | 1.06, 0.68, 0.98, 1.23, 0.86 | `reports/funds/test.json#halves_sharpe.2010 to May 2018` | `make verify` |
| Funds: Sharpe ratios, June 2018 to 2026, 60/40 first | 0.57, 0.52, 0.36, 0.35, 0.38 | `reports/funds/test.json#halves_sharpe.June 2018 to 2026` | `make verify` |
| Funds: return in 2010, 60/40 first | 11.9%, 15.7%, 13.9%, 11.4%, 6.9% | `reports/funds/test.json#yearly_return_by_year_pct.2010` | `make verify` |
| Funds: return in 2011, 60/40 first | 4.5%, 4.4%, 11.8%, 17.4%, 7.3% | `reports/funds/test.json#yearly_return_by_year_pct.2011` | `make verify` |
| Funds: return in 2012, 60/40 first | 11.1%, 10.8%, 7.5%, 6.0%, 6.1% | `reports/funds/test.json#yearly_return_by_year_pct.2012` | `make verify` |
| Funds: return in 2013, 60/40 first | 17.5%, 2.3%, 0.8%, 5.7%, 7.1% | `reports/funds/test.json#yearly_return_by_year_pct.2013` | `make verify` |
| Funds: return in 2014, 60/40 first | 10.5%, 2.2%, 3.6%, 5.9%, 5.7% | `reports/funds/test.json#yearly_return_by_year_pct.2014` | `make verify` |
| Funds: return in 2015, 60/40 first | 1.1%, 6.3%, 5.1%, 2.6%, 0.4% | `reports/funds/test.json#yearly_return_by_year_pct.2015` | `make verify` |
| Funds: return in 2016, 60/40 first | 8.2%, 9.1%, 7.2%, 7.1%, 0.4% | `reports/funds/test.json#yearly_return_by_year_pct.2016` | `make verify` |
| Funds: return in 2017, 60/40 first | 14.1%, 15.5%, 13.2%, 11.5%, 14.0% | `reports/funds/test.json#yearly_return_by_year_pct.2017` | `make verify` |
| Funds: return in 2018, 60/40 first | 2.3%, 6.7%, 3.2%, 2.4%, 9.6% | `reports/funds/test.json#yearly_return_by_year_pct.2018` | `make verify` |
| Funds: return in 2019, 60/40 first | 21.9%, 19.1%, 15.6%, 17.2%, 17.1% | `reports/funds/test.json#yearly_return_by_year_pct.2019` | `make verify` |
| Funds: return in 2020, 60/40 first | 14.6%, 12.4%, 5.8%, 6.4%, 3.4% | `reports/funds/test.json#yearly_return_by_year_pct.2020` | `make verify` |
| Funds: return in 2021, 60/40 first | 15.7%, 11.9%, 6.2%, 7.2%, 3.4% | `reports/funds/test.json#yearly_return_by_year_pct.2021` | `make verify` |
| Funds: return in 2022, 60/40 first | 15.9%, 9.2%, 11.6%, 10.5%, 2.1% | `reports/funds/test.json#yearly_return_by_year_pct.2022` | `make verify` |
| Funds: return in 2023, 60/40 first | 17.6%, 9.0%, 7.1%, 4.1%, 5.2% | `reports/funds/test.json#yearly_return_by_year_pct.2023` | `make verify` |
| Funds: return in 2024, 60/40 first | 15.0%, 7.4%, 6.4%, 6.2%, 6.9% | `reports/funds/test.json#yearly_return_by_year_pct.2024` | `make verify` |
| Funds: return in 2025, 60/40 first | 13.5%, 20.8%, 15.9%, 7.0%, 14.8% | `reports/funds/test.json#yearly_return_by_year_pct.2025` | `make verify` |
| Funds: return in 2026, 60/40 first | 5.0%, 7.3%, 6.9%, 10.7%, 6.0% | `reports/funds/test.json#yearly_return_by_year_pct.2026` | `make verify` |
| Funds, Equal split: average holdings | 25%, 25%, 25%, 25%, 0% | `reports/funds/test.json#average_holdings_pct.equal` | `make funds-test` |
| Funds, Equal risk: average holdings | 20%, 15%, 45%, 20%, 0% | `reports/funds/test.json#average_holdings_pct.equal_risk` | `make funds-test` |
| Funds, Lowest risk: average holdings | 34%, 2%, 43%, 21%, 0% | `reports/funds/test.json#average_holdings_pct.lowest_risk` | `make funds-test` |
| Funds, Trend: average holdings | 23%, 12%, 23%, 13%, 29% | `reports/funds/test.json#average_holdings_pct.trend` | `make funds-test` |
| Second study: settings tried on the practice years | 33 | `reports/funds/practice.json#settings_tried` | `make funds-practice` |
| Funds, 60/40: practice Sharpe ratio | 0.29 | `reports/funds/practice.json#rules.mix.best.sharpe` | `make funds-practice` |
| Funds, Equal split: practice Sharpe ratio | 0.45 | `reports/funds/practice.json#rules.equal.best.sharpe` | `make funds-practice` |
| Funds, Equal risk: practice Sharpe ratio | 0.69 | `reports/funds/practice.json#rules.equal_risk.best.sharpe` | `make funds-practice` |
| Funds, Lowest risk: practice Sharpe ratio | 0.56 | `reports/funds/practice.json#rules.lowest_risk.best.sharpe` | `make funds-practice` |
| Funds, Trend: practice Sharpe ratio | 0.82 | `reports/funds/practice.json#rules.trend.best.sharpe` | `make funds-practice` |
| Trend settings: signal months, risk target, patience, and the choices | 12, 6, 0.75, 8, 10, 2, 3 | `docs/funds_plan.md` | `make funds-practice` |
| Second study, method check: histories, wrong intervals | 400, 4.25% | `reports/funds/method_check.json` | `make funds-method` |
| Second study, method check: true gains of 0.5 and 0.6 found | 48%, 67% | `reports/funds/method_check.json` | `make funds-method` |
| Second study, method check: the true gains in that line | 0.5, 0.6 | `src/portfolio_optimization/study.py` | `make funds-method` |
| Second study: funds in the test, and funds in both sets of years | 16, 35 | `tests/test_fund_data.py` | `make test` |
| Largest daily price move that the fund code accepts | 30% | `src/portfolio_optimization/fund_data.py` | `make funds-data` |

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

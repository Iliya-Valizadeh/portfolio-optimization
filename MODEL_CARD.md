# Model card: portfolio-optimization

Short form of the model card from Mitchell et al., "Model Cards for Model Reporting"
(https://arxiv.org/abs/1810.03993). Every number here needs a row in [CLAIMS.md](CLAIMS.md).

## Model details

Five rules that split money across 49 US industries, and the equal split they are compared with.
The rules are [minimum variance](docs/glossary.md#minimum-variance) with a plain and with a shrunk
[covariance](docs/glossary.md#covariance), [risk parity](docs/glossary.md#risk-parity), a
[volatility target](docs/glossary.md#volatility-target) and [momentum](docs/glossary.md#momentum).
A second set of five rules splits money across 16 funds of stocks, bonds, gold and commodities. The
main one follows trends and aims for a steady risk. It also runs live on paper.
Built by Iliya Valizadeh. Version 0.1.0. MIT license.

## Intended use

A worked example of how to test portfolio rules fairly. It is not investment advice, and no money
was traded with it.

## Factors

Results differ by period. Minimum variance led in the first half of the test and trailed in the
second. They also differ by trading cost, most of all for momentum.

## Metrics

The change in yearly [Sharpe ratio](docs/glossary.md#sharpe-ratio) after costs is the main one.
[Volatility](docs/glossary.md#volatility), worst [drawdown](docs/glossary.md#drawdown) and
[turnover](docs/glossary.md#turnover) are reported next to it. Intervals come from a
[block bootstrap](docs/glossary.md#block-bootstrap). See the [plan](docs/study_plan.md).

## Evaluation data

Daily returns of Kenneth French's 49 industry portfolios from January 2010 to October 2026. They
were scored once. The second study uses daily fund prices with dividends from January 2010 to
November 2026, also scored once.

## Training data

The settings were chosen on January 1975 to December 2009, and on 1996 to 2009 in the second study. Each monthly decision uses only the
days before it.

## Results

The lowest-risk mix cut volatility by 26%. On the main measure no rule clearly beat the equal
split, and none clearly lost to it. In the second study the trend portfolio had 40% less risk than
60/40 and a lower return, and the main measure can't tell them apart. See the
[README](README.md#result), the [first results](docs/study_results.md) and the [second](docs/funds_results.md).

## Ethical considerations

None direct. The data is public market returns, and no person is scored.

## Caveats and recommendations

Don't pick a portfolio because of this page. The full list of limits is in
[docs/whats_weak.md](docs/whats_weak.md).

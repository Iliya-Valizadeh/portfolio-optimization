# Data

`make data` fetches three files from [Kenneth French's data library](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html)
into `raw/`. Git ignores that folder, because the data belongs to Fama and French.

| File | What it has |
|---|---|
| `ff49.zip` | Daily returns of 49 US industries, weighted by company size, with dividends |
| `ff3_daily.zip` | The daily return of the whole US market above cash |
| `ff3_monthly.zip` | The one-month Treasury bill return, used as cash |

I used the version made from the October 2026 CRSP database. The library is revised now and
then, so `reports/test.json` holds the SHA-256 hash of each file.

What I committed is my own output: each rule's daily return before costs, its trades and its
average mix. `make verify` rebuilds every test number from those files, with no download.

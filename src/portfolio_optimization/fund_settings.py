"""The choices of the second study, as written in docs/funds_plan.md. Nothing here is tuned."""

PRACTICE = ("1996-01-01", "2009-12-31")
TEST = ("2010-01-01", "2026-11-30")

# Each class gets a quarter of the money in the equal split, and a quarter of the risk in the
# equal risk rule. The practice funds are older funds of the same kinds.
CLASSES = ("US stocks", "Foreign stocks", "Government bonds", "Gold and commodities")
TEST_FUNDS = {
    "XLB": "US stocks",
    "XLE": "US stocks",
    "XLF": "US stocks",
    "XLI": "US stocks",
    "XLK": "US stocks",
    "XLP": "US stocks",
    "XLU": "US stocks",
    "XLV": "US stocks",
    "XLY": "US stocks",
    "VGK": "Foreign stocks",
    "VPL": "Foreign stocks",
    "VWO": "Foreign stocks",
    "IEF": "Government bonds",
    "TLT": "Government bonds",
    "GLD": "Gold and commodities",
    "DBC": "Gold and commodities",
}
PRACTICE_FUNDS = {
    "FSDPX": "US stocks",
    "FSENX": "US stocks",
    "FIDSX": "US stocks",
    "FSDAX": "US stocks",
    "FSPTX": "US stocks",
    "FDFAX": "US stocks",
    "FSUTX": "US stocks",
    "FSPHX": "US stocks",
    "FSCPX": "US stocks",
    "VEURX": "Foreign stocks",
    "VPACX": "Foreign stocks",
    "VEIEX": "Foreign stocks",
    "VFITX": "Government bonds",
    "VUSTX": "Government bonds",
    "FSAGX": "Gold and commodities",
}
# The 60/40 portfolio uses two broad funds of its own: all large US stocks and US bonds.
TEST_MIX = {"SPY": 0.60, "AGG": 0.40}
PRACTICE_MIX = {"VFINX": 0.60, "VBMFX": 0.40}
BILL = "^IRX"  # the 13-week Treasury bill rate, for cash

MAIN_COST = 10  # basis points for each dollar traded
COSTS = (0, 10, 25, 50)
MOST_IN_ONE_FUND = 0.25  # lowest risk and trend only

RISK_DAYS = (125, 250)  # equal risk and lowest risk choose one
TREND_RISK_DAYS = 250
TREND_SIGNALS = ((252,), (21, 63, 252), (63, 126, 252))
RISK_TARGETS = (6, 8, 10)  # percent a year
PATIENCE = (0.75, 2.0, 6.0)  # trades 2/3, 1/2 or 1/3 of the gap at the main cost

BLOCK = 63
OTHER_BLOCKS = (21, 126)
WORST_MONTHS = 10

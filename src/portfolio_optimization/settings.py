"""Every choice made before a result was seen. The plan in docs/study_plan.md explains them."""

DATA_START = "1970-01-01"
PRACTICE = ("1975-01-01", "2009-12-31")
TEST = ("2010-01-01", "2026-10-31")

INDUSTRIES = 49
DAYS_A_YEAR = 252

# Cost in basis points for each dollar bought or sold. The first is the one that decides.
MAIN_COST = 10
COSTS = (0, 10, 25, 50)

# The settings each rule may choose from. Practice picks one row for each rule.
LOOKBACKS = (250, 500, 1000)
VOL_LOOKBACKS = (21, 63)
VOL_TARGETS = (10, 12, 15)  # percent a year
MOMENTUM_LOOKBACKS = (126, 252)
MOMENTUM_SKIPS = (0, 21)
MOMENTUM_HOLD = (10, 16)

# The block bootstrap.
BLOCK = 63
OTHER_BLOCKS = (21, 126)
RESAMPLES = 10_000
SEED = 20261223
CONFIDENCE = 95

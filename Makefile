# One command for each step. CI runs the same targets.
# Every target runs inside the uv environment, so no global installs are needed.

PKG := portfolio_optimization
RUN := uv run
DOCS := README.md CLAIMS.md MODEL_CARD.md data/README.md docs

.PHONY: setup lint test data practice method test-years funds-data funds-practice funds-method \
	funds-test figures live live-dry-run verify demo check-docs all

setup:
	uv sync

lint:
	$(RUN) ruff check .
	$(RUN) ruff format --check .
	$(RUN) mypy

test:
	$(RUN) pytest

# Download the industry returns into data/raw.
data:
	$(RUN) python -m $(PKG).study download

# Score every setting on 1975 to 2009 and write the locked settings.
practice:
	$(RUN) python -m $(PKG).study practice

# How often is the main test wrong, and how big a gain can it find? Practice years only.
method:
	$(RUN) python -m $(PKG).study method

# The one run on 2010 to 2026. It refuses to run again once reports/test.json exists.
test-years:
	$(RUN) python -m $(PKG).study test

# The second study, on funds. The same four steps, and the test runs once here too.
funds-data:
	$(RUN) python -m $(PKG).fund_study download

funds-practice:
	$(RUN) python -m $(PKG).fund_study practice

funds-method:
	$(RUN) python -m $(PKG).fund_study method

funds-test:
	$(RUN) python -m $(PKG).fund_study test

# The yearly risk table and the charts, from the committed results.
figures:
	$(RUN) python -m $(PKG).risk
	$(RUN) python -m $(PKG).plots
	$(RUN) python -m $(PKG).fund_study yardstick
	$(RUN) python -m $(PKG).fund_plots

# Publish next month's weights if it is time, and score the months that are over.
live:
	$(RUN) python -m $(PKG).live

# Replay the last two finished months in a temporary folder. It changes nothing here.
live-dry-run:
	$(RUN) python -m $(PKG).live --dry-run

# Rebuild every published test number from the committed daily results. No download.
verify:
	$(RUN) python -m $(PKG).verify

demo:
	$(RUN) python -m $(PKG).demo

check-docs:
	$(RUN) python tools/writing_style_check.py $(DOCS)
	$(RUN) python tools/claims_check.py $(DOCS)
	$(RUN) python tools/readability_check.py --glossary docs/glossary.md $(DOCS)
	$(RUN) python tools/links_check.py $(DOCS)
	$(RUN) python tools/readme_sections.py check README.md
	$(RUN) python tools/readme_sections.py repo-map README.md --check

all: setup lint test verify demo check-docs

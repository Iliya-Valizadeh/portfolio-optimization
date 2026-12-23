import pytest

from portfolio_test.data import Panel
from portfolio_test.demo import fake_panel


@pytest.fixture(scope="session")
def panel() -> Panel:
    return fake_panel(n=8, days=700)

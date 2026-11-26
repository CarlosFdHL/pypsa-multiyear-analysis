from pathlib import Path

import pytest

FIXTURE_DATA = Path(__file__).parent / "fixtures" / "data"


@pytest.fixture
def fixture_data():
    """Extracted data of toy networks, written by pypsa-network-extraction/scripts/make_toy_data.py."""
    return FIXTURE_DATA

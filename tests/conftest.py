import os
from pathlib import Path

import pytest

from maa_starrail.native import OfflineSession

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def native():
    models = Path(os.environ.get("MAA_STARRAIL_TEST_MODELS", str(ROOT / ".local/models")))
    with OfflineSession(models) as session:
        yield session

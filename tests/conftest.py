import os
import sys
from pathlib import Path

import pytest

os.environ["DATABASE_URL"] = "sqlite:///:memory:"
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.database import init_db


@pytest.fixture(autouse=True)
def setup_db():
    init_db()
    yield

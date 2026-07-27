import os

import pytest

os.environ.setdefault("JWT_SECRET", "test-secret")
os.environ.setdefault("DATABASE_URL", "sqlite:///./test_fios.db")
os.environ.setdefault("REDIS_URL", "redis://localhost:6379/0")

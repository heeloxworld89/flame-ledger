"""xfail marker for Wave 2 feature tests. raises=NotImplementedError: once a stub is filled, a wrong answer FAILS."""
import pytest


def wave2(task: str):
    return pytest.mark.xfail(strict=False, raises=NotImplementedError, reason=f"Wave 2: {task}")

"""
Shared setup for the test suite.

Nothing here or in any test calls a model. The module under test builds an API
client when it is imported, so a placeholder key is set first, and every test
runs with that client swapped for one that fails loudly if anything tries to
use it. Tests that exercise call_model install their own fake client.
"""

import contextlib
import io
import os
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
SAMPLE_DATA = REPO_ROOT / "sample_data"

# Must be set before main_v2 is imported. load_dotenv() does not override it,
# so a real key in a local .env is never picked up by the tests.
os.environ["ANTHROPIC_API_KEY"] = "test-key-not-real"
# Building the cyber context renders charts; use a backend that needs no display.
os.environ.setdefault("MPLBACKEND", "Agg")
sys.path.insert(0, str(REPO_ROOT / "src"))
# config.yaml refers to sample files by paths relative to the repository root.
os.chdir(REPO_ROOT)


class _NoNetworkClient:
    """Stands in for the API client; any attempt to call a model fails the test."""

    class _Messages:
        def stream(self, **kwargs):
            raise AssertionError("A test tried to call the model. Tests must not use the network.")

        create = stream

    messages = _Messages()


def _quiet(func, *args, **kwargs):
    """Run a pipeline function without its progress printing."""
    with contextlib.redirect_stdout(io.StringIO()):
        return func(*args, **kwargs)


@pytest.fixture(scope="session")
def main_v2():
    import main_v2 as module
    return module


@pytest.fixture(autouse=True)
def no_network(main_v2, monkeypatch):
    monkeypatch.setattr(main_v2, "client", _NoNetworkClient())


@pytest.fixture(scope="session")
def config(main_v2):
    return main_v2.load_config(str(REPO_ROOT / "config.yaml"))


@pytest.fixture(scope="session")
def cx_context(main_v2, config):
    """The computed inputs for the CX risk scenario, built from the sample files."""
    return _quiet(main_v2.build_risk_context, config, "sentient_cx_risk_radar")


@pytest.fixture(scope="session")
def cyber_context(main_v2, config):
    """The computed inputs for the cyber scenario, built from the sample files."""
    return _quiet(main_v2.build_cyber_risk_program_context, config, "sentient_cyber_pmo")

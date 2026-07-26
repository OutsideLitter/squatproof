from pathlib import Path
import re

from squatproof import __version__
from squatproof.main import frontend, health
from squatproof.settings import FRONTEND_DIST


def test_health_and_packaged_frontend_are_available():
    assert (FRONTEND_DIST / "index.html").is_file()
    assert health() == {"status": "ok", "version": __version__}
    assert "SquatProof" in (FRONTEND_DIST / "index.html").read_text(encoding="utf-8")


def test_supported_mediapipe_pose_api_is_present():
    import mediapipe as mp

    assert hasattr(mp, "solutions")
    assert hasattr(mp.solutions, "pose")


def test_frontend_fallback_does_not_serve_arbitrary_files():
    response = frontend("../../pyproject.toml")
    assert Path(response.path).resolve() == (FRONTEND_DIST / "index.html").resolve()


def test_package_and_runtime_versions_match():
    pyproject = Path("pyproject.toml").read_text(encoding="utf-8")
    match = re.search(r'^version = "([^"]+)"$', pyproject, flags=re.MULTILINE)
    assert match is not None
    assert match.group(1) == __version__

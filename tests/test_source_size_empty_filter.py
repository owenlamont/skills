from pathlib import Path
import subprocess
from typing import Final

import pytest


_SCRIPT: Final = (
    Path(__file__).resolve().parent.parent
    / "skills/software-engineering/scripts/source_size.py"
)


def _run(cwd: Path, *command: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        command, cwd=cwd, capture_output=True, encoding="utf-8", check=True, timeout=60
    )


@pytest.fixture
def rust_repo(tmp_path: Path) -> Path:
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "main.rs").write_text("fn main() {}\n", encoding="utf-8")
    _run(tmp_path, "git", "init")
    _run(tmp_path, "git", "config", "user.name", "probe")
    _run(tmp_path, "git", "config", "user.email", "probe@example.invalid")
    _run(tmp_path, "git", "add", ".")
    _run(tmp_path, "git", "commit", "--message=one")
    return tmp_path


@pytest.mark.parametrize(
    ("options", "expected_warning"),
    [
        pytest.param(
            (),
            "src: no tracked files match py; choose others with --ext\n",
            id="default filter matches no file",
        ),
        pytest.param(("--ext", "rs"), "", id="filter matches every file"),
    ],
)
def test_a_root_the_filter_empties_is_reported(
    rust_repo: Path, options: tuple[str, ...], expected_warning: str
) -> None:
    done = _run(
        rust_repo,
        "uv",
        "run",
        "--quiet",
        "--script",
        str(_SCRIPT),
        "src",
        "--compare-to=HEAD",
        *options,
    )

    assert done.stderr == expected_warning

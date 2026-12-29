"""Run ty-extended with the installed plugin over the examples."""

import re
import subprocess
import sys
import sysconfig
from pathlib import Path

ROOT = Path(__file__).parent.parent


def check(*paths: str) -> str:
    return subprocess.run(
        [
            sys.executable,
            "-m",
            "ty_extended",
            "check",
            "--python",
            sys.prefix,
            "--output-format",
            "concise",
            "--color",
            "never",
            "-c",
            "plugins.enabled=true",
            "-c",
            "plugins.auto-discover=true",
            *paths,
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
    ).stdout


def errors(output: str) -> set[tuple[str, int]]:
    return {
        (m[1], int(m[2]))
        for m in re.finditer(r"^(\S+?):(\d+):\d+: error", output, re.MULTILINE)
    }


def marked_lines() -> set[tuple[str, int]]:
    """Every commented line of the mistake module must be reported."""
    name = "examples/demo/mistakes.py"
    lines = (ROOT / name).read_text().splitlines()
    return {(name, n) for n, line in enumerate(lines, 1) if "  # " in line}


def test_installed_from_a_wheel():
    """Discovery reads site-packages, so an editable install would not be found."""
    assert Path(sysconfig.get_path("purelib"), "reflex_ty", "ty-plugin.json").is_file()


def test_class_access_of_inherited_states():
    probe = ROOT / "examples/demo/probe.py"
    probe.write_text(
        "from typing import reveal_type\n\nfrom .app import PageState\n\n"
        "reveal_type(PageState.page)\nreveal_type(PageState.items)\n"
        "reveal_type(PageState.item)\nreveal_type(PageState.color)\n"
    )
    try:
        out = check("examples/demo")
    finally:
        probe.unlink()
    revealed = re.findall(
        r"probe.py:\d+:\d+: info\[revealed-type\] Revealed type: `([^[`]+)", out
    )
    assert sorted(revealed) == ["ArrayVar", "NumberVar", "ObjectVar", "Var"], out


def test_only_the_mistakes_are_reported():
    out = check("examples/demo")
    assert errors(out) == marked_lines(), out

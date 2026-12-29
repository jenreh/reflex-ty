"""Run ty-extended with the installed plugin over the examples.

The config file replaces `[tool.ty]`, which leaves the examples out.
"""

import re
import subprocess
import sys
import sysconfig
from pathlib import Path

ROOT = Path(__file__).parent.parent


def check(*paths: str) -> str:
    result = subprocess.run(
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
            "--config-file",
            "examples/tyx.toml",
            *paths,
        ],
        check=False,
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    # stderr too: a crash would otherwise show up as an empty report.
    return result.stdout + result.stderr


def errors(output: str) -> set[tuple[str, int]]:
    return {
        (m[1].replace("\\", "/"), int(m[2]))
        for m in re.finditer(r"^(\S+?):(\d+):\d+: error", output, re.MULTILINE)
    }


def marked_lines() -> set[tuple[str, int]]:
    """Every commented line of the mistake module must be reported."""
    name = "examples/demo/mistakes.py"
    lines = (ROOT / name).read_text().splitlines()
    return {(name, n) for n, line in enumerate(lines, 1) if "  # " in line}


def test_installed_from_a_wheel() -> None:
    """Discovery reads site-packages, so an editable install would not be found."""
    assert Path(sysconfig.get_path("purelib"), "reflex_ty", "ty-plugin.json").is_file()


def test_class_access_of_inherited_states() -> None:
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


def test_only_the_mistakes_are_reported() -> None:
    out = check("examples/demo")
    assert errors(out) == marked_lines(), out

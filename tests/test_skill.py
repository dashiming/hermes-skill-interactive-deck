"""Standalone structural tests for the interactive-deck skill.

stdlib + pytest only; no network, no browser, no hermes-agent import.
"""
from __future__ import annotations

import py_compile
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1] / "skills" / "interactive-deck"
SKILL_MD = ROOT / "SKILL.md"
MARKETING = re.compile(
    r"\b(powerful|comprehensive|seamless|revolutionary|cutting-edge|state-of-the-art)\b",
    re.IGNORECASE,
)
MACHINE_LOCAL = re.compile(
    r"/home/(?!runner\b)[a-z0-9_-]+/|[A-Z]:\\\\+Users\\\\+(?!<)|/Users/[a-z0-9_.-]+/"
)


def _read_frontmatter() -> tuple[str, str]:
    content = SKILL_MD.read_text(encoding="utf-8")
    assert content.startswith("---"), "SKILL.md must start with ---"
    match = re.search(r"\n---\s*\n", content[3:])
    assert match, "unclosed frontmatter"
    return content[3 : match.start() + 3], content[match.end() :]


def _field(frontmatter: str, key: str) -> str:
    match = re.search(rf"^{re.escape(key)}:\s*(.+)$", frontmatter, re.MULTILINE)
    return match.group(1).strip().strip('"').strip("'") if match else ""


def test_skill_file_exists():
    assert SKILL_MD.is_file()


def test_required_frontmatter_fields():
    fm, _ = _read_frontmatter()
    for key in ("name", "description", "version", "author", "license", "platforms"):
        assert _field(fm, key), f"missing frontmatter field: {key}"
    assert _field(fm, "name") == "interactive-deck"
    assert _field(fm, "license") == "MIT"
    platforms = _field(fm, "platforms")
    for os_name in ("linux", "macos", "windows"):
        assert os_name in platforms
    assert "tags:" in fm


def test_description_hardline():
    fm, _ = _read_frontmatter()
    desc = _field(fm, "description")
    assert len(desc) <= 60, f"description is {len(desc)} chars"
    assert desc.endswith(".")
    assert not MARKETING.search(desc)


def test_author_credits_human_first():
    fm, _ = _read_frontmatter()
    author = _field(fm, "author")
    assert "Hermes Agent" in author
    assert author.index("Hermes Agent") > 0


def test_required_sections_in_order():
    _, body = _read_frontmatter()
    headings = [
        "## When to Use",
        "## Prerequisites",
        "## How to Run",
        "## Quick Reference",
        "## Procedure",
        "## Pitfalls",
        "## Verification",
    ]
    positions = [body.find(h) for h in headings]
    assert all(p >= 0 for p in positions), "missing required section"
    assert positions == sorted(positions), "sections out of order"


def test_referenced_files_exist_and_are_all_linked():
    _, body = _read_frontmatter()
    files = sorted((ROOT / "references").glob("*.md")) + sorted((ROOT / "scripts").glob("*.py"))
    assert files
    for path in files:
        rel = path.relative_to(ROOT).as_posix()
        assert rel in body, f"{rel} is not referenced from SKILL.md"
    for target in re.findall(r"`((?:references|scripts)/[A-Za-z0-9_.-]+)`", body):
        assert (ROOT / target).exists(), f"SKILL.md links missing file: {target}"


def test_no_machine_local_paths():
    for path in ROOT.rglob("*"):
        if not path.is_file():
            continue
        if ".git" in path.parts or "__pycache__" in path.parts or path.suffix == ".pyc":
            continue
        match = MACHINE_LOCAL.search(path.read_text(encoding="utf-8", errors="replace"))
        assert not match, f"{path.name}: machine-local path {match.group(0)!r}"


def test_scripts_compile(tmp_path):
    scripts = sorted((ROOT / "scripts").glob("*.py"))
    assert scripts
    for path in scripts:
        py_compile.compile(str(path), doraise=True, cfile=str(tmp_path / (path.stem + ".pyc")))


def test_scripts_are_cross_platform():
    shoot = (ROOT / "scripts" / "shoot_deck.py").read_text(encoding="utf-8")
    sheet = (ROOT / "scripts" / "contact_sheet.py").read_text(encoding="utf-8")
    for text in (shoot, sheet):
        assert "tempfile" in text
        assert '"/tmp' not in text and "'/tmp" not in text
    assert "--chromium" in shoot and "PLAYWRIGHT_CHROMIUM" in shoot
    assert "argparse" in sheet


def test_procedure_steps_have_completion_criteria():
    _, body = _read_frontmatter()
    procedure = body.split("## Procedure", 1)[1].split("## Pitfalls", 1)[0]
    steps = re.findall(r"^\d+\.\s+\*\*(.+?)\.\*\*", procedure, re.MULTILINE)
    assert len(steps) >= 6
    assert procedure.count("Completion:") >= len(steps) - 1


def test_skill_size_under_limit():
    assert SKILL_MD.stat().st_size <= 100_000


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__, "-q"]))

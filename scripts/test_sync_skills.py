"""The sync skips its checks only for a tree that already passed them, and never copies one that fails."""
from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parent / "sync_skills.sh"
SKILL = "skills/academic-slides-flow"
RUNTIMES = (".claude/skills", ".codex/skills", ".pi/agent/skills")
KEY = ".venv/sync-verified"
# Logs every call and writes the generated files the script compares. STUB_PYTEST is run in place of the tests.
PYTHON = """#!/usr/bin/env bash
venv="$(cd "$(dirname "$0")/.." && pwd)"
skill="$venv/../skills/academic-slides-flow"
echo "$*" >> "$venv/calls"
case "$*" in
  "-c import xdist") [[ -z "${STUB_NO_XDIST:-}" ]] ;;
  "-c "*) echo "${STUB_VERSIONS:-3.14 9.2}" ;;
  "-m pytest"*) eval "${STUB_PYTEST:-}" ;;
  *check_deck.py*) [[ -z "${STUB_FAIL_CHECKER:-}" ]] ;;
  *speaker_guide.py*) while [[ "$1" != --out ]]; do shift; done; cp "$skill/examples/deck/guia-expositores.html" "$2" ;;
  *build_catalog.py*) while [[ "$1" != --out ]]; do shift; done; cp -r "$skill/catalog/." "$2" ;;
esac
"""
BROWSER = '#!/bin/sh\necho "Brave ${STUB_BROWSER:-1.0}"\nexit "${STUB_BROWSER_EXIT:-0}"\n'


def write(path: Path, text: str, mode: int = 0o644) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    path.chmod(mode)


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    root = tmp_path / "repo"
    for name in ("SKILL.md", "tools/check_deck.py", "catalog/index.html", "examples/deck/guia-expositores.html"):
        write(root / SKILL / name, f"{name}\n")
    write(root / "scripts" / SCRIPT.name, SCRIPT.read_text(encoding="utf-8"))
    write(root / ".venv/bin/python", PYTHON, 0o755)
    write(tmp_path / "bin/brave", BROWSER, 0o755)
    for runtime in RUNTIMES:
        (tmp_path / "home" / runtime).mkdir(parents=True)
    return root


def run(repo: Path, *args: str, **stub: str) -> subprocess.CompletedProcess[str]:
    env = {**os.environ, "HOME": str(repo.parent / "home"), "PATH": f"{repo.parent / 'bin'}{os.pathsep}{os.environ['PATH']}", **stub}
    return subprocess.run(["bash", str(repo / "scripts" / SCRIPT.name), *args], cwd=repo, env=env,
                          capture_output=True, text=True, check=False)


def checks_run(repo: Path) -> int:
    return sum(line.startswith("-m pytest") for line in (repo / ".venv/calls").read_text(encoding="utf-8").splitlines())


def installed(repo: Path, name: str = "SKILL.md") -> list[str | None]:
    copies = [repo.parent / "home" / runtime / "academic-slides-flow" / name for runtime in RUNTIMES]
    return [copy.read_text(encoding="utf-8") if copy.exists() else None for copy in copies]


def test_a_dry_run_verifies_the_tree_and_apply_only_copies_it(repo: Path) -> None:
    dry = run(repo)
    assert dry.returncode == 0, dry.stderr
    assert "Checks skipped" not in dry.stdout and installed(repo) == [None] * 3
    applied = run(repo, "--apply")
    assert applied.returncode == 0, applied.stderr
    assert "Checks skipped" in applied.stdout and checks_run(repo) == 1
    assert installed(repo) == ["SKILL.md\n"] * 3


def test_a_skipped_check_still_restores_an_edited_runtime(repo: Path) -> None:
    assert run(repo, "--apply").returncode == 0
    write(repo.parent / "home/.claude/skills/academic-slides-flow/SKILL.md", "edited here\n")
    assert run(repo, "--apply").returncode == 0
    assert checks_run(repo) == 1 and installed(repo) == ["SKILL.md\n"] * 3


@pytest.mark.parametrize("change", [
    "echo x >> $SKILL/SKILL.md", "echo x > $SKILL/new.md", "rm $SKILL/SKILL.md", "mv $SKILL/SKILL.md $SKILL/OTHER.md",
    "chmod +x $SKILL/SKILL.md", "echo '# x' >> scripts/sync_skills.sh", "rm .venv/sync-verified"])
def test_a_change_in_the_tree_or_the_script_runs_the_checks_again(repo: Path, change: str) -> None:
    assert run(repo).returncode == 0
    subprocess.run(["bash", "-c", change], cwd=repo, env={**os.environ, "SKILL": SKILL}, check=True)
    assert run(repo).returncode == 0
    assert checks_run(repo) == 2


@pytest.mark.parametrize("stub", [{"STUB_VERSIONS": "3.15 9.2"}, {"STUB_BROWSER": "2.0"}])
def test_another_python_pytest_or_browser_runs_the_checks_again(repo: Path, stub: dict[str, str]) -> None:
    assert run(repo).returncode == 0
    assert run(repo, **stub).returncode == 0
    assert checks_run(repo) == 2


def test_files_the_sync_never_copies_do_not_count(repo: Path) -> None:
    assert run(repo).returncode == 0
    for name in ("tools/__pycache__/a.pyc", ".pytest_cache/a", "SKILL.md.bak-1", ".catalog-check.x/a", ".guide-check.x.html"):
        write(repo / SKILL / name, "x\n")
    assert run(repo, "--apply").returncode == 0
    assert checks_run(repo) == 1
    assert installed(repo, "SKILL.md.bak-1") == [None] * 3


@pytest.mark.parametrize("stub", [{"STUB_PYTEST": "exit 1"}, {"STUB_FAIL_CHECKER": "1"}])
def test_failing_checks_record_nothing_and_copy_nothing(repo: Path, stub: dict[str, str]) -> None:
    done = run(repo, "--apply", **stub)
    assert done.returncode != 0
    assert not (repo / KEY).exists() and installed(repo) == [None] * 3
    assert run(repo, "--apply").returncode == 0 and checks_run(repo) == 2


def test_a_file_edited_while_the_checks_run_is_not_recorded(repo: Path) -> None:
    assert run(repo, STUB_PYTEST=f"echo late >> {SKILL}/SKILL.md").returncode == 0
    assert not (repo / KEY).exists()
    assert run(repo).returncode == 0 and checks_run(repo) == 2


def test_without_a_key_the_checks_always_run(repo: Path) -> None:
    for _ in range(2):
        assert run(repo, STUB_BROWSER_EXIT="1").returncode == 0
    assert checks_run(repo) == 2 and not (repo / KEY).exists()


def test_a_skill_with_a_symbolic_link_is_always_checked(repo: Path) -> None:
    (repo / SKILL / "link.md").symlink_to(repo.parent / "outside.md")
    for _ in range(2):
        assert run(repo).returncode == 0
    assert checks_run(repo) == 2 and not (repo / KEY).exists()


def test_pytest_options_of_the_shell_do_not_reach_the_gate(repo: Path) -> None:
    done = run(repo, PYTEST_ADDOPTS="--collect-only", PYTEST_PLUGINS="x", STUB_PYTEST='[[ -z "${PYTEST_ADDOPTS:-}${PYTEST_PLUGINS:-}" ]]')
    assert done.returncode == 0, done.stderr


@pytest.mark.parametrize("stub, parallel", [({}, True), ({"STUB_NO_XDIST": "1"}, False)])
def test_the_tests_run_in_parallel_only_with_xdist(repo: Path, stub: dict[str, str], parallel: bool) -> None:
    done = run(repo, **stub)
    assert done.returncode == 0, done.stderr
    call = next(line for line in (repo / ".venv/calls").read_text(encoding="utf-8").splitlines() if line.startswith("-m pytest"))
    assert ("-n 4 --dist loadfile" in call) is parallel and ("-n" in call.split()) is parallel


@pytest.mark.parametrize("name, text", [("pytest.ini", "[pytest]\naddopts = --collect-only\n"),
                                        ("conftest.py", "def pytest_collection_modifyitems(items):\n    items.clear()\n")])
def test_pytest_configuration_outside_the_skill_does_not_reach_the_gate(repo: Path, name: str, text: str) -> None:
    write(repo / name, text)
    write(repo / SKILL / "tools/test_it.py", "def test_it():\n    assert False\n")
    # Run the real pytest with the arguments the script gives it.
    done = run(repo, "--apply", STUB_PYTEST=f'"{sys.executable}" "$@"')
    assert done.returncode != 0 and "1 failed" in done.stdout
    assert not (repo / KEY).exists() and installed(repo) == [None] * 3

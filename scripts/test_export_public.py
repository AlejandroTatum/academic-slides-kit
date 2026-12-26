"""The public export never carries private terms, private folders or the terms themselves."""
from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parent / "export_public.sh"
SHARED = "content/institution/private-terms.txt"
OWN = "repo/odd/private-terms.txt"
PROFILES = "skills/academic-slides-flow/references/profiles"
BODY = "\nEjemplo:\n\nowner: quien corresponda\nverified: 50e67a2\n\n---\n"
DOC = "---\ntitle: Guía\nowner: Fulano\nverified: 50e67a2\n---\n" + BODY
PUBLIC_DOC = "---\ntitle: Guía\nowner: academic-slides-kit contributors\nverified: TBD\n---\n" + BODY


def git(repo: Path, *args: str) -> None:
    subprocess.run(["git", "-c", "user.name=T", "-c", "user.email=t@example.org", *args], cwd=repo, check=True, capture_output=True)


def commit(repo: Path, name: str, text: str) -> None:
    (repo / name).parent.mkdir(parents=True, exist_ok=True)
    (repo / name).write_text(text, encoding="utf-8")
    git(repo, "add", "-A")
    git(repo, "commit", "-qm", "y")


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    root = tmp_path / "repo"
    for name, text in {"README.md": "Guía personal\n", "public/README.md": "Hola\n", "docs/guia.md": DOC, "docs/README.md": BODY, "odd/a.md": "Fulano de Tal\n",
                       "odd/private-terms.txt": "# deck titles\nmengano\n", "proposals/x.html": "Fulano\n",
                       "design/x.html": "Mengano\n", f"{PROFILES}/a.md": "Fulano\n",
                       "skills/academic-slides-flow/references/flow.md": "ok\n"}.items():
        (root / name).parent.mkdir(parents=True, exist_ok=True)
        (root / name).write_text(text, encoding="utf-8")
    (root / "logo.png").write_bytes(b"\x89PNG\x00\x00")
    (root / "scripts").mkdir()
    (root / "scripts" / SCRIPT.name).write_bytes(SCRIPT.read_bytes())
    git(root, "init", "-q")
    git(root, "add", "-A")
    git(root, "commit", "-qm", "x")
    (tmp_path / SHARED).parent.mkdir(parents=True)
    (tmp_path / SHARED).write_text("# people\nfulano\n\n", encoding="utf-8")
    return root


def run(repo: Path, target: Path, content: Path | None = None, *args: str, **extra: str) -> subprocess.CompletedProcess[str]:
    env = {**os.environ, "REPORT_CONTENT_ROOT": str(content or repo.parent / "content"), **extra}
    return subprocess.run(["bash", str(repo / "scripts" / SCRIPT.name), str(target), *args], cwd=repo, env=env,
                          capture_output=True, text=True, check=False)


def test_exports_the_commit_without_the_private_folders(repo: Path, tmp_path: Path) -> None:
    (repo / "uncommitted.txt").write_text("Fulano\n", encoding="utf-8")
    target = tmp_path / "out"
    done = run(repo, target)
    assert done.returncode == 0, done.stderr
    assert sorted(p.name for p in target.iterdir()) == [".gitignore", "README.md", "docs", "logo.png", "scripts", "skills"]
    assert (target / PROFILES).parent.is_dir() and not (target / PROFILES).exists()
    assert (target / "README.md").read_text(encoding="utf-8") == "Hola\n"  # the public one, not the private one
    assert "logo.png" in done.stdout  # binary files are listed for a person to look at


def test_only_binary_files_are_listed_for_a_person(repo: Path, tmp_path: Path) -> None:
    commit(repo, "empty.txt", "")
    (repo / "docs/a b.bin").write_bytes(b"x\x00\n")
    commit(repo, "docs/sin-salto.md", "Texto")
    done = run(repo, tmp_path / "out")
    assert done.returncode == 0, done.stderr
    assert done.stdout.splitlines()[:-1] == ["Binary files, look at each one:", "./docs/a b.bin", "./logo.png"]


def test_the_exit_code_of_the_binary_list_does_not_stop_the_export(repo: Path, tmp_path: Path) -> None:
    # "grep -L" exits 1 when it lists every file, or, in grep 3.2 to 3.4, when it lists none.
    shim = tmp_path / "bin/grep"
    shim.parent.mkdir()
    shim.write_text(f'#!/bin/sh\n"{shutil.which("grep")}" "$@"\ncode=$?\n[ "$1" != -LI ] || exit 1\nexit $code\n', encoding="utf-8")
    shim.chmod(0o755)
    done = run(repo, tmp_path / "out", PATH=f"{shim.parent}{os.pathsep}{os.environ['PATH']}")
    assert done.returncode == 0, done.stderr
    assert "./logo.png" in done.stdout and (tmp_path / "out/README.md").is_file()


def test_public_files_replace_the_root_ones_and_join_its_folders(repo: Path, tmp_path: Path) -> None:
    commit(repo, "public/docs/portal/uso.qmd", "Uso\n")
    commit(repo, "public/README.en.md", "Hello\n")
    commit(repo, "public/.github/workflows/docs.yml", "on: push\n")
    target = tmp_path / "out"
    done = run(repo, target)
    assert done.returncode == 0, done.stderr
    assert (target / "README.en.md").read_text(encoding="utf-8") == "Hello\n"
    assert (target / "docs/portal/uso.qmd").is_file() and (target / "docs/guia.md").is_file()
    assert (target / ".github/workflows/docs.yml").is_file() and not (target / "public").exists()


def test_the_private_readme_is_neither_searched_nor_published(repo: Path, tmp_path: Path) -> None:
    commit(repo, "README.md", "Fulano\n")
    assert run(repo, tmp_path / "out").returncode == 0
    commit(repo, "public/README.md", "Hola\nFulano\n")
    done = run(repo, tmp_path / "with-term")
    assert done.returncode == 1 and not (tmp_path / "with-term").exists()
    assert "README.md:2" in done.stderr and "Fulano" not in done.stdout + done.stderr


def test_without_a_public_readme_nothing_is_exported(repo: Path, tmp_path: Path) -> None:
    git(repo, "mv", "public/README.md", "public/index.qmd")
    git(repo, "commit", "-qm", "no public README")
    git(repo, "rm", "-rq", "public")
    git(repo, "commit", "-qm", "no public folder")
    for commit_name in ("HEAD~1", "HEAD"):
        done = run(repo, tmp_path / "out", None, commit_name)
        assert done.returncode == 2 and not (tmp_path / "out").exists()
        assert "public/README.md" in done.stderr


def test_owner_and_verified_are_rewritten_only_in_the_front_matter_of_the_export(repo: Path, tmp_path: Path) -> None:
    done = run(repo, tmp_path / "out")
    assert done.returncode == 0, done.stderr
    assert (tmp_path / "out/docs/guia.md").read_text(encoding="utf-8") == PUBLIC_DOC
    assert (tmp_path / "out/docs/README.md").read_text(encoding="utf-8") == BODY
    assert (repo / "docs/guia.md").read_text(encoding="utf-8") == DOC


@pytest.mark.parametrize("name, text", [("tools/b.py", "# FULANO\n"), ("tools/c.py", "x = 1  # Mengano\n"),
                                        ("docs/otra.md", "---\nowner: x\n---\nowner: Fulano\n"), ("docs/fulano.md", "ok\n")])
def test_a_term_of_either_file_stops_the_export_and_is_not_printed(repo: Path, tmp_path: Path, name: str, text: str) -> None:
    commit(repo, name, text)
    target = tmp_path / "out"
    done = run(repo, target)
    assert done.returncode == 1 and not target.exists()
    assert name in done.stderr
    if name != "docs/fulano.md":
        assert f"{name}:{text.count(chr(10))}" in done.stderr
        assert text.split()[-1] not in done.stdout + done.stderr


def test_a_term_inside_a_binary_file_stops_the_export(repo: Path, tmp_path: Path) -> None:
    (repo / "foto.bin").write_bytes(b"\x00\x01Fulano\x00")
    git(repo, "add", "-A")
    git(repo, "commit", "-qm", "y")
    done = run(repo, tmp_path / "out")
    assert done.returncode == 1 and not (tmp_path / "out").exists()
    assert "foto.bin" in done.stderr


@pytest.mark.parametrize("terms", [SHARED, OWN])
@pytest.mark.parametrize("text", [None, "# only a comment\n"])
def test_without_either_terms_file_nothing_is_exported(repo: Path, tmp_path: Path, terms: str, text: str | None) -> None:
    if text is None:
        (tmp_path / terms).unlink()
    else:
        (tmp_path / terms).write_text(text, encoding="utf-8")
    assert run(repo, tmp_path / "out").returncode == 2
    assert not (tmp_path / "out").exists()


def test_wrong_use_exports_nothing(repo: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    (tmp_path / "busy").mkdir()
    (tmp_path / "busy/keep").write_text("x", encoding="utf-8")
    assert run(repo, tmp_path / "busy").returncode == 2
    assert [p.name for p in (tmp_path / "busy").iterdir()] == ["keep"]
    monkeypatch.delenv("REPORT_CONTENT_ROOT", raising=False)
    unset = subprocess.run(["bash", str(repo / "scripts" / SCRIPT.name), str(tmp_path / "out")], cwd=repo,
                           capture_output=True, text=True, check=False)
    assert unset.returncode == 2 and not (tmp_path / "out").exists()


def test_an_invalid_pattern_stops_the_export_instead_of_reading_as_nothing_found(repo: Path, tmp_path: Path) -> None:
    (tmp_path / SHARED).write_text("fulano\n(sin cerrar\n", encoding="utf-8")
    target = tmp_path / "out"
    done = run(repo, target)
    assert done.returncode == 2 and not target.exists()
    assert "sin cerrar" not in done.stdout + done.stderr  # grep's own message may quote the term


def test_a_term_saved_with_carriage_return_trailing_spaces_or_no_final_newline_is_still_found(repo: Path, tmp_path: Path) -> None:
    (tmp_path / SHARED).write_bytes(b"# people\r\n\r\nzutano\r\nperengano  \nfulano")
    commit(repo, "a.txt", "Zutano\n")
    commit(repo, "b.txt", "Perengano\n")
    commit(repo, "c.txt", "Fulano\n")
    done = run(repo, tmp_path / "out")
    assert done.returncode == 1 and not (tmp_path / "out").exists()
    assert all(f"{name}.txt:1" in done.stderr for name in "abc")


def test_an_accented_term_is_found_in_capitals_under_any_caller_locale(
    repo: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("LC_ALL", "C")
    (tmp_path / SHARED).write_text("ibáñez\n", encoding="utf-8")
    commit(repo, "a.txt", "IBÁÑEZ\n")
    done = run(repo, tmp_path / "out")
    assert done.returncode == 1 and not (tmp_path / "out").exists()
    assert "a.txt:1" in done.stderr


def test_a_symbolic_link_stops_the_export_and_only_its_path_is_listed(repo: Path, tmp_path: Path) -> None:
    (repo / "docs/enlace").symlink_to("/srv/privado/notas")
    git(repo, "add", "-A")
    git(repo, "commit", "-qm", "y")
    done = run(repo, tmp_path / "out")
    assert done.returncode == 1 and not (tmp_path / "out").exists()
    assert "docs/enlace" in done.stderr
    assert "/srv/privado" not in done.stdout + done.stderr


def test_a_public_folder_that_is_a_link_is_not_followed(repo: Path, tmp_path: Path) -> None:
    git(repo, "mv", "public", "otra")
    (repo / "public").symlink_to(repo / "otra")
    git(repo, "add", "-A")
    git(repo, "commit", "-qm", "y")
    done = run(repo, tmp_path / "out")
    assert done.returncode == 1 and not (tmp_path / "out").exists()
    assert "./public" in done.stderr


def test_only_a_commit_can_be_exported(repo: Path, tmp_path: Path) -> None:
    # In a subfolder the private paths have other names, so nothing would remove them.
    (repo / PROFILES / "a.md").write_text("Nombre sin lista\n", encoding="utf-8")
    git(repo, "commit", "-qam", "z")
    done = run(repo, tmp_path / "out", None, "HEAD:skills/academic-slides-flow")
    assert done.returncode == 2 and not (tmp_path / "out").exists()
    assert run(repo, tmp_path / "previous", None, "HEAD~1").returncode == 0


def test_the_export_ignores_the_profiles_its_users_add(repo: Path, tmp_path: Path) -> None:
    commit(repo, ".gitignore", ".venv/\n")
    assert run(repo, tmp_path / "out").returncode == 0
    assert (tmp_path / "out/.gitignore").read_text(encoding="utf-8") == f".venv/\n/{PROFILES}/\n"
    assert (repo / ".gitignore").read_text(encoding="utf-8") == ".venv/\n"


def test_public_cannot_bring_back_a_private_folder_nor_an_empty_readme(repo: Path, tmp_path: Path) -> None:
    commit(repo, "public/odd/nota.md", "sin lista\n")
    commit(repo, f"public/{PROFILES}/curso.md", "sin lista\n")
    assert run(repo, tmp_path / "out").returncode == 0
    assert not (tmp_path / "out/odd").exists() and not (tmp_path / "out" / PROFILES).exists()
    commit(repo, "public/README.md", "")
    done = run(repo, tmp_path / "empty")
    assert done.returncode == 2 and not (tmp_path / "empty").exists()

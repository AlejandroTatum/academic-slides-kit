#!/usr/bin/env bash
# Sync the slides skill from this repo (source of truth) to the agent runtime.
#
#   ./scripts/sync_skills.sh          # show what would change
#   ./scripts/sync_skills.sh --apply  # write the changes
#
# The repo is authoritative. Anything edited directly in a runtime directory is
# overwritten, so edit here and sync outward — never the other way around.

set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SRC="$REPO_ROOT/skills"
SKILL=academic-slides-flow

TARGETS=(
  "$HOME/.claude/skills"
  "$HOME/.codex/skills"
  "$HOME/.pi/agent/skills"
)

# rsync patterns that are never copied, so they do not count as changes either.
EXCLUDES=('__pycache__/' '.pytest_cache/' '*.bak-*' '.catalog-check.*' '.guide-check.*')

APPLY=0
[[ "${1:-}" == "--apply" ]] && APPLY=1

if [[ $APPLY -eq 0 ]]; then
  echo "DRY RUN — nothing is written. Re-run with --apply to sync."
  RSYNC_FLAGS=(-ai --dry-run)
else
  RSYNC_FLAGS=(-ai)
fi

# Gate the sync on the checker tests and the fixtures: a skill whose own
# checker fails must never reach a runtime directory.
PY="$REPO_ROOT/.venv/bin/python"
if [[ ! -x "$PY" ]]; then
  echo "!! .venv not found — run: python3 -m venv .venv && .venv/bin/pip install pytest pytest-xdist" >&2
  exit 1
fi
# The checks take over a minute, so a tree that already passed them is not
# checked again. The key covers what can change their result: every entry that
# is copied (type, mode, path and content), this script, and the
# versions of Python, pytest and the browser. Delete the file to force a run.
VERIFIED="$REPO_ROOT/.venv/sync-verified"
# Options of the calling shell, like --collect-only, must not decide what passes.
unset PYTEST_ADDOPTS PYTEST_PLUGINS

# Same order as tools/check_deck.py.
browser_version() {
  local name path
  for name in brave chromium google-chrome-stable google-chrome; do
    if path="$(type -P "$name")"; then
      echo "$path" && "$path" --version 2>/dev/null
      return
    fi
  done
  echo none
}

# Fails if any part cannot be read or there is a symbolic link, whose content may
# be outside the skill; the caller then has no key and runs the checks. Joined with && because set -e is off inside a function tested by ||.
tree_key() {
  local pattern skip=(-false)
  for pattern in "${EXCLUDES[@]}"; do
    if [[ "$pattern" == */ ]]; then
      skip+=(-o -type d -name "${pattern%/}")
    else
      skip+=(-o -name "$pattern")
    fi
  done
  cd "$SRC/$SKILL" && [[ -z "$(find . \( "${skip[@]}" \) -prune -o -type l -print)" ]] && {
    sha256sum <"$REPO_ROOT/scripts/sync_skills.sh" &&
      "$PY" -c 'import sys, pytest; print(sys.version, pytest.__version__)' &&
      browser_version &&
      find . \( "${skip[@]}" \) -prune -o -printf '%y %m %p\0' | LC_ALL=C sort -z &&
      find . \( "${skip[@]}" \) -prune -o -type f -print0 | LC_ALL=C sort -z | xargs -0 -r sha256sum
  } | sha256sum
}

KEY="$(tree_key)" || KEY=""
if [[ -n "$KEY" && -f "$VERIFIED" && "$KEY" == "$(<"$VERIFIED")" ]]; then
  echo "==> Checks skipped: this exact tree already passed them (delete .venv/sync-verified to run them)"
else
  # pytest-xdist is optional. loadfile keeps each test file in one worker: without
  # it every worker repeats the browser renders that the tests of a module or class
  # share, which is slower than running serially.
  PARALLEL=()
  if "$PY" -c 'import xdist' 2>/dev/null; then
    PARALLEL=(-n 4 --dist loadfile)
  fi
  echo "==> Running tool tests"
  # No configuration file or conftest.py from outside the skill: the key does not cover them.
  PYTHONDONTWRITEBYTECODE=1 "$PY" -m pytest -q -p no:cacheprovider -c /dev/null \
    --rootdir "$SRC/$SKILL" --confcutdir "$SRC/$SKILL" "${PARALLEL[@]}" "$SRC/$SKILL/tools"
  for mode in deck guide; do
    echo "==> Checking $mode fixture"
    "$PY" "$SRC/$SKILL/tools/check_deck.py" "$SRC/$SKILL/examples/$mode/index.html" \
      --mode "$mode" --outline "$SRC/$SKILL/examples/$mode/outline.txt" --dom
  done
  echo "==> Checking speaker guide fixture"
  "$PY" "$SRC/$SKILL/tools/outline.py" "$SRC/$SKILL/examples/deck/outline.txt" >/dev/null
  "$PY" "$SRC/$SKILL/tools/check_deck.py" "$SRC/$SKILL/examples/deck/guia-expositores.html" \
    --mode guide --expect 1 --dom
  GUIDE_TMP="$(mktemp -p "$SRC/$SKILL/examples/deck" .guide-check.XXXXXX.html)"
  PYTHONDONTWRITEBYTECODE=1 "$PY" "$SRC/$SKILL/tools/speaker_guide.py" "$SRC/$SKILL/examples/deck/index.html" \
    "$SRC/$SKILL/examples/deck/outline.txt" --out "$GUIDE_TMP" --force >/dev/null
  if ! diff -q "$GUIDE_TMP" "$SRC/$SKILL/examples/deck/guia-expositores.html" >/dev/null; then
    rm -f "$GUIDE_TMP"
    echo "!! examples/deck/guia-expositores.html is stale — rerun tools/speaker_guide.py ... --force" >&2
    exit 1
  fi
  rm -f "$GUIDE_TMP"
  echo "==> Checking the catalog is current"
  CATALOG_TMP="$(mktemp -d -p "$SRC/$SKILL" .catalog-check.XXXXXX)"
  trap 'rm -rf "$CATALOG_TMP"' EXIT
  PYTHONDONTWRITEBYTECODE=1 "$PY" "$SRC/$SKILL/tools/build_catalog.py" --out "$CATALOG_TMP" >/dev/null
  if ! diff -rq "$CATALOG_TMP" "$SRC/$SKILL/catalog" >/dev/null; then
    echo "!! catalog/ is stale — run: python3 skills/$SKILL/tools/build_catalog.py" >&2
    exit 1
  fi
  rm -rf "$CATALOG_TMP"

  # Another agent may have edited a file during the checks: record only a tree
  # that is the same before and after them.
  if [[ -n "$KEY" && "$KEY" == "$(tree_key)" ]]; then
    echo "$KEY" >"$VERIFIED"
  fi
fi

for target in "${TARGETS[@]}"; do
  echo "==> $target"
  if [[ ! -d "$target" ]]; then
    echo "    skipped: runtime directory does not exist"
    continue
  fi
  [[ $APPLY -eq 1 ]] && mkdir -p "$target/$SKILL"
  # --delete keeps the runtime an exact mirror, so removed files stop loading.
  rsync "${RSYNC_FLAGS[@]}" --delete "${EXCLUDES[@]/#/--exclude=}" \
    "$SRC/$SKILL/" "$target/$SKILL/"
done

if [[ $APPLY -eq 0 ]]; then
  echo
  echo "DRY RUN complete. Re-run with --apply to write."
fi

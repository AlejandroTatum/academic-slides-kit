#!/usr/bin/env bash
# Write the public tree of a commit, or refuse when it holds private data.
#
#   ./scripts/export_public.sh <new-folder> [commit]     # default commit: HEAD
#
# Private terms come from two files, both required: $REPORT_CONTENT_ROOT/institution/private-terms.txt
# (shared with academic-report-kit) and odd/private-terms.txt of this checkout. One case-insensitive
# extended regular expression per line, "#" starts a comment. Carriage returns and trailing spaces are
# ignored.
# public/ holds what only the kit has: its files take the place of the ones at the root, so the private
# README.md is not published.
# In the front matter of docs/, "owner:" becomes the contributors and "verified:" becomes TBD: that
# commit does not exist in the public history.
# Exit codes: 0 written, 1 private data or a symbolic link found (nothing written), 2 wrong use.

set -euo pipefail
# In the C locale grep does not match accented capitals ("Á" for "á").
export LC_ALL=C.UTF-8

PRIVATE_PATHS=(odd proposals design skills/academic-slides-flow/references/profiles)

fail() { echo "export_public: $1" >&2; exit 2; }

[[ $# -ge 1 ]] || fail "usage: export_public.sh <new-folder> [commit]"
target="$1"; commit="${2:-HEAD}"
[[ ! -e "$target" ]] || fail "$target already exists"
[[ -n "${REPORT_CONTENT_ROOT:-}" ]] || fail "set REPORT_CONTENT_ROOT first"

repo="$(git -C "$(dirname "${BASH_SOURCE[0]}")" rev-parse --show-toplevel)"
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT
for source_file in "$REPORT_CONTENT_ROOT/institution/private-terms.txt" "$repo/odd/private-terms.txt"; do
  [[ -f "$source_file" ]] || fail "missing $source_file: without it nothing can be checked"
  sed -E 's/[[:space:]]+$//' "$source_file" | grep -vE '^[[:space:]]*(#|$)' >> "$work/terms" || fail "$source_file has no terms"
done

# "HEAD:folder" is a tree where PRIVATE_PATHS match nothing: accept only commits.
commit="$(git -C "$repo" rev-parse --verify --quiet "$commit^{commit}")" || fail "${2:-HEAD} is not a commit"
mkdir "$work/tree"
git -C "$repo" archive "$commit" | tar -x -C "$work/tree"
for path in "${PRIVATE_PATHS[@]}"; do rm -rf "${work:?}/tree/$path"; done

cd "$work/tree"
# The searches do not follow a link, and its target is a path of this machine: list only the link.
links="$(find . -type l | sort)"
if [[ -n "$links" ]]; then
  { echo "export_public: symbolic links found, nothing was written:"; echo "$links"; } >&2
  exit 1
fi
[[ -s public/README.md ]] || fail "$commit has no public/README.md: the private README.md would be published"
cp -r public/. .
rm -rf public
# Again, in case public/ brings one of them back.
for path in "${PRIVATE_PATHS[@]}"; do rm -rf "${work:?}/tree/$path"; done
# A file that does not open with front matter is left as it is (the first expression runs to its end).
find . -path './docs/*' -name '*.md' -exec sed -i -E -e '1{/^---$/!{:a;n;ba}}' \
  -e '2,/^---$/{s/^owner: .*/owner: academic-slides-kit contributors/;s/^verified: .*/verified: TBD/}' {} +
# The kit tells its users to keep their own profiles there.
echo "/skills/academic-slides-flow/references/profiles/" >> .gitignore
# grep exits 0 (found) or 1 (nothing found); anything else means nothing was checked.
search() {
  local status=0
  "$@" 2>/dev/null || status=$?
  [[ $status -le 1 ]] || fail "the search for private terms failed (grep exit $status): check the patterns of both files"
}
find . -mindepth 1 > "$work/names"
search grep -rnaiE -f "$work/terms" . > "$work/in-files"
search grep -iE -f "$work/terms" "$work/names" > "$work/in-names"
# Only file and line: the message must not repeat the private text. -a also reads binary files.
found="$( { tr -d '\0' < "$work/in-files" | LC_ALL=C sed -E 's/^([^:]+:[0-9]+):.*/\1/'; cat "$work/in-names"; } | sort -u)"
if [[ -n "$found" ]]; then
  { echo "export_public: private data found, nothing was written:"; echo "$found"; } >&2
  exit 1
fi
echo "Binary files, look at each one:"
# One grep for many files: -L lists those where -I finds no text; empty files are not binary.
# Its exit 1 only says how many it listed, and which case gives it depends on the grep version.
find . -type f -size +0 -exec sh -c 'grep -LI "" "$@" || [ $? -eq 1 ]' _ {} + | sort
cd - >/dev/null
mkdir -p "$(dirname "$target")"
cp -r "$work/tree" "$target"
echo "Written: $target ($(git -C "$repo" rev-parse --short "$commit"))"

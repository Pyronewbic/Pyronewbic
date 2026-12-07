#!/usr/bin/env bash
# Self-check for upstream-prs.sh with gh stubbed. Run: bash .github/scripts/upstream-prs.test.sh
set -euo pipefail

here="$(cd "$(dirname "$0")" && pwd)"
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT
mkdir "$work/bin"

# Stub gh: logs its args, applies the caller's --jq filter to GH_STUB_JSON like real gh, exits GH_STUB_RC.
cat > "$work/bin/gh" <<'EOF'
#!/usr/bin/env bash
printf '%s\n' "$@" > "$GH_STUB_ARGS"
filter=.
while [ $# -gt 0 ]; do [ "$1" = --jq ] && filter="$2"; shift; done
printf '%s' "${GH_STUB_JSON:-[]}" | jq -r "$filter"
exit "${GH_STUB_RC:-0}"
EOF
chmod +x "$work/bin/gh"
export PATH="$work/bin:$PATH" GH_STUB_ARGS="$work/args"

fail() { echo "FAIL: $1" >&2; exit 1; }
readme="$work/README.md"
seed() { printf 'top\n<!-- UPSTREAM:START -->\nold line\n<!-- UPSTREAM:END -->\nbottom\n' > "$readme"; }
pr='[{"repository":{"nameWithOwner":"a/b"},"number":1,"url":"https://github.com/a/b/pull/1","closedAt":"2024-01-02T00:00:00Z","title":"fix <img src=x> [x](y) `z` <!-- UPSTREAM:END --> long\u2026"}]'

# 1. Replaces only the block, excludes own repos, strips HTML and link syntax, ASCII-fies GitHub's truncation ellipsis.
seed
GH_STUB_JSON="$pr" bash "$here/upstream-prs.sh" u "$readme"
grep -qx -- '-user:u' "$work/args" || fail "query does not exclude the user's own repos"
grep -qF '[a/b#1](https://github.com/a/b/pull/1) fix img src=x x(y) z !-- UPSTREAM:END -- long... (2024-01)' "$readme" || fail "line missing or unsanitized"
grep -q 'old line' "$readme" && fail "old line kept"
[ "$(grep -cF '<!-- UPSTREAM:END -->' "$readme")" = 1 ] || fail "title injected a marker"
[ "$(head -1 "$readme")" = top ] && [ "$(tail -1 "$readme")" = bottom ] || fail "text outside markers changed"

# 2. Empty search result leaves the README untouched.
seed; before="$(cat "$readme")"
GH_STUB_JSON='[]' bash "$here/upstream-prs.sh" u "$readme" 2>/dev/null && fail "empty result should exit non-zero"
[ "$(cat "$readme")" = "$before" ] || fail "README changed on empty result"

# 3. gh failure after partial output leaves the README untouched.
GH_STUB_RC=1 GH_STUB_JSON="$pr" bash "$here/upstream-prs.sh" u "$readme" 2>/dev/null && fail "gh failure should exit non-zero"
[ "$(cat "$readme")" = "$before" ] || fail "README changed on gh failure"

# 4. Missing markers is an error.
echo 'no markers' > "$readme"
bash "$here/upstream-prs.sh" u "$readme" 2>/dev/null && fail "missing markers should exit non-zero"

echo "upstream-prs: all checks passed"

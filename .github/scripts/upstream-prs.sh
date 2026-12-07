#!/usr/bin/env bash
# Rewrite the block between the UPSTREAM markers in a README with merged PRs
# the user authored in repos they do not own. Needs gh and GH_TOKEN.
set -euo pipefail

user="${1:?usage: upstream-prs.sh <github-user> [readme]}"
readme="${2:-README.md}"
start='<!-- UPSTREAM:START -->'
end='<!-- UPSTREAM:END -->'

if ! grep -qF "$start" "$readme" || ! grep -qF "$end" "$readme"; then
  echo "upstream-prs: markers missing in $readme" >&2
  exit 1
fi

list="$(mktemp)"
tmp="$(mktemp "${readme}.XXXXXX")"
trap 'rm -f "$list" "$tmp"' EXIT

# Titles are editable by upstream maintainers: strip chars that could open HTML or break link syntax.
gh search prs --author "$user" --merged --limit 100 --sort created --order desc \
  --json repository,number,title,url,closedAt \
  --jq '.[] | "- [\(.repository.nameWithOwner)#\(.number)](\(.url)) \(.title | gsub("[<>\\[\\]`]"; "") | gsub("\u2026"; "...")) (\(.closedAt[:7]))"' \
  -- "-user:$user" > "$list"

# An empty result is more likely an API hiccup than zero PRs; keep the last good list.
if [ ! -s "$list" ]; then
  echo "upstream-prs: search returned nothing, leaving $readme unchanged" >&2
  exit 1
fi

awk -v f="$list" -v s="$start" -v e="$end" '
  index($0, s) { print; while ((getline l < f) > 0) print l; skip = 1; next }
  index($0, e) { skip = 0 }
  !skip
' "$readme" > "$tmp"
mv "$tmp" "$readme"

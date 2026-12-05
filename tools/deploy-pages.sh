#!/usr/bin/env bash
# Publishes the game to the gh-pages branch, which GitHub Pages serves. Only index.html goes out
# (plus an empty .nojekyll): never dbg.html, tests, tools/ or archive/.
set -euo pipefail
cd "$(dirname "$0")/.."
blob=$(git hash-object -w index.html)
empty=$(printf '' | git hash-object -w --stdin)
tree=$(printf '100644 blob %s\tindex.html\n100644 blob %s\t.nojekyll\n' "$blob" "$empty" | git mktree)
parent=$(git rev-parse -q --verify refs/heads/gh-pages || true)
commit=$(git commit-tree "$tree" ${parent:+-p "$parent"} -m "Site: index.html from main $(git rev-parse --short HEAD)")
git update-ref refs/heads/gh-pages "$commit"
git push -q origin gh-pages
echo "gh-pages is now $(git rev-parse --short gh-pages)"

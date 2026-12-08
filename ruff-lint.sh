#!/bin/bash
RUFF="ruff@0.17.6"

if [ "$1" = "--check" ]; then
    uvx "$RUFF" check
elif [ "$1" = "--new" ]; then
    # Fail only on findings this tree adds over the ref in $2. Matched by file,
    # rule and message, so findings that only moved lines are not new.
    [ -n "$2" ] || { echo "usage: $0 --new <base-ref>" >&2; exit 2; }
    set -e
    base=$(cd "$(mktemp -d)" && pwd -P)
    trap 'rm -rf "$base"' EXIT
    git worktree add --quiet --detach "$base/tree" "$2"
    (cd "$base/tree" && uvx "$RUFF" check --exit-zero --output-format json) >"$base/base.json"
    git worktree remove --force "$base/tree"
    uvx "$RUFF" check --exit-zero --output-format json >"$base/head.json"
    python3 - "$base" "$(pwd -P)" <<'EOF'
import json, sys
from collections import Counter
from pathlib import Path

tmp, root = Path(sys.argv[1]), sys.argv[2]
def load(name, prefix):
    rows = json.loads((tmp / name).read_text())
    return [(r["filename"].removeprefix(prefix).lstrip("/"), r["code"], r["message"], r["location"]["row"]) for r in rows]
base = load("base.json", str(tmp / "tree"))
head = load("head.json", root)
added = Counter(r[:3] for r in head) - Counter(r[:3] for r in base)
for (path, code, message), n in sorted(added.items()):
    rows = [r[3] for r in head if r[:3] == (path, code, message)]
    print(f"{path}:{','.join(map(str, rows))}: {code} {message} ({n} new)")
print(f"{sum(added.values())} new ruff findings, {len(base)} on the base, {len(head)} here")
sys.exit(1 if added else 0)
EOF
elif [ "$1" = "--summary" ]; then
    uvx "$RUFF" check --statistics
else
    uvx "$RUFF" check --fix
fi
exit
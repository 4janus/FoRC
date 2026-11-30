#!/bin/bash
# Push this week's FoRC changes to GitHub (4janus/FoRC). The site rebuilds automatically.
# Run from Terminal:  ~/projects/belief/ops/publish.sh
# Approve a blog post first by moving it:  mv blog/drafts/<file>.md blog/published/
set -e
cd "$(dirname "$0")/.."
git add -A
if git diff --cached --quiet; then
  echo "Nothing new to publish."
  exit 0
fi
git commit -m "FoRC update $(date +%Y-%m-%d)"
git push
echo "Pushed. The site updates in about a minute: https://4janus.github.io/FoRC/"

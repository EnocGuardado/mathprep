#!/usr/bin/env bash
# Runs the tests inside the image, then starts it like the homelab does and opens the page.
set -euo pipefail
image=$1
url=http://127.0.0.1:8080

docker run --rm --read-only --tmpfs /tmp -v "$PWD/tests:/app/tests:ro" "$image" \
  python -m unittest discover -t . -s tests

container=$(docker run -d --read-only --tmpfs /tmp -p 127.0.0.1:8080:8080 "$image")
trap 'docker logs "$container"; docker rm -f "$container" >/dev/null' EXIT

page=$(curl -fsS --retry 30 --retry-delay 1 --retry-all-errors "$url/")
grep -q "Solving linear equations" <<<"$page" || { echo "the lesson is missing"; exit 1; }
grep -q 'action="/answer"' <<<"$page" || { echo "the practice problem is missing"; exit 1; }
echo "the page works"

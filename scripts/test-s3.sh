#!/usr/bin/env bash
set -euo pipefail
image=minio/minio@sha256:a861368b3a7ca7ca042749841cb93c2a275462495c2fccf9c3ca301fc25f3437
server=$(docker run --rm -d -p 127.0.0.1::9000 "$image" server /data)
trap 'docker stop "$server" >/dev/null' EXIT
export PAPILIO_TEST_S3_URL="http://$(docker port "$server" 9000/tcp)"
for attempt in {1..60}; do
  if curl -fs "$PAPILIO_TEST_S3_URL/minio/health/ready"; then
    python -I -m pytest --import-mode=importlib "$@"
    exit 0
  fi
  sleep 0.5
done
docker logs "$server"
exit 1

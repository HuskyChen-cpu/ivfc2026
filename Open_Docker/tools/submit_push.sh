#!/usr/bin/env bash
# Tag and push the algorithm image to the official IVFC registry.
#
#   REPO=<邮件里的仓库名> VERSION=team-v1 bash tools/submit_push.sh
#
# Optional non-interactive login:
#   REGISTRY_USER=... REGISTRY_PASSWORD=... REPO=... VERSION=... \
#     bash tools/submit_push.sh
#
# The password is passed via --password-stdin and never written to disk.
set -euo pipefail

IMG="${IMG:-myteam/model:submit-r16-1ch-v1}"
REGISTRY="${REGISTRY:-ivfc-registry.cn-beijing.cr.aliyuncs.com}"
REPO="${REPO:?set REPO to the repository name from the organizer email}"
VERSION="${VERSION:-team-v1}"
TARGET="$REGISTRY/ivfc/$REPO:$VERSION"

echo "[submit-push] image=$IMG"
echo "[submit-push] target=$TARGET"
docker image inspect "$IMG" >/dev/null 2>&1 || {
  echo "missing local image: $IMG" >&2
  exit 2
}

if [[ -n "${REGISTRY_USER:-}" && -n "${REGISTRY_PASSWORD:-}" ]]; then
  printf '%s' "$REGISTRY_PASSWORD" \
    | docker login "$REGISTRY" -u "$REGISTRY_USER" --password-stdin
else
  echo "[submit-push] run 'docker login $REGISTRY' first (or set REGISTRY_USER/REGISTRY_PASSWORD)"
fi

docker tag "$IMG" "$TARGET"
docker push "$TARGET"
echo "[submit-push] pushed $TARGET"
echo "[submit-push] save the digest printed above, then submit it on the IVFC website"

#!/usr/bin/env bash
# Event-driven official image release pipeline (runs on the workstation).
#
# Required env:
#   VERSION       e.g. r70-6ch-v1
#   BUILD_DIR     docker build context directory
#   RELEASE_DIR   evidence/output directory
#   IMAGE         local image tag, e.g. myteam/model:submit-r70-6ch-v1
#   REPO          registry image ref (without alias expansion)
# Optional env:
#   TASK_WATCH    path to task_watch.py (default /tmp/task_watch.py)
#   SIM_IMAGE     environment image (default autocar-environment:autopilot-basic-v3)
#   CONTROLLER_DIR default /home/root1/桌面/autocar/Open_Docker
#
# No shell sleep polling: process exits and file readiness are detected by
# task_watch.py (pidfd + inotify), and container model readiness is awaited
# inside the container via task_watch waitfile on /tmp/model_service.log
# (up to 900 s), followed by `task_watch waithttp` on /health.
set -uo pipefail
: "${VERSION:?VERSION required}"
: "${BUILD_DIR:?BUILD_DIR required}"
: "${RELEASE_DIR:?RELEASE_DIR required}"
: "${IMAGE:?IMAGE required}"
: "${REPO:?REPO required}"
TW="${TASK_WATCH:-/tmp/task_watch.py}"
SIM_IMAGE="${SIM_IMAGE:-autocar-environment:autopilot-basic-v3}"
CONTROLLER_DIR="${CONTROLLER_DIR:-/home/root1/桌面/autocar/Open_Docker}"
REL="$RELEASE_DIR"
mkdir -p "$REL"
rm -f "$REL/AUTO_PIPELINE_DONE" "$REL/build_rc.txt" "$REL/build_times.txt" \
      "$REL/push.log" "$REL/archive.log" "$REL/health_status.txt" \
      "$REL/sdk_check_rc.txt" "$REL/check_only_times.txt" "$REL/$VERSION.tar" \
      "$REL/$VERSION.tar.sha256" "$REL/model_ready.log" "$REL/health.txt" \
      "$REL/model_service.log" "$REL/model_service_cp.log" \
      "$REL/docker_logs.txt" "$REL/container_state.txt"
echo "PIPELINE_START $(date -Is) version=$VERSION" > "$REL/pipeline.log"
cd "$BUILD_DIR" || { echo "DONE rc=90" > "$REL/AUTO_PIPELINE_DONE"; exit 90; }
START=$(date -Is)
echo "BUILD_START=$START" > "$REL/build_times.txt"
echo "START $(date '+%F %T')" > "$REL/build.log"
docker build --network=host -t "$IMAGE" . >> "$REL/build.log" 2>&1
BRC=$?
END=$(date -Is)
{
  echo "BUILD_END=$END"
  echo "BUILD_RC=$BRC"
} >> "$REL/build_times.txt"
echo "$BRC" > "$REL/build_rc.txt"
if [ "$BRC" -ne 0 ]; then
  echo "DONE rc=$BRC" > "$REL/AUTO_PIPELINE_DONE"
  exit "$BRC"
fi
echo "BUILD_OK $(date -Is)" >> "$REL/pipeline.log"
docker image inspect "$IMAGE" --format '{{.Id}} {{.Size}}' > "$REL/image_id.txt" 2>&1

(
  echo "PUSH_START $(date '+%F %T')" > "$REL/push.log"
  docker tag "$IMAGE" "$REPO" >> "$REL/push.log" 2>&1
  rc_tag=$?
  if [ "$rc_tag" -ne 0 ]; then
    echo "PUSH_RC=$rc_tag PUSH_END=$(date '+%F %T')" >> "$REL/push.log"
    exit "$rc_tag"
  fi
  attempt=1
  rc=1
  while [ "$attempt" -le 12 ]; do
    echo "PUSH_ATTEMPT=$attempt START=$(date '+%F %T')" >> "$REL/push.log"
    docker push "$REPO" >> "$REL/push.log" 2>&1
    rc=$?
    if [ "$rc" -eq 0 ]; then
      break
    fi
    echo "PUSH_ATTEMPT=$attempt FAILED rc=$rc $(date '+%F %T')" >> "$REL/push.log"
    attempt=$((attempt + 1))
  done
  echo "PUSH_RC=$rc PUSH_END=$(date '+%F %T')" >> "$REL/push.log"
  exit "$rc"
) &
PUSH_PID=$!
(
  echo "START $(date '+%F %T')" > "$REL/archive.log"
  docker save -o "$REL/$VERSION.tar" "$IMAGE" >> "$REL/archive.log" 2>&1
  rc=$?
  if [ "$rc" -eq 0 ]; then
    ls -l "$REL/$VERSION.tar" >> "$REL/archive.log" 2>&1
    sha256sum "$REL/$VERSION.tar" > "$REL/$VERSION.tar.sha256"
    sha256sum -c "$REL/$VERSION.tar.sha256" >> "$REL/archive.log" 2>&1
    docker load -i "$REL/$VERSION.tar" > "$REL/load.log" 2>&1
    cat "$REL/load.log" >> "$REL/archive.log"
    echo "loaded_id=$(docker image inspect "$IMAGE" --format '{{.Id}}')" >> "$REL/archive.log"
    echo "ARCHIVE_RC=0 $(date '+%F %T')" >> "$REL/archive.log"
  else
    echo "ARCHIVE_RC=$rc $(date '+%F %T')" >> "$REL/archive.log"
  fi
  exit "$rc"
) &
ARCH_PID=$!
python3 "$TW" waitpid --pid "$PUSH_PID" --timeout 3600
wait "$PUSH_PID"; PRC=$?
python3 "$TW" waitpid --pid "$ARCH_PID" --timeout 3600
wait "$ARCH_PID"; ARC=$?
echo "PUSH_RC=$PRC ARCHIVE_RC=$ARC $(date -Is)" >> "$REL/pipeline.log"
if [ "$PRC" -ne 0 ] || [ "$ARC" -ne 0 ]; then
  echo "DONE rc=push$PRC-archive$ARC" > "$REL/AUTO_PIPELINE_DONE"
  exit 1
fi

CONTAINER="submit-${VERSION%%-*}-selfcheck"
capture_health_diagnostics() {
  docker inspect -f 'RUNNING={{.State.Running}} STATUS={{.State.Status}} EXIT={{.State.ExitCode}}' \
    "$CONTAINER" > "$REL/container_state.txt" 2>&1 || true
  docker logs "$CONTAINER" > "$REL/docker_logs.txt" 2>&1 || true
  rm -f "$REL/model_service.log"
  docker cp "$CONTAINER:/tmp/model_service.log" "$REL/model_service.log" \
    > "$REL/model_service_cp.log" 2>&1 || {
    : > "$REL/model_service.log"
    docker exec "$CONTAINER" tail -500 /tmp/model_service.log \
      > "$REL/model_service.log" 2>&1 || true
  }
}
docker rm -f "$CONTAINER" >/dev/null 2>&1 || true
echo "SELFCHECK_START=$(date -Is)" > "$REL/selfcheck_runner.log"
docker run -d --gpus all --name "$CONTAINER" -e IVFC_MODEL_PERIOD_STEPS=1 "$IMAGE" > "$REL/container.log" 2>&1
RUN_RC=$?
echo "RUN_RC=$RUN_RC" >> "$REL/selfcheck_runner.log"
if [ "$RUN_RC" -ne 0 ]; then
  echo "DONE rc=selfcheck_run$RUN_RC" > "$REL/AUTO_PIPELINE_DONE"
  exit 1
fi
docker cp "$TW" "$CONTAINER:/tmp/task_watch.py" >> "$REL/selfcheck_runner.log" 2>&1
T0=$(date -Is); T0S=$(date +%s)
docker exec "$CONTAINER" python3 /tmp/task_watch.py waitfile \
  --file /tmp/model_service.log --pattern 'listening on 0\.0\.0\.0:50052' \
  --timeout 900 > "$REL/model_ready.log" 2>&1
WAIT_RC=$?
if [ "$WAIT_RC" -ne 0 ]; then
  capture_health_diagnostics
fi
# Readiness probe via task_watch waithttp (event-driven HTTP check; requires
# the current tools/task_watch.py uploaded alongside this script).
docker exec "$CONTAINER" python3 /tmp/task_watch.py waithttp \
  --url 'http://127.0.0.1:50052/health' --pattern '.' \
  --timeout 120 > "$REL/health.txt" 2>&1
HTTP_RC=$?
T1=$(date -Is); T1S=$(date +%s)
if [ "$HTTP_RC" -ne 0 ]; then
  if [ "$WAIT_RC" -eq 0 ]; then
    capture_health_diagnostics
  fi
  {
    echo "HEALTH_OK=0"
    echo "HEALTH_POLL_START=$T0"
    echo "HEALTH_TIME=$T1"
    echo "HEALTH_WAIT_S=$((T1S-T0S))"
    echo "HEALTH_WAITFILE_RC=$WAIT_RC"
    echo "HEALTH_HTTP_RC=$HTTP_RC"
  } > "$REL/health_status.txt"
  docker rm -f "$CONTAINER" >> "$REL/container_rm.log" 2>&1 || true
  echo "DONE rc=health$HTTP_RC" > "$REL/AUTO_PIPELINE_DONE"
  exit 1
fi
{
  echo "HEALTH_OK=1"
  echo "HEALTH_POLL_START=$T0"
  echo "HEALTH_TIME=$T1"
  echo "HEALTH_WAIT_S=$((T1S-T0S))"
  echo "HEALTH_WAITFILE_RC=$WAIT_RC"
  echo "HEALTH_HTTP_RC=$HTTP_RC"
} > "$REL/health_status.txt"
C0=$(date -Is); C0S=$(date +%s)
docker exec "$CONTAINER" python -m sdk.check_client --endpoint 127.0.0.1:50051 --step-timeout 60 > "$REL/sdk_check.log" 2>&1
CRC=$?
C1=$(date -Is); C1S=$(date +%s)
echo "$CRC" > "$REL/sdk_check_rc.txt"
{
  echo "CHECK_START=$C0"
  echo "CHECK_END=$C1"
  echo "CHECK_DURATION_S=$((C1S-C0S))"
  echo "CHECK_RC=$CRC"
  echo "SELFCHECK_END=$(date -Is)"
} >> "$REL/selfcheck_runner.log"
docker rm -f "$CONTAINER" >> "$REL/container_rm.log" 2>&1 || true
echo "SELFCHECK_RC=$CRC $(date -Is)" >> "$REL/pipeline.log"
if [ "$CRC" -ne 0 ]; then
  echo "DONE rc=selfcheck$CRC" > "$REL/AUTO_PIPELINE_DONE"
  exit 1
fi

rm -rf "$REL/check_only"
cd "$CONTROLLER_DIR" || { echo "DONE rc=91" > "$REL/AUTO_PIPELINE_DONE"; exit 91; }
export IVFC_AUTOPILOT_COLLECT=0
echo "CHECKONLY_START=$(date -Is)" > "$REL/check_only_times.txt"
python3 controller.py \
  --environment-image "$SIM_IMAGE" \
  --agent-image "$IMAGE" \
  --agent-gpu 0 --sim-gpu 0 --agent-cpus 8 --agent-memory 20g \
  --check-only --startup-timeout 300 --no-open-browser \
  --output "$REL/check_only" > "$REL/check_only.log" 2>&1
CKRC=$?
CK_END=$(date -Is)
{
  echo "CHECKONLY_END=$CK_END"
  echo "CONTROLLER_RC=$CKRC"
} >> "$REL/check_only_times.txt"
echo "CHECKONLY_RC=$CKRC $(date -Is)" >> "$REL/pipeline.log"
echo "DONE rc=$CKRC" > "$REL/AUTO_PIPELINE_DONE"
exit "$CKRC"

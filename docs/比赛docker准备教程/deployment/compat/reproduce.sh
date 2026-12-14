#!/usr/bin/env bash
# Run on HOST from any directory. Creates only dedicated experiment containers.
set -euo pipefail
TASK_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
TASK_ASSETS="$TASK_ROOT/deployment/compat"
TASK_OUTPUT="${TASK_OUTPUT:-$TASK_ASSETS/reproduced}"
TASK_CANDIDATE="${TASK_CANDIDATE:-vad-sdk-compat-reproduce}"
TASK_BASELINE="${TASK_BASELINE:-vad-sdk-baseline-reproduce}"
TASK_CHECK="${TASK_CHECK:-vad-sdk-check-reproduce}"
TASK_PY=/root/miniconda3/envs/b2d_zoo/bin/python
TASK_ENV=ivfc-registry.cn-beijing.cr.aliyuncs.com/ivfc/ivfc:environment-public-v20261026
mkdir -p "$TASK_OUTPUT" "$TASK_ASSETS/wheels"
for name in "$TASK_CANDIDATE" "$TASK_BASELINE" "$TASK_CHECK"; do
  if docker container inspect "$name" >/dev/null 2>&1; then
    echo "Container already exists: $name. Set another TASK_* name; no containers removed." >&2
    exit 1
  fi
done
# 13: Create isolated experiment and baseline. Never access vad-base-v1 here.
for name in "$TASK_CANDIDATE" "$TASK_BASELINE"; do
  docker run -d --name "$name" --gpus device=0 --shm-size=1g --network none \
    --entrypoint /bin/bash vad_base:v1 -lc 'exec sleep infinity'
  docker exec "$name" mkdir -p /opt/ivfc
  docker cp "$TASK_ROOT/sdk" "$name:/opt/ivfc/"
  for asset in probe_agent.py compare_runner.py patch_requirements.py check_environment.py; do
    docker cp "$TASK_ASSETS/$asset" "$name:/opt/ivfc/$asset"
  done
done
# 14: Obtain cp38 wheel on host; candidate container remains offline.
python3 -m pip download --only-binary=:all: --platform manylinux2014_x86_64 \
  --python-version 38 --implementation cp --abi cp38 --no-deps \
  numpy==1.23.5 -d "$TASK_ASSETS/wheels"
docker cp "$TASK_ASSETS/wheels" "$TASK_CANDIDATE:/opt/ivfc/"
docker exec "$TASK_CANDIDATE" "$TASK_PY" -m pip install --no-index --no-deps \
  --find-links=/opt/ivfc/wheels numpy==1.23.5
# Expected conflict at this stage; record it explicitly.
docker exec "$TASK_CANDIDATE" "$TASK_PY" -m pip check > "$TASK_OUTPUT/pip-before.txt" 2>&1 || true
# 15: Change SOURCE dependency then formally regenerate metadata, no CUDA rebuild.
docker exec "$TASK_CANDIDATE" "$TASK_PY" /opt/ivfc/patch_requirements.py
docker exec -w /root/Bench2DriveZoo "$TASK_CANDIDATE" "$TASK_PY" setup.py egg_info \
  > "$TASK_OUTPUT/egg-info.log" 2>&1
docker exec "$TASK_CANDIDATE" "$TASK_PY" -m pip check > "$TASK_OUTPUT/pip-check.txt"
docker exec -w /opt/ivfc "$TASK_CANDIDATE" "$TASK_PY" /opt/ivfc/check_environment.py \
  > "$TASK_OUTPUT/environment-check.json"
# 16: Official SDK client -> single-process SDK + REAL VAD model, synthetic inputs.
docker exec -d -w /root/Bench2DriveZoo -e PYTHONPATH=/opt/ivfc:/root/Bench2DriveZoo \
  "$TASK_CANDIDATE" bash -lc \
  'exec /root/miniconda3/envs/b2d_zoo/bin/python -u -m sdk.server --agent /opt/ivfc/probe_agent.py --listen 0.0.0.0:50051 > /opt/ivfc/probe-server.log 2>&1'
docker run --name "$TASK_CHECK" --network "container:$TASK_CANDIDATE" --entrypoint python \
  "$TASK_ENV" -m sdk.check_client --endpoint 127.0.0.1:50051 \
  --startup-timeout 180 --step-timeout 120 > "$TASK_OUTPUT/official-check.json"
docker cp "$TASK_CANDIDATE:/opt/ivfc/probe-server.log" "$TASK_OUTPUT/probe-server.log"
docker cp "$TASK_CANDIDATE:/opt/ivfc/probe-results.json" "$TASK_OUTPUT/probe-results.json"
# Release server process before the comparison.
docker stop "$TASK_CANDIDATE"
docker start "$TASK_CANDIDATE"
# 17: Equal seeded nonzero images, original vs candidate NumPy.
for name in "$TASK_BASELINE" "$TASK_CANDIDATE"; do
  docker exec -w /root/Bench2DriveZoo -e PYTHONPATH=/opt/ivfc:/root/Bench2DriveZoo \
    "$name" "$TASK_PY" -u /opt/ivfc/compare_runner.py > "$TASK_OUTPUT/$name.log" 2>&1
  docker cp "$name:/opt/ivfc/comparison.json" "$TASK_OUTPUT/$name.json"
done
python3 - "$TASK_OUTPUT/$TASK_BASELINE.json" "$TASK_OUTPUT/$TASK_CANDIDATE.json" <<'PY'
import json, math, sys

def flatten(a):
    if isinstance(a,list):
        for x in a: yield from flatten(x)
    else: yield a
x=list(flatten(json.load(open(sys.argv[1]))['predictions']))
y=list(flatten(json.load(open(sys.argv[2]))['predictions']))
assert len(x)==len(y)==432
assert all(math.isfinite(v) for v in x+y)
passed=all(abs(a-b)<=1e-5+1e-5*abs(b) for a,b in zip(x,y))
print(json.dumps({'values':len(x),'max_abs_difference':max(abs(a-b) for a,b in zip(x,y)),
                  'allclose':passed},indent=2))
assert passed
PY
docker stop "$TASK_CANDIDATE" "$TASK_BASELINE"
echo "Complete. Dedicated containers retained, stopped; reports: $TASK_OUTPUT"

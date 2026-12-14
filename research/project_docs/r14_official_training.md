# r14 official 1ch AutoMoT LoRA

## Data

- Source: all `status=ok` cases from `rotate_lean_*` batches (remote workstation +
  local `rotate_lean_local*` batches staged on the workstation).
- Deduplicated by `case_id` (richest feature copy wins).
- Output JSONL: `/home/root1/桌面/autocar/Open_Docker/sft_data/r14_official.jsonl`
- Features: `/home/root1/桌面/autocar/Open_Docker/sft_data/r14_official_features/<case>/`
  (every `bev_feature` is an absolute path).
- 1791 rows / 37 cases; scenes S1=340, S2=532, S3=186, S7=305, S8=120, news8=308.
- Fixed case-level split (never frame-level):
  - train: 34 cases / 1622 rows
  - val: `S1-0081`, `S2-0033`, `S7-0081` / 169 rows
- Every `.pt` validated: `bev_grid=(1,256,256)` `lidar_occupancy`,
  `history_rgb=(4,3,256,512)` uint8, no NaN, no all-zero frame.
  Nonzero lidar fraction: min 0.004868 / mean 0.021818 / max 0.063980.
- `spatial_route_points` (20x2, ego) rebuilt from `expert.jsonl` +
  `runtime_route.xml` with the r13 projection/sampling logic (35 m horizon).
- No `stuck` / `failed` case is included (`results.tsv status=ok` only).

## Config

`third_party/AutoMoT-release/train/configs/ivfc_sft_r14_official.yaml`

- `bev_channels: 1`, `bev_real_forward: true`, `export_bev_adapter: false`
  (official 1ch BEV is frozen and unchanged, so it does not need exporting).
- official checkpoint + `init_lora: ""`;
- LoRA rank16/alpha32 on AE attention projections only;
- `freeze_ue/ae/base: true`, so trainable = 7,741,440 LoRA params;
- batch 1 x grad_accum 16, lr 1.5e-5, 1 epoch, max_length 2048;
- `save_steps/val_steps: 10` optimizer steps.

## Important script fix

`ivfc_sft.py` previously discarded the official checkpoint's 1146
`bev_encoder.*` tensors (`unexpected`) and built a random `IVFCBEVEncoderAdapter`.
`load_official_bev_state()` now loads them into
`model.ivfc_bev_adapter.backbone` when `init_lora` is empty. Smoke log confirms:

```
[ivfc_sft] 官方 BEV encoder 权重: loaded=1146/1146 missing=0 unexpected=0
```

## Reproduce

```bash
# 1ch features + full index (run on workstation)
source ~/anaconda3/etc/profile.d/conda.sh && conda activate ivfc-model
cd /home/root1/桌面/autocar/Open_Docker
python tools/r14_build_dataset.py \
  --data-root /media/root1/3b683efe-17ed-4ba0-86a6-7e4e1bbe8e71/tmp/datasets/autopilot_collect \
  --data-root /media/root1/3b683efe-17ed-4ba0-86a6-7e4e1bbe8e71/tmp/datasets/autopilot_collect/r14_local_sync/autopilot_collect/runs \
  --out sft_data/r14_official.jsonl \
  --features-out sft_data/r14_official_features \
  --val-cases S1-0081,S2-0033,S7-0081 \
  --check-pt

# smoke (6 rows / 3 cases)
python -u train/ivfc_sft.py --config train/configs/ivfc_sft_r14_smoke2.yaml

# full training, detached
cd third_party/AutoMoT-release
bash ../../tools/r14_train.sh
# or:
setsid -f bash ../../tools/r14_train.sh > /tmp/opencode/r14_train.log 2>&1 < /dev/null
```

`tools/r14_train.sh` sets the required offline env:
`HF_HOME=/media/.../ws_offload/hf_cache`, `HF_HUB_OFFLINE=1`, and
`PYTHONPATH=<Open_Docker>/carla_stub`.

## Smoke result (official BEV)

- official BEV loaded 1146/1146, 1ch adapter plan
  `original_in_channels=1 -> input_channels=1`, feature `(1,1512,8,8)` bf16 finite.
- peak GPU allocated: 12.58 GiB; no OOM.
- val n=2 ce=5.3882 l1=0.3336 loss=8.9899 (step 2).

## Full run result

- Command: `setsid -f bash tools/r14_train.sh > /tmp/opencode/r14_train.log 2>&1 < /dev/null`
- 1 epoch, 1791 micro-batches, 112 optimizer steps, ~23 min on RTX 3090.
- Peak allocated: 12.58 GiB (13510334976 bytes); no OOM.
- Validation (169 rows, 3 cases), all finite, monotonically improving:
  - step 10: ce=7.0000 l1=0.4902 loss=11.1696
  - step 50: ce=5.9258 l1=0.4636 loss=9.9119
  - step 100: ce=5.1163 l1=0.4313 loss=8.9363
  - epoch end: ce=5.0617 l1=0.4360 loss=8.8841
- Final output: `sft_out_r14_official/final/adapter_model.safetensors`
  (288 LoRA tensors, 15 MB; no BEV adapter, as configured).
- Route/traj heads and BEV are frozen by `freeze_ae/freeze_base: true`; the
  route L1 component stays ~3.39 and only the LoRA/CE path improves. To adapt
  route/traj heads, a follow-up must explicitly unfreeze them (not r14).

## Caveats

- Class-weight substring mapping only matched `turn`/`stop`; current decision
  tokens use `accelerate`/`constant`, so `straight`/`slow` weights are inert
  (warning in log; CE is unweighted for those samples).
- `third_party/` is in `.gitignore`; the r14 config and patched `ivfc_sft.py`
  are present in the working tree but will not show in `git status`.

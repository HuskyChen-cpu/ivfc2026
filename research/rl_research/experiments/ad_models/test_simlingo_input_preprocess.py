#!/usr/bin/env python3
"""CPU-only SimLingo input-preprocess shape check.

SimLingo's agent:
  * JPEG20 encodes/decodes the camera image;
  * BGR -> RGB;
  * removes 4.8/16 of the bottom (30%);
  * runs InternVL2 dynamic_preprocess(image_size=448, max_num=2).

For both fixed-rig 1600x900 and training 1024x512, the 30% crop gives an
aspect ratio ~2.5-2.9; dynamic_preprocess picks (2,1) -> 896x448, 2 tiles.
So the tensor shape is compatible. FOV is not: fixed-rig front FOV 64.56 vs
SimLingo 110; resize/crop cannot widen it.

No CARLA, no GPU, no weights.
"""
from __future__ import annotations

import math
from pathlib import Path

ROOT = Path("/home/husky/IdeaProjects/ivfc2026/PCLA/pcla_agents/simlingo")
AGENT = ROOT / "agent_simlingo.py"
UTILS = ROOT / "internvl2_utils.py"
DATASET_BASE = ROOT / "simlingo_training/dataloader/dataset_base.py"
RIG = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker/sdk/ivfc_mkz_scene0061_rig.json")


def closest_ratio(aspect: float, max_num: int = 2, image_size: int = 448,
                  width: int = 1, height: int = 1) -> tuple[int, int]:
    ratios = sorted(
        {(i, j) for n in range(1, max_num + 1)
         for i in range(1, n + 1) for j in range(1, n + 1)
         if 1 <= i * j <= max_num},
        key=lambda x: x[0] * x[1],
    )
    best_diff = float("inf")
    best = (1, 1)
    area = width * height
    for ratio in ratios:
        diff = abs(aspect - ratio[0] / ratio[1])
        if diff < best_diff:
            best_diff = diff
            best = ratio
        elif diff == best_diff and area > 0.5 * image_size * image_size * ratio[0] * ratio[1]:
            best = ratio
    return best


def main() -> None:
    agent = AGENT.read_text()
    utils = UTILS.read_text()
    dataset_base = DATASET_BASE.read_text()
    rig = __import__("json").loads(RIG.read_text())
    fixed_front = float(rig["sensors"]["CAM_FRONT"]["camera"]["fov_only"]["attributes"]["fov"])

    assert "cv2.imencode('.jpg', camera)" in agent
    assert "cv2.cvtColor(camera, cv2.COLOR_BGR2RGB)" in agent
    assert "rgb_pos = rgb_pos[:int(rgb_pos.shape[0] - (rgb_pos.shape[0] * 4.8) // 16), :, :]" in agent
    assert "images_i[:int(images_i.shape[0] - (images_i.shape[0] * 4.8) // 16), :, :]" in dataset_base
    assert "dynamic_preprocess(image, image_size=448, use_thumbnail=self.cfg.model.vision_model.use_global_img, max_num=2)" in agent
    assert "use_global_img: bool = False" in (ROOT / "simlingo_training/config.py").read_text()

    # 30% bottom crop.
    fixed = (1600, 900)
    train = (1024, 512)
    fixed_crop = (fixed[0], int(fixed[1] - (fixed[1] * 4.8) // 16))
    train_crop = (train[0], int(train[1] - (train[1] * 4.8) // 16))

    f_aspect = fixed_crop[0] / fixed_crop[1]
    t_aspect = train_crop[0] / train_crop[1]
    f_ratio = closest_ratio(f_aspect, 2, 448, *fixed_crop)
    t_ratio = closest_ratio(t_aspect, 2, 448, *train_crop)
    assert fixed_crop == (1600, 630) and train_crop == (1024, 359)
    assert f_ratio == (2, 1) and t_ratio == (2, 1)
    assert f_ratio[0] * 448 == 896 and f_ratio[1] * 448 == 448
    assert f_ratio[0] * f_ratio[1] == 2

    # FOV is unchanged by resize/crop.
    assert abs(fixed_front - 64.561) < 0.1
    assert fixed_front < 110

    print("OK: SimLingo input preprocessing (CPU only).")
    print(f"  fixed 1600x900 -> crop 30% -> {fixed_crop[0]}x{fixed_crop[1]} -> {f_ratio[0]}x{f_ratio[1]} tiles = 896x448 (2 tiles)")
    print(f"  train 1024x512 -> crop 30% -> {train_crop[0]}x{train_crop[1]} -> {t_ratio[0]}x{t_ratio[1]} tiles = 896x448 (2 tiles)")
    print("  shape compatible; FOV remains 64.56 vs 110 -> resize cannot fix")


if __name__ == "__main__":
    main()

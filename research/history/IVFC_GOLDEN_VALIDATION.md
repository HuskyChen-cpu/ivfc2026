# IVFC 固定「黄金验证集」定义

> 目的：让 r8/r9/r10… 的 Val CE/L1 可横比。验证 case 固定不变，永不参与训练。
> 机器可读版本：`Open_Docker/tools/golden_val_cases.json`（`cli_cases` 字段可直接给 `--golden-val-cases`）。

## 固定名单

| slot | case_id | 场景 | 当前数据 | 选择依据 |
|---|---|---|---|---|
| 直行 | **S2-0035** | cut_in_merge | r7/r8 均有 | 100% straight 决策、无左右转，74 帧 |
| 左转 | **S1-0114** | unprotected_left_turn | r7/r8 均有 | 95.5% left 决策，376 帧 |
| 换道/汇入 | **S2-0024** | cut_in_merge | r7/r8 均有 | 27.7% right 决策，65 帧（右侧汇入） |
| 天气长尾 | **S3-0011** | weather_lighting_challenge | r7/r8 均有 | stop/slow 组合多，23 帧 |
| 红绿灯 | **S6-0001** | traffic_light | **尚未采集**（采集队列第 45/72 起） | 清单存在；采到后自动生效 |
| 行人 | **null** | — | 官方 catalog 行人 case = **0 个** | 不伪造；若后续出现真实行人 case 再补 |

**当前有效验证集 = 4 个 case**（S2-0035 / S1-0114 / S2-0024 / S3-0011），
两轮共有，可直接横比。S6-0001 采到后变 5 个。

## 使用方式（r9 起）

```bash
# 命令行
python train/ivfc_sft.py --config <cfg> \
  --golden-val-cases S2-0035,S1-0114,S2-0024,S3-0011,S6-0001

# 或 YAML
golden_val_cases: "S2-0035,S1-0114,S2-0024,S3-0011,S6-0001"
```

规则：
- golden 列表与当前数据取交集；缺失的 case 只警告（如现在的 S6-0001），不报错、不伪造
- golden 优先于 `--val-num-cases`；两者同给时忽略后者并打印说明
- 验证日志带 `golden=true` 标记；名单写入输出目录 `sft_args.json` / `golden_val.json`
- 这 4/5 个 case 从训练集剔除

## 为什么不能再用随机验证集

- r7 验证集：S1-0093 / S1-0126 / S2-0143（train 2231 / val 254，val CE 0.569）
- r8 验证集：S1-0011 / S1-0083 / S2-0011（train 3565 / val 183）
- 两轮验证 case 不同 → val CE 无法横比，无法区分「模型变好」还是「题变简单/变难」

## 口径说明

- r7 的 val CE 0.569 是在旧随机验证集上得到的，作为「健康泛化」的参考值保留；
  后续轮次统一在黄金集上重算，r7/r8 的旧 val CE **不与黄金集数值横比**。
- 官方 catalog 分类：unprotected_left_turn 18 / cut_in_merge 18 / weather 18 / traffic_light 18，**行人 0**。
- 红绿灯 case 为 S6 代理场景（非真正挑战性路口），记录时不夸大为真实对抗场景。

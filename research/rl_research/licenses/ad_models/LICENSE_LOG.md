# 许可证记录（AD 模型/环境）

更新：2026-12-11  
原则：公开代码 ≠ 可商用；公开权重 ≠ 可再分发；数据集许可证单独看。

| 资产 | 许可证 | 结论/注意 |
|---|---|---|
| TransFuser / TransFuser++ | MIT（仓库） | 代码可用；AWS 预训练权重的单独条款未逐字核对，商用前确认 |
| LEAD / TFv6 | MIT | 代码/权重（HF）按仓库 license；数据 `lead-123d` 需看 HF 数据卡 |
| InterFuser | Apache-2.0 | 可用；权重为作者临时链接，商用前确认 |
| Think2Drive | 官方未公开；Bench2Drive 数据 CC-BY-NC-ND | **不要用 B2D 数据做衍生/再分发**；CaRL 复现代码另看 Civil-M |
| LMDrive | 代码 Apache-2.0；数据 CC BY-NC 4.0 | 数据非商用；7B 权重看 HF 模型卡 |
| Senna | Apache-2.0 | 代码/权重；nuScenes 数据另有条款 |
| Hydra-MDP | 无 LICENSE；代码/权重未发布 | **不要使用** |
| VAD | Apache-2.0 | 代码可用；nuScenes/B2D 数据各自条款 |
| SparseDrive | MIT | 代码可用；nuScenes 数据条款 |
| DriveLM | Apache-2.0；语言数据 CC BY-NC-SA | 语言数据非商用/相同方式共享；nuScenes/CARLA 数据各自条款 |
| ORION | Apache-2.0 | 代码/权重；Chat-B2D 数据看 HF 数据卡 |
| SimLingo | Apache-2.0 | 代码/权重/数据（HF）分别确认；数据基于 PDM-Lite 采集 |
| **CaRL** | **Civil-M**（MIT + Civil Clause v1） | 研究可用；衍生作品必须保留 civil clause；禁止武器/被授权对人员使用武力的实体 |
| **MindDrive** | Apache-2.0；B2D 数据 CC-BY-NC-ND | 代码可用；B2D 数据禁衍生/再分发；权重看 HF 模型卡 |
| **PlanT** | MIT | 代码/权重可用；CARLA 0.9.10 旧栈；数据/权重单独确认 |
| Roach | CC-BY-NC 4.0 | **非商用**；不适合最终提交资产 |
| CIRL | 无现代官方仓库 | 仅历史；不要引用旧 TF 复现为官方 |
| gym-carla | MIT | 代码可用；CARLA 0.9.6 |
| Leaderboard | MIT | 代码可用；赛事数据/地图另有条款 |
| ScenarioRunner | MIT | 代码可用；v0.9.16 |
| **Bench2Drive / Bench2DriveZoo** | **CC-BY-NC-ND**（数据集/benchmark）；Zoo NOASSERTION | **禁止衍生作品**；只做评测对照，不要混入训练/再分发 |
| PDM-Lite | Apache-2.0（DriveLM）/ MIT（carla_garage） | 可用；具体子目录版权确认 |
| CARLA 本体 | MIT（代码）/ CC-BY（资产） | 仿真器本身可用；UE5 另有条款 |

## 关键红线

1. **Bench2Drive**：CC-BY-NC-ND，不能改造/再分发；只能评测/研究。
2. **Roach**：CC-BY-NC，非商用。
3. **CaRL**：Civil-M，衍生作品需带 civil clause；不能用于武器/被授权对人员使用武力的实体。
4. **LMDrive/DriveLM 数据**：CC BY-NC / CC BY-NC-SA，非商用；语言数据有 share-alike。
5. **权重**：即使代码 MIT/Apache，HF 权重可能有单独模型卡条款；下载前读 model card。

## 参考

- CaRL LICENSE：<https://github.com/autonomousvision/CaRL/blob/main/LICENSE>
- Bench2Drive LICENSE：<https://github.com/Thinklab-SJTU/Bench2Drive/blob/0.0.4/LICENSE>
- Roach LICENSE：<https://github.com/zhejz/carla-roach/blob/main/LICENSE>
- DriveLM LICENSE：<https://github.com/OpenDriveLab/DriveLM/blob/main/LICENSE>
- SimLingo LICENSE：<https://github.com/RenzKa/simlingo/blob/main/LICENSE>
- ORION LICENSE：<https://github.com/xiaomi-mlab/Orion/blob/main/LICENSE>

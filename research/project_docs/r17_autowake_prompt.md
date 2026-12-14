# r17 自动唤醒检查清单（当前口径）

每次醒来先只读检查，确认空闲且上一实验完成，再启动下一步，绝不重复启动。

```bash
# 1) 远端进程 / GPU / 输出
ssh root1@192.168.50.2 'ps -eo pid,etime,args | grep -E "[i]vfc_sft|[r]emote_model_service.py"; \
  nvidia-smi --query-gpu=memory.used,utilization.gpu --format=csv,noheader; \
  ls -lh /home/root1/桌面/autocar/Open_Docker/sft_out_r17_*/final 2>/dev/null | tail'

# 2) 当前实验日志
tail -40 /tmp/opencode/r17_e1_train.log

# 3) 若训练已结束、final 存在，跑 L2 suite（一次只跑一个）
cd /home/husky/IdeaProjects/ivfc2026/Open_Docker
ADAPTER=/home/root1/桌面/autocar/Open_Docker/sft_out_r17_e1_lowlr_cosine/final \
HEAD=/home/root1/桌面/autocar/Open_Docker/sft_out_r17_e1_lowlr_cosine/final/head_params.safetensors \
TAG=e1 bash tools/r17_l2_suite.sh
```

判定（L2 九场景，`S5-0004` 允许失败）：

- `passed_count >= 8` -> 通过，停止并汇报。
- `5 <= passed_count <= 7` -> 及格，继续下一个单变量策略。
- `< 5` -> 不及格，先查数据/输入/闭环，不盲目加训练。
- 任何 case 有 collision 或异常刹车（safety>1000 或 brake>=0.9 连续>=400 帧）不算 passed。
- 连续 2 个实验 `passed_count` 无改善 -> 停止，明确数据/方法限制。
- 最多 4 个训练实验，每个 1 epoch；训练与 CARLA 闭环严格串行。

当前状态（2026-12-11 07:xx）：
- E1 已完成，final：`sft_out_r17_e1_lowlr_cosine`；val 远差于 r16
  （CE 5.7102 / L1 0.4302 / route 3.3959 vs r16 0.6085/0.3243/2.8510）。
- L2 suite 状态（详见 `docs/r17_l2_suite_findings.md`）：
  - lean 无效原因已确认：镜像 ENV `IVFC_AUTOPILOT_COLLECT=1` 走环境侧 BasicAgent；
  - SafetyLayer IndexError 根因：旧 remote-v4 镜像用全量 nearest_index 取
    filtered radar velocity，走廊外点在前时越界；已修 + 回归单测 31 passed，
    新镜像 `myteam/model:remote-v4-safetyfix`；
  - 修复后 S1-0032（eval-lean）复测：wall 34min，route 39.28%，
    **collision=0，safety_layer_error=0**，但 task_failed：在 route_s42
    被 2.35–2.43m 静态障碍 + 2.5m emergency 阈值卡死（stuck_reverse=600，
    emergency_brake=2822）。
  - 前视诊断：车在绿灯路口停在右侧交通灯杆/弧形路缘前；target/route/traj
    均直行，无避障偏移；emergency 2.5/2.0/1.5m 都卡死（只多蠕行 0.4–0.6m）。
  - 主因指向 target/route/输入（a），阈值/走廊是触发机制（b），模型绕行能力
    未能证明（c）；视频/关键帧在 tools/review_videos/。
  - target 静态避障偏移 1.0m 已试：target 变 -1.52，但 S1 仍卡在 42m，
    障碍 2.45m/lateral -0.04，未解决；不是单纯 target 偏移。
  - 10-case suite 完成：**3/10**（S7/S8/news8 passed），
    <5 不及格（FAIL_DATA_METHOD）；总 wall 18821s≈5h14m，infer 11791。
    S1 39.28%、S2 53.32%+intruder collision、S3 21.75%、
    S4 road-closure blocked、S5 14.53%、S6 parking 61.5%、S9 parking 0.0。
  - 输入/harness 已查：eval-lean 与 public-v1 仅 remote_agent.py collect 补丁不同，
    COLLECT=0 走原路径；S6/S9/S4 的任务/路线输入完整，缺的是停车/绕行能力。
  - 外部 watch 已于 16:39 启动 safetycone 10-case 复测；
    S1 仍 fail：route 19.24%，stuck route_s 16.3m，右路缘顶墙
    （safety 2107，无 collision/越车道）；S2 CARLA 139 infra_error
    （44s，无 controls），需 suite 后单独重跑；S3 fail 17.7%，
    safety 384（瓶颈前策略停车）；S4 fail 道路封闭 0.0，
    S5 fail 13.75% / guidance 3.64，S6 parking 62.0%，
    S7 超时 60.5min、S8 fail 25.43%（safetyfix 原均为 pass，明确回归），
    S9 parking 0.0；safetycone 最终 **0/10**（S7/S8/news8 均回归），已淘汰。
  - `remote-v4-official-merge`：S7 passed 100%，S8 fail 96.21%（越车道）。
  - **globalsteer 突破**：`IVFC_STEER_ROUTE_MODE=global` 用官方 dense route
    做横向控制；S1 route **100%**、collision 0、OutsideLanes 通过
    （仅 batch interaction 38.434 失败）；S8 **driving passed**、route 100%、
    collision 0、lanes/timing 通过，但 safety 1239 >1000。
  - 已启动 globalsteer **完整 10-case**（串行，3600s/case）。
    S1 已确认：route 100%、collision 0、仅 S1BatchInteractionOutcome=38.434 fail；
    S2 infra_error（Evaluator -9，route 85.93m，需重跑）；
    S3 到瓶颈但与 opponent 碰撞；S4 闯红灯 + 道路封闭 0.0；
    S5 -9；S6 timeout（31m）；**S7 PASSED**（safety 948）；
    S8 官方 passed（safety 1239，严格不计）；S9 停车 0.0+碰撞；
    news8 复测 global/model 两种模式均在 steps~930 挂起/cleanup_failed，
    wall 2h+（official-merge 镜像在 news8 的兼容性问题；safetyfix 曾 pass）。
    最终 parser 2/10、严格 1/10（<5）。
  - 外部 parkingfix A/B（global + 35km/h OFF + parking-start 修复）
    13:51 起跑 S2/S5/S6；三个 case 全部 -9，parkingfix 0/3，方向排除。
  - 新候选 `sfix-globalsteer`：S1 route100/safety718（仅 interaction），
    **S8 严格 PASS**；S3 fail 20.4%（blocked）。
    S5 施工桶阵：1.5m detour 卡 19.45m，3.5m detour off-route。
  - S1 L2 源码：要求 not ego_stopped；detour 1.0m 仍被 2.45m safety 停住。
  - sfix-globalsteer **完整 10-case VALID DONE：3/10 PASS**（S7、S8、news8）；
    S2 重跑真实 fail（56.84%，intruder collision），无遗留 infra。
    S1 detour3/4/5 均失败，需 free-space/local planner。
  - 官方 `competition-environment:public-v1` 验证：S7 PASS（419）、S8 PASS（527），
    确认 lean harness 可信；news8 public-v1 因 server restart/operator interrupt
    无效（需重跑）。远端 192.168.50.2 当前不可达，实验暂停。
    3/10 <5，不启动 E2/E3。
- 下一步：等 safetycone 10-case 复测结果；若 S1 仍卡死，按 findings 的
  控制器横向约束修复（车道中心偏差反馈），先 S1 单 case A/B，回归 S7/S8。
- r16 仍是 best；本轮 10-case **3/10** 是 r16 在 eval-lean 下的有效结果
  （infer 11791 已确认）；E1 仍 rejected；E2/E3 未启动。

禁止：
- 不要动 PID 590025。
- 不要并行跑训练或两个 CARLA 闭环。
- 不要覆盖 r14/r16/r17 数据、官方权重或独立实验输出目录。

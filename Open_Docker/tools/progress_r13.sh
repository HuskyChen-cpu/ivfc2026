#!/usr/bin/env bash
# 一键查看 r13 训练进度 + 累计数据规模 + 两端 GPU。
echo "=== $(date '+%F %T') IVFC r13 进度 ==="
echo
echo "--- [工作站] r13 训练服务 ---"
ssh -o BatchMode=yes root1@192.168.50.2 '
  echo "service=$(systemctl --user show -p ActiveState --value ivfc-sft-r13.service)"
  echo "pid=$(systemctl --user show -p MainPID --value ivfc-sft-r13.service)"
  L=/home/root1/桌面/autocar/Open_Docker/sft_train_r13_resume.log
  echo "--- 全部 Train CE/L1 历史（epoch step ce l1 loss）---"
  grep -E "^\\[ivfc_sft\\] epoch=" "$L" 2>/dev/null | sed -E "s/^\\[ivfc_sft\\] //"
  echo "--- 全部 Validation CE/L1 历史（含 100 步定点验证）---"
  grep -E "validation epoch=" "$L" 2>/dev/null | sed -E "s/^\\[ivfc_sft\\] //"
  grep -E "NaN|nan|Error|Traceback" "$L" 2>/dev/null | tail -3
' 2>/dev/null
echo
echo "--- [本机] r13 数据集 ---"
D=/home/husky/IdeaProjects/ivfc2026/backup_ws/data/sft_data/r13_mixed.jsonl
if [ -f "$D" ]; then
  wc -l "$D"
  python3 -c 'import json,sys; p=sys.argv[1]; r=[json.loads(x) for x in open(p)]; print("with_20_spatial=",sum(1 for x in r if len(x.get("spatial_route_points",[]))==20))' "$D"
else echo null; fi
echo
echo "--- [本机] 累计采集数据 ---"
B=/home/husky/IdeaProjects/ivfc2026/backup_ws/data/ws_collect
echo "ws_collect_size=$(du -sh "$B" 2>/dev/null | cut -f1)"
echo "pt_files=$(find "$B" -name '*.pt' 2>/dev/null | wc -l)"
echo "expert_frames=$(find "$B" -name expert.jsonl -exec cat {} \; 2>/dev/null | wc -l)"
echo "local_runs=$(find /home/husky/IdeaProjects/ivfc2026/Open_Docker/autopilot_collect/runs -mindepth 1 -maxdepth 1 -type d 2>/dev/null | wc -l)"
echo
echo "--- GPU ---"
echo -n "local  "; nvidia-smi --query-gpu=memory.used,utilization.gpu --format=csv,noheader 2>/dev/null | head -1
echo -n "ws     "; ssh -o BatchMode=yes root1@192.168.50.2 'nvidia-smi --query-gpu=memory.used,utilization.gpu --format=csv,noheader' 2>/dev/null | head -1

#!/usr/bin/env python3
"""把高质量 case 的特征索引 + expert.jsonl 转成 r6 SFT JSONL（带真实 BEV 路径）。

输入：runs 下每个 case 的 expert.jsonl，以及 features/<case_key>/index.jsonl；
      特征文件本身不读，只拼绝对路径写进 bev_feature。
输出：每行 {prompt, decision_token, traj, bev_feature, source_frame, case_id, source}。
用途：给训练脚本一个可直接 data_jsonl= 的清单，避免训练时临时算特征。
"""
from __future__ import annotations
import argparse, glob, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'sdk', 'examples'))
sys.path.insert(0, HERE)
# build_prompt/decision_token 复用采集转换脚本的口径，保证 SFT 与线上一致；
# meta_decision_token 是扩展动作空间版本，由 --meta-actions 切换。
from convert_collect_sft import build_prompt, decision_token  # noqa
from meta_action_tokens import decision_token as meta_decision_token  # noqa


def main():
    """遍历 runs 生成 SFT JSONL。

    参数（命令行）:
        --runs-root   : runs/ 或单个 run 目录；有 high-quality-* 时逐个展开。
        --out         : 输出 JSONL。
        --feature-base: 特征根目录，bev_feature 写成它的绝对路径。
        --meta-actions: 用扩展动作 token 集，否则用基础 control 决策。
        --passed-only : 只保留 session.json driving_status=passed 的 case。
    返回: None；统计信息打印到 stdout。
    边界:
        * index.jsonl 没有 frame_id 字段，用 frame_window[-1]（窗口最新帧）对齐 expert。
        * traj 不是长度 6 的列表就跳过，避免训练侧 shape 不一致。
        * 某 case 缺 index.jsonl 时静默跳过（不算错误），只计 skipped 行。
    """
    p = argparse.ArgumentParser()
    p.add_argument('--runs-root', required=True)
    p.add_argument('--out', required=True)
    p.add_argument('--feature-base', default='/media/root1/3b683efe-17ed-4ba0-86a6-7e4e1bbe8e71/tmp/datasets/precomputed/high_quality')
    # 扩展动作空间（meta：轨迹点+速度+control 联合离散化）与基础 control 决策
    # 生成的 token 不兼容，必须与训练/推理侧同一口径。
    p.add_argument('--meta-actions', action='store_true')
    p.add_argument('--passed-only', action='store_true',
                   help='只保留 session.json driving_status=passed 的 case')
    a = p.parse_args()

    # 遍历每个 case 的 expert.jsonl 与其 features
    written, skipped, skipped_case = 0, 0, 0
    with open(a.out, 'w', encoding='utf-8') as fout:
        # 支持 runs_root 直接指向 runs/（多个 high-quality-* 子目录）或单个 run 目录
        roots = sorted(glob.glob(os.path.join(a.runs_root, 'high-quality-*'))) or [a.runs_root]
        for root_dir in roots:
          for expert in sorted(glob.glob(os.path.join(root_dir, '*', '0001-*', 'evaluation', 'case', 'autopilot', 'expert.jsonl'))):
            # expert: <run>/<NNN_case>/<0001-case>/evaluation/case/autopilot/expert.jsonl
            case_out = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(expert)))))
            case_key = os.path.basename(case_out)            # NNN_case
            case_id = case_key.split('_', 1)[-1] or 'unknown'
            if a.passed_only:
                session_path = os.path.join(root_dir, case_key, 'session.json')
                try:
                    driving = ((json.load(open(session_path, encoding='utf-8')).get('cases') or [{}])[0]
                               .get('driving_status'))
                except Exception:
                    driving = None
                if driving != 'passed':
                    print(f'skip case {case_id}: driving_status={driving!r}', file=sys.stderr)
                    skipped_case += 1
                    continue
            feat_dir = os.path.join(root_dir, 'features', case_key)
            index = os.path.join(feat_dir, 'index.jsonl')
            if not os.path.isfile(index):
                continue
            experts = {}
            for line in open(expert, encoding='utf-8'):
                try: d = json.loads(line)
                except Exception: continue
                experts[int(d.get('frame_id', 0))] = d
            for line in open(index, encoding='utf-8'):
                try: idx = json.loads(line)
                except Exception: skipped += 1; continue
                # index.jsonl 没有 frame_id 字段；frame_window[-1] 是最新帧号
                fid = int(idx.get('frame_id') or (idx.get('frame_window') or [0])[-1])
                feat = idx.get('feature') or ''
                if not fid or not feat: skipped += 1; continue
                exp = experts.get(fid)
                if not exp: skipped += 1; continue
                traj = exp.get('traj')
                # 固定 6 点轨迹是训练侧约定；长度不符直接跳过而不是补齐，
                # 否则会造出与真实控制不一致的标签。
                if not isinstance(traj, list) or len(traj) != 6: skipped += 1; continue
                ego = exp.get('ego', {})
                speed = float(ego.get('speed', 0.0))
                tp = exp.get('target_point', [10.0, 0.0])
                ntp = exp.get('next_target_point', [20.0, 0.0])
                prompt = build_prompt(speed, tp, ntp)
                token = (meta_decision_token(traj, speed, exp.get('control', {}))
                         if a.meta_actions else decision_token(exp.get('control', {})))
                # feat 是 features/<case_key>/ 下的相对文件名；写绝对路径，
                # 训练进程不必知道 runs_root 也能直接打开。
                abs_feat = os.path.join(a.feature_base, os.path.basename(feat_dir), feat)
                out = dict(prompt=prompt, decision_token=token, traj=traj,
                           bev_feature=abs_feat, source_frame=fid,
                           case_id=case_id, source=exp.get('source', 'carla_autopilot'))
                fout.write(json.dumps(out, ensure_ascii=False) + '\n')
                written += 1
    print(f'wrote {written} skipped {skipped} skipped_cases {skipped_case} -> {a.out}')


if __name__ == '__main__':
    main()

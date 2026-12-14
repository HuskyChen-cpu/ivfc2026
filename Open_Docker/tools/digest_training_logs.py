#!/usr/bin/env python3
"""把 AutoMoT SFT 训练日志整理成分析友好的短文本摘要 + 步级 CSV。

输入（默认 /tmp/opencode/trainlogs/，由 ssh tar 从工作站抓回）：
  sft_train_r*.log          训练日志
  sft_data/*.yaml           各轮配置
  data_counts.json          各 JSONL 的行数 / case 数（工作站统计）

输出：
  docs/IVFC_TRAINING_LOG_DIGEST.md   摘要（总览表 + 每轮 CE/L1 采样曲线 + 关键事件 + r7/r8 对比）
  docs/training_steps.csv            全量步级数据（run,epoch,step,ce,l1,loss）

只读日志，不改训练；日志里没有的时间戳不推测，缺失指标写 null 不伪造。
"""
import os, re, json, glob, datetime, argparse

REPO = '/home/husky/IdeaProjects/ivfc2026'
DEFAULT_LOG_DIR = '/tmp/opencode/trainlogs'
OUT_MD = f'{REPO}/docs/IVFC_TRAINING_LOG_DIGEST.md'
OUT_CSV = f'{REPO}/docs/training_steps.csv'

RUNS = [
    ('r1', 'sft_train_r1.log', 'ivfc_sft_autopilot_r1.yaml'),
    ('r2', 'sft_train_r2.log', 'ivfc_sft_diverse_r2.yaml'),
    ('r3', 'sft_train_r3.log', 'ivfc_sft_diverse_r3.yaml'),
    ('r4', 'sft_train_r4.log', 'ivfc_sft_diverse_r4.yaml'),
    ('r5', 'sft_train_r5.log', 'ivfc_sft_r5.yaml'),
    ('r6_try', 'sft_train_r6_try.log', 'ivfc_sft_r6_try.yaml'),
    ('r6_auto', 'sft_train_r6_auto.log', 'ivfc_sft_r6_auto.yaml'),
    ('r6_batch1', 'sft_train_r6_batch1.log', 'ivfc_sft_r6_batch1.yaml'),
    ('r7', 'sft_train_r7.log', 'ivfc_sft_r7.yaml'),
    ('r8', 'sft_train_r8.log', 'ivfc_sft_r8.yaml'),
]

RE_STEP = re.compile(r'\[ivfc_sft\] epoch=(\d+) step=(\d+) ce=([0-9.]+) l1=([0-9.]+) loss=([0-9.]+)')
RE_MEM = re.compile(r'显存峰值\(max_memory_allocated\): ([0-9.]+) GiB')
RE_VAL = re.compile(r'\[ivfc_sft\] validation epoch=(\d+) n=(\d+) ce=([0-9.]+) l1=([0-9.]+) loss=([0-9.]+)')
EVENT_KEYS = ('已加载上一轮 LoRA', 'class weights', '按 case 划分验证集', '已保存 LoRA adapter',
              'BEV adapter dtype', 'WARN', 'ERROR', 'Traceback', 'micro-batch=', '显存守卫',
              '梯度检查点', '分组参数量', '训练完成', 'dry_run')


def parse_yaml(path):
    cfg = {}
    if not os.path.isfile(path):
        return cfg
    for line in open(path, encoding='utf-8', errors='replace'):
        s = line.strip()
        if not s or s.startswith('#'):
            continue
        m = re.match(r'^([A-Za-z_][A-Za-z0-9_]*)\s*:\s*(.*?)\s*$', s)
        if m:
            v = m.group(2)
            if ' #' in v:
                v = v.split(' #', 1)[0].strip()
            cfg[m.group(1)] = v.strip('"\'')
    return cfg


def fmt(v, digits=3):
    if v is None:
        return 'null'
    if isinstance(v, float):
        return f'{v:.{digits}f}'
    return str(v)


def sample(points, n=12):
    """从 [(step, ce, l1)] 中均匀取 n 个点（含首尾）。"""
    if len(points) <= n:
        return points
    idx = sorted(set(round(i * (len(points) - 1) / (n - 1)) for i in range(n)))
    return [points[i] for i in idx]


def parse_log(path):
    steps, events, mem, vals = [], [], [], []
    if not os.path.isfile(path):
        return dict(steps=[], events=[], mem=None, vals=[], missing=True)
    for line in open(path, encoding='utf-8', errors='replace'):
        line = line.rstrip('\n')
        m = RE_STEP.search(line)
        if m:
            steps.append((int(m.group(1)), int(m.group(2)), float(m.group(3)),
                          float(m.group(4)), float(m.group(5))))
            continue
        m = RE_MEM.search(line)
        if m:
            mem = float(m.group(1))
            continue
        m = RE_VAL.search(line)
        if m:
            vals.append(dict(epoch=int(m.group(1)), n=int(m.group(2)), ce=float(m.group(3)),
                             l1=float(m.group(4)), loss=float(m.group(5))))
            continue
        if line.startswith('[ivfc_sft]') and any(k in line for k in EVENT_KEYS):
            events.append(line.replace('[ivfc_sft] ', ''))
    return dict(steps=steps, events=events, mem=mem, vals=vals, missing=(len(steps) == 0))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--log-dir', default=DEFAULT_LOG_DIR)
    args = ap.parse_args()
    ld = args.log_dir
    counts = json.load(open(f'{ld}/data_counts.json')) if os.path.isfile(f'{ld}/data_counts.json') else {}

    os.makedirs(os.path.dirname(OUT_MD), exist_ok=True)
    rows_csv, summaries, sections, comparison_rows = [], [], [], []
    for tag, logname, cfgyaml in RUNS:
        cfg = parse_yaml(f'{ld}/sft_data/{cfgyaml}')
        parsed = parse_log(f'{ld}/{logname}')
        steps = parsed['steps']
        data_name = os.path.basename(cfg.get('data_jsonl', ''))
        cnt = counts.get(data_name, {})
        s = dict(tag=tag, cfg=cfg, data=data_name, rows=cnt.get('rows'),
                 cases=cnt.get('cases'), steps=steps, mem=parsed['mem'],
                 vals=parsed['vals'], events=parsed['events'], missing=parsed['missing'])
        summaries.append(s)
        for ep, st, ce, l1, loss in steps:
            rows_csv.append((tag, ep, st, ce, l1, loss))

    with open(OUT_CSV, 'w', encoding='utf-8') as f:
        f.write('run,epoch,step,ce,l1,loss\n')
        for r in rows_csv:
            f.write(f'{r[0]},{r[1]},{r[2]},{r[3]:.6f},{r[4]:.6f},{r[5]:.6f}\n')

    # ---------- 总览表 ----------
    lines = []
    lines.append('# IVFC 训练日志摘要（供分析）')
    lines.append('')
    lines.append(f'生成时间：{datetime.datetime.now():%Y-%m-%d %H:%M:%S}　'
                 f'来源：工作站 `Open_Docker/sft_train_r*.log` + `sft_data/*.yaml` '
                 f'（只读抓回到 `{ld}/`）')
    lines.append('')
    lines.append('口径：`ce` = decision 词元交叉熵（generation 段）；`l1` = 轨迹回归损失；'
                 '每 20 步打印一次，值为 grad_accum 内的平均。日志无时间戳，故不写训练耗时；'
                 '日志缺失的指标写 `null`，不推测。')
    lines.append('')
    lines.append('## 1. 总览')
    lines.append('')
    lines.append('| run | 数据(行/case) | epochs / lr | batch×accum | 起点 LoRA | CE 首→末 (min) | L1 末 | val CE | 峰值显存 | 状态 |')
    lines.append('|---|---|---|---|---|---|---|---|---|---|')
    for s in summaries:
        c, steps = s['cfg'], s['steps']
        ces = [x[2] for x in steps]
        l1s = [x[3] for x in steps]
        ce_first = fmt(ces[0]) if ces else 'null'
        ce_last = fmt(ces[-1]) if ces else 'null'
        ce_min = fmt(min(ces)) if ces else 'null'
        l1_last = fmt(l1s[-1]) if l1s else 'null'
        val_ce = fmt(s['vals'][-1]['ce']) if s['vals'] else 'null'
        init_path = c.get('init_lora', '')
        init = (os.path.basename(os.path.dirname(init_path)) + '/final') if init_path else 'base'
        status = '日志缺失' if s['missing'] else ('运行中' if s['tag'] == 'r8' else '完成')
        lines.append(
            f"| {s['tag']} | {fmt(s['rows'])} / {fmt(s['cases'])} | "
            f"{c.get('epochs','?')} / {c.get('lr','?')} | "
            f"{c.get('batch_size','?')}×{c.get('grad_accum','?')} | {init} | "
            f"{ce_first}→{ce_last} ({ce_min}) | {l1_last} | {val_ce} | "
            f"{fmt(s['mem'],2) + ' GiB' if s['mem'] else 'null'} | {status} |")
    lines.append('')
    lines.append('> r6_batch1 的工作站日志 `sft_train_r6_batch1.log` 为 0 字节，'
                 '该轮 CE 无法从日志核实；其 LoRA/BEV adapter 产物存在。'
                 '本地 `r6_batch1.log` 只有特征进度，没有 loss。')
    lines.append('')
    lines.append('> r8 数据文件名是 `r8_34cases_clean.jsonl`，实际统计到 35 个 case_id'
                 '（源 case 编号差异），分析时按 35 case / 3748 行理解。')
    lines.append('')

    # ---------- 每轮曲线 ----------
    lines.append('## 2. 每轮 CE/L1 采样曲线')
    lines.append('')
    lines.append('每行格式：`e<epoch>: s<step> ce=<值> l1=<值>`，每 epoch 最多取 12 点（含首尾）。')
    lines.append('')
    for s in summaries:
        lines.append(f"### {s['tag']}　数据={s['data'] or '?'}（{fmt(s['rows'])} 行 / {fmt(s['cases'])} case）")
        lines.append('')
        if s['missing']:
            lines.append('- 无训练步日志（文件缺失或为空），曲线不可得。')
            lines.append('')
            continue
        epochs = sorted(set(x[0] for x in s['steps']))
        for ep in epochs:
            pts = [(x[1], x[2], x[3]) for x in s['steps'] if x[0] == ep]
            sm = sample(pts, 12)
            txt = ' | '.join(f's{st} ce={ce:.3f} l1={l1:.3f}' for st, ce, l1 in sm)
            lines.append(f'- e{ep}: {txt}')
        ces = [x[2] for x in s['steps']]
        imin = min(range(len(ces)), key=lambda i: ces[i])
        mn = s['steps'][imin]
        lines.append(f"- 汇总：步数={len(s['steps'])}（日志采样点）　最低 CE={mn[2]:.4f} @ e{mn[0]} s{mn[1]}　"
                     f"末 CE={ces[-1]:.4f}　末 L1={s['steps'][-1][3]:.4f}")
        for v in s['vals']:
            lines.append(f"- validation e{v['epoch']}: n={v['n']} ce={v['ce']:.4f} "
                         f"l1={v['l1']:.4f} loss={v['loss']:.4f}")
        lines.append('')

    # ---------- 关键事件 ----------
    lines.append('## 3. 关键事件（原日志过滤，不改写）')
    lines.append('')
    for s in summaries:
        lines.append(f"### {s['tag']}")
        lines.append('')
        if not s['events']:
            lines.append('- 无匹配事件行。')
        else:
            for e in s['events'][:40]:
                lines.append(f'- `{e[:260]}`')
        lines.append('')

    # ---------- r7 vs r8 ----------
    r7 = next(x for x in summaries if x['tag'] == 'r7')
    r8 = next(x for x in summaries if x['tag'] == 'r8')
    lines.append('## 4. r7（24 case） vs r8（34/35 case）对比')
    lines.append('')
    lines.append('| 指标 | r7 | r8 |')
    lines.append('|---|---|---|')
    def rv(s, key, default='null'):
        return s['cfg'].get(key, default)
    def celines(s):
        if not s['steps']:
            return 'null'
        return f"{s['steps'][0][2]:.4f} → {s['steps'][-1][2]:.4f}（min {min(x[2] for x in s['steps']):.4f}）"
    r7_val = r7['vals'][-1] if r7['vals'] else None
    r8_val = r8['vals'][-1] if r8['vals'] else None
    rows = [
        ('数据行 / case', f"{fmt(r7['rows'])} / {fmt(r7['cases'])}", f"{fmt(r8['rows'])} / {fmt(r8['cases'])}"),
        ('验证集划分', next((e for e in r7['events'] if '按 case 划分验证集' in e), 'null'),
                    next((e for e in r8['events'] if '按 case 划分验证集' in e), 'null')),
        ('epochs / lr', f"{rv(r7,'epochs')} / {rv(r7,'lr')}", f"{rv(r8,'epochs')} / {rv(r8,'lr')}"),
        ('起点 LoRA', os.path.basename(os.path.dirname(rv(r7,'init_lora'))) + '/final',
                    os.path.basename(os.path.dirname(rv(r8,'init_lora'))) + '/final'),
        ('class weights', rv(r7,'class_weights'), rv(r8,'class_weights')),
        ('子串赋权', rv(r7,'class_weights_by_substring'), rv(r8,'class_weights_by_substring')),
        ('决策 token', rv(r7,'decision_class_ids'), rv(r8,'decision_class_ids')),
        ('CE 首→末(min)', celines(r7), celines(r8)),
        ('末 L1', f"{r7['steps'][-1][3]:.4f}" if r7['steps'] else 'null',
                  f"{r8['steps'][-1][3]:.4f}" if r8['steps'] else 'null'),
        ('验证 CE/L1', f"{r7_val['ce']:.4f} / {r7_val['l1']:.4f}" if r7_val else 'null',
                      f"{r8_val['ce']:.4f} / {r8_val['l1']:.4f}" if r8_val else 'null'),
        ('峰值显存', f"{r7['mem']:.2f} GiB" if r7['mem'] else 'null',
                   f"{r8['mem']:.2f} GiB" if r8['mem'] else 'null'),
    ]
    for a, b, c in rows:
        lines.append(f'| {a} | {b} | {c} |')
    lines.append('')
    lines.append('**解读要点**：')
    lines.append('')
    lines.append('- r8 数据多 ~50%，同一绝对 step 对应的训练进度更靠前；'
                 '比较应看“epoch 进度比例”而不是相同 step。')
    lines.append('- 两轮的验证 case 不同（r7: S1-0093/S1-0126/S2-0143；'
                 'r8: S1-0011/S1-0083/S2-0011），验证 CE **不可直接横向比较**，'
                 '只能看各自 train→val 的 gap 趋势。')
    lines.append('- r6 的 `decision_class_ids="直行/刹车/左转"` 映射到中文 token，'
                 '与实际英文 decision 文本全部落空（权重打空）；r7/r8 改用子串匹配英文 token，'
                 '日志中可见命中统计，这是 r7 起始 CE 显著低于 r6 的主要原因之一。')
    lines.append('- r8 日志为运行中快照，末值会随训练继续变化；本文件的步级全量数据在 '
                 f'`{OUT_CSV}`，可自行画图。')
    lines.append('')

    with open(OUT_MD, 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines))
    print(f'wrote {OUT_MD} ({len(lines)} lines), {OUT_CSV} ({len(rows_csv)} rows)')


if __name__ == '__main__':
    main()

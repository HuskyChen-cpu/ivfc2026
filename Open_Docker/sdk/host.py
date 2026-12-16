"""Model-independent Docker orchestration. Host requires Python standard library only."""
# 模型无关的 Docker 编排脚本。宿主机仅需要 Python 标准库即可运行。

import argparse, datetime, json, os, re, signal, subprocess, time, uuid
from pathlib import Path

# 默认的比赛环境镜像名称
DEFAULT_ENVIRONMENT = 'competition-environment:public-v1'

def docker(*args, timeout=60):
    """
    执行 Docker 命令行并返回标准输出。
    统一封装 subprocess.check_output，捕获 stderr，并设置默认超时时间。
    """
    return subprocess.check_output(['docker', *map(str, args)], text=True, stderr=subprocess.PIPE, timeout=timeout).strip()

def image_identity(tag, agent=False):
    """
    获取并校验镜像的唯一 ID。
    检查点：
    1. 必须是 linux/amd64 架构。
    2. 如果是参赛算法镜像(agent=True)，则禁止声明 VOLUME（防止数据挂载逃逸）。
    """
    info = json.loads(docker('image', 'inspect', tag))[0]
    if (info['Os'], info['Architecture']) != ('linux', 'amd64'):
        raise ValueError('Require linux/amd64 image: ' + tag)
    if agent and info['Config'].get('Volumes'):
        raise ValueError('Algorithm image must not declare VOLUME')
    return info['Id']

def environment_info(image):
    """
    在安全沙箱中启动环境镜像，获取环境元数据（如公开场景列表）。
    """
    immutable = image_identity(image)

    # 启动一个极度受限的临时容器来读取 catalog 数据
    # 限制：无网络、只读文件系统、临时 /tmp 限制 64M、非 root 用户 (1000:1000)、移除所有 Linux 能力(cap-drop ALL)、禁止提权
    data = json.loads(docker('run', '--rm', '--network', 'none', '--read-only', '--tmpfs', '/tmp:size=64m',
                             '--user', '1000:1000', '--cap-drop', 'ALL', '--security-opt', 'no-new-privileges:true',
                             '--entrypoint', 'python', immutable, '-m', 'sdk.environment_info', '--catalog',
                             timeout=300))

    # 校验数据 schema
    if data.get('runtime_schema') != 'competition.runtime.v1':
        raise ValueError('Unsupported environment runtime; build the standalone environment first')

    # 校验场景 ID 的格式和唯一性
    ids = [r['case_id'] for r in data['cases']]
    if len(ids) != len(set(ids)) or any(not re.fullmatch(r'[A-Za-z0-9_-]+', x) for x in ids):
        raise ValueError('Invalid environment catalog')

    data['image_id'] = immutable
    return data

def classify(driving, exit_code, check_only=False):
    """
    根据驾驶状态（summary.json）和进程退出码，综合判定本次测试的最终状态。
    """
    # 预期退出码：passed 返回 0，task_failed 返回 1
    expected = 0 if driving.get('status') == 'passed' else 1 if driving.get('status') == 'task_failed' else None
    if expected is None:
        return 'validation_failed'
    return 'completed' if exit_code == expected else 'process_exit_error'

def cleanup(containers, network, out):
    """
    资源清理函数（在 finally 中调用，确保无论测试成功与否，容器和网络都会被销毁）。
    """
    errors = []
    # 逆序清理容器
    for name in reversed(containers):
        try:
            # 尝试优雅停止容器，最多等待 15 秒
            subprocess.run(['docker', 'stop', '--time', '15', name], capture_output=True, timeout=25)

            # 导出容器运行日志，保存到输出目录
            log = subprocess.run(['docker', 'logs', '--timestamps', name], capture_output=True, text=True, timeout=15)
            (out / (name.rsplit('-', 1)[-1] + '.log')).write_text(log.stdout + log.stderr)

            # 导出容器最终的 State 状态(JSON格式)
            state = subprocess.run(['docker', 'inspect', name, '--format', '{{json .State}}'], capture_output=True, text=True, timeout=15)
            (out / (name.rsplit('-', 1)[-1] + '_state.json')).write_text(state.stdout or state.stderr)

            # 强制删除容器
            result = subprocess.run(['docker', 'rm', '-f', name], capture_output=True, text=True, timeout=20)
            if result.returncode and 'No such container' not in result.stderr:
                errors.append(result.stderr)
        except (OSError, subprocess.TimeoutExpired) as exc:
            errors.append(str(exc))

    # 清理 Docker 内部网络
    if network:
        try:
            r = subprocess.run(['docker', 'network', 'rm', network], capture_output=True, text=True, timeout=20)
            if r.returncode and 'No such network' not in r.stderr:
                errors.append(r.stderr)
        except (OSError, subprocess.TimeoutExpired) as exc:
            errors.append(str(exc))
    return errors

def run_case(args):
    """
    核心编排函数：执行一个完整的测试用例流程。
    """
    # 1. 环境与参数校验
    info = environment_info(args.environment_image)
    if args.case not in [r['case_id'] for r in info['cases']]:
        raise ValueError('Unknown case in selected environment: ' + args.case)
    agent = image_identity(args.agent_image, agent=True)
    env = info['image_id']

    # 2. 准备输出目录
    out = Path(args.output).resolve()
    out.mkdir(parents=True, exist_ok=False)
    print('Output:', out, flush=True)

    # 初始化 report 字典，用于随时序列化保存
    report = dict(status='preparing', case=args.case, images=dict(environment=env, agent=agent), checks=[], containers=[], network=None,
                  interface={k: v for k, v in info.items() if k not in ('cases', 'image_id')}, record_view=args.view)

    def save():
        """原子化写入 report.json，防止中途崩溃导致文件损坏。"""
        p = out / '.report.tmp'
        p.write_text(json.dumps(report, indent=2))
        p.replace(out / 'report.json')

    containers = report['containers']
    network = None

    try:
        # 3. 创建专用内部网络（禁止外部网络访问）
        prefix = 'competition-test-' + uuid.uuid4().hex[:10]
        network = prefix
        report['network'] = network
        save()
        network_args = ['network', 'create']
        # 分布式调试时 Agent 容器需要访问外部模型服务，不能用 --internal。
        _remote_backend = os.environ.get('IVFC_BACKEND', '').strip().lower() == 'remote'
        _remote_light = bool(os.environ.get('IVFC_LIGHT_ENDPOINT', ''))
        if not getattr(args, 'agent_host', None) and not _remote_backend and not _remote_light:
            network_args.append('--internal')
        network_args.append(network)
        docker(*network_args)

        # 准备结果目录（权限设置为 1777，允许容器内非 root 用户写入）
        results = out / 'evaluation'
        results.mkdir()
        results.chmod(0o1777)
        agent_output = out / 'algorithm_output'
        agent_output.mkdir()
        agent_output.chmod(0o1777)

        an = prefix + '-agent'    # 参赛算法容器名
        en = prefix + '-environment' # 仿真环境容器名

        # 4. 启动算法容器 (Client)
        if getattr(args, 'agent_host', None):
            # 本地分布式调试：不启动参赛镜像，改用一个透明 TCP 代理。
            # 环境容器仍通过 Docker 别名 agent:50051 访问，协议完全不变。
            proxy_script = Path(__file__).resolve().parent / 'examples' / 'tcp_proxy.py'
            proxy_args = ['create', '--name', an, '--network', network,
                          '--network-alias', 'agent', '--read-only',
                          '--cap-drop', 'ALL', '--security-opt', 'no-new-privileges:true',
                          '-e', 'UPSTREAM_HOST=' + args.agent_host,
                          '-e', 'UPSTREAM_PORT=50051',
                          '-e', 'REQUEST_DELAY=' + str(getattr(args, 'agent_delay', 0.0)),
                          '--mount', f'type=bind,src={proxy_script},dst=/proxy.py,ro',
                          'python:3.10-slim-bookworm', 'python', '/proxy.py']
            containers.append(an)
            save()
            docker(*proxy_args)
        else:
            agent_args = ['create', '--name', an, '--network', network, '--network-alias', 'agent',
                          '--read-only', '--tmpfs', '/tmp:rw,size=4g', '--shm-size', '1g', '--cap-drop', 'ALL',
                          '--security-opt', 'no-new-privileges:true', '--pids-limit', '1024', '--cpus', str(args.agent_cpus),
                          '--memory', args.agent_memory, '-e', 'HOME=/tmp', '-e', 'PYTHONDONTWRITEBYTECODE=1',
                          '-e', 'CARLA_OUTPUT_DIR=/output']
            # 把远端模型后端配置透传进算法容器（仅本地分布式调试用）。
            for _key in ('IVFC_BACKEND', 'IVFC_MODEL_ENDPOINT', 'IVFC_MODEL_TIMEOUT',
                         'IVFC_MODEL_PERIOD_STEPS', 'IVFC_MODEL_MAX_ERRORS',
                         'IVFC_COMFORT_ENABLED', 'IVFC_COMFORT_ACCEL_MAX',
                         'IVFC_COMFORT_DECEL_MAX', 'IVFC_COMFORT_JERK_MAX',
                         'IVFC_COMFORT_CRUISE_SPEED',
                         'IVFC_FRONT_OBSTACLE_DISTANCE',
                         'IVFC_EMERGENCY_BRAKE_DISTANCE',
                         'IVFC_DYNAMIC_CLOSING_MIN', 'IVFC_DYNAMIC_AEB_DISTANCE',
                         'IVFC_FRONT_CORRIDOR_HALF_WIDTH',
                         'IVFC_LIGHT_ENDPOINT', 'IVFC_LIGHT_TIMEOUT',
                         # AutoMoT 闭环：6V 相机 / 6ch BEV / 安全层 / 历史窗口 / adapter 路径
                         'IVFC_CAMERA_IDS', 'IVFC_BEV_MODE', 'IVFC_BEV_PT_DIR',
                         'IVFC_BEV_ENCODER_DIR', 'IVFC_SAFETY_LAYER',
                         'IVFC_HISTORY_STRIDE', 'IVFC_TTC_THRESHOLD',
                         'IVFC_TARGET_POSE_ALPHA', 'IVFC_TARGET_LATERAL_CLAMP_M',
                         'IVFC_MIN_TARGET_SPEED',
                         'IVFC_STATIC_AVOID_OFFSET', 'IVFC_STEER_ROUTE_MODE',
                         'IVFC_SIDE_CLEARANCE_M', 'IVFC_DETOUR_OFFSET_M',
                         'IVFC_OFFICIAL_SPEED_LIMIT',
                         # 施工桶阵有界绕障（A/B，默认关闭）
                         'IVFC_CONSTRUCTION_DETOUR', 'IVFC_DETOUR_MAX_OFFSET',
                         'IVFC_DETOUR_SPEED', 'IVFC_DETOUR_TRIGGER_M',
                         'IVFC_DETOUR_LOOKAHEAD_M', 'IVFC_DETOUR_LANE_HALF_M',
                         'IVFC_DETOUR_MIN_FORWARD_M', 'IVFC_DETOUR_GROUND_MARGIN',
                         'IVFC_DETOUR_PATH_HALF_M', 'IVFC_DETOUR_MIN_CLEARANCE',
                         'IVFC_DETOUR_MIN_POINTS', 'IVFC_DETOUR_HOLD_STEPS',
                         'IVFC_DETOUR_CLEAR_STEPS', 'IVFC_DETOUR_STEER_GAIN',
                         'IVFC_DETOUR_STEER_LIMIT', 'IVFC_DETOUR_NEAREST',
                         'IVFC_DETOUR_NEAREST_M', 'IVFC_DETOUR_DUMP',
                         # 终点泊车对准（A/B，默认关闭）
                         'IVFC_PARKING_ASSIST', 'IVFC_S9_PARKING',
                         'IVFC_PARKING_ACTIVATE_M',
                         'IVFC_PARKING_STOP_ALONG_M', 'IVFC_PARKING_STOP_CROSS_M',
                         'IVFC_PARKING_STOP_YAW_DEG', 'IVFC_PARKING_MAX_SPEED',
                         'IVFC_PARKING_ALLOW_REVERSE', 'IVFC_PARKING_DUMP',
                         # 闭环参数搜索：预瞄/PID/刹车/死区控制增益的白名单透传
                         'IVFC_LOOKAHEAD_MIN', 'IVFC_LOOKAHEAD_MAX',
                         'IVFC_LOOKAHEAD_GAIN', 'IVFC_STEER_KP',
                         'IVFC_STEER_KI', 'IVFC_STEER_KD',
                         'IVFC_BRAKE_KP', 'IVFC_SPEED_DEADBAND',
                         # AutoMoT control_pid 判据 / TF++ 动态预瞄 / 静止蠕行开关
                         'IVFC_AUTOMOT_BRAKE_SPEED', 'IVFC_AUTOMOT_BRAKE_RATIO',
                         'IVFC_DYNAMIC_LOOKAHEAD', 'IVFC_SAFETY_CREEP_RELEASE'):
                _val = os.environ.get(_key)
                if _val:
                    agent_args += ['-e', f'{_key}={_val}']
            agent_args += ['--mount', f'type=bind,src={agent_output},dst=/output']
            if args.agent_gpu.lower() != 'none':
                agent_args += ['--gpus', 'device=' + args.agent_gpu]
            containers.append(an)
            save()
            docker(*agent_args, agent)
        docker('start', an)

        # 5. SDK 接口自检 (Check)
        # 用同一套环境镜像启动 check_client，验证通信链路。
        # 本地分布式调试可用 --skip-check 跳过（接口已单独验证过）。
        if not getattr(args, 'skip_check', False):
            print('sdk_check', flush=True)
            check = prefix + '-check'
            containers.append(check)
            save()
            docker('create', '--name', check, '--network', network, '--read-only', '--tmpfs', '/tmp:size=2g',
                   '--user', '1000:1000', '--cap-drop', 'ALL', '--security-opt', 'no-new-privileges:true',
                   '--entrypoint', 'python', env, '-m', 'sdk.check_client', '--startup-timeout', str(args.startup_timeout),
                   '--step-timeout', str(args.step_timeout))
            docker('start', check)

            # 等待自检结果
            rc = int(docker('wait', check, timeout=args.startup_timeout + 300 + 12 * args.step_timeout))
            log = docker('logs', check)
            (out / 'sdk_check.log').write_text(log)

            if rc:
                raise RuntimeError('SDK self-check failed; inspect sdk_check.log and agent.log')
            report['checks'].append(dict(name='sdk_check', exit_code=rc))

            # 清理 check 容器
            check_errors = cleanup([check], None, out)
            if check_errors:
                raise RuntimeError('Self-check cleanup failed: ' + repr(check_errors))
            containers.remove(check)
            save()
        else:
            print('sdk_check skipped (--skip-check)', flush=True)

        # 如果只是校验接口，到此结束
        if args.check_only:
            report.update(status='completed', driving=dict(status='not_run'), kind='synthetic_interface_only')
            return report

        # 6. 重启算法容器，清空自检产生的内部状态，准备正式测试
        docker('stop', '--time', '15', an, timeout=30)
        docker('start', an)

        # 7. 启动仿真环境容器 (Host)
        containers.append(en)
        save()
        # 环境容器需要配置 NET_ADMIN 等权限，因为 CARLA 可能需要网络和图形渲染相关配置
        _env_passthrough = []
        for _key in ('IVFC_AUTOPILOT_COLLECT', 'IVFC_AUTOPILOT_BACKEND', 'IVFC_AUTOPILOT_CAMERAS',
                     'IVFC_AUTOPILOT_DUMP_RAW', 'IVFC_AUTOPILOT_DUMP_CAMERAS',
                     'IVFC_AUTOPILOT_OBEY_LIGHTS', 'IVFC_AUTOPILOT_TARGET_SPEED',
                     'IVFC_AUTOPILOT_LOOKAHEAD', 'IVFC_AUTOPILOT_SPEED_STRAIGHT',
                     'IVFC_AUTOPILOT_SPEED_CURVE', 'IVFC_AUTOPILOT_MAX_STEER_DEG',
                     'IVFC_AUTOPILOT_TM_PORT', 'IVFC_RAW_COMPRESS_WORKERS',
                     'IVFC_COLLECT_STALL_S', 'IVFC_COLLECT_STALL_LIGHT_S',
                     'IVFC_COLLECT_END_STALL_S', 'IVFC_COLLECT_MAX_SIM_S'):
            _val = os.environ.get(_key)
            if _val:
                _env_passthrough += ['-e', f'{_key}={_val}']
        docker('create', '--name', en, '--network', network, '--network-alias', 'environment', '--init', '--shm-size', '4g',
               '--gpus', 'device=' + args.sim_gpu, '--cap-drop', 'ALL', '--cap-add', 'NET_ADMIN', '--cap-add', 'SETUID',
               '--cap-add', 'SETGID', '--cap-add', 'SETPCAP', '--cap-add', 'KILL',
               '--security-opt', 'no-new-privileges:true', '--mount', f'type=bind,src={results},dst=/results',
               # 手动驾驶采集：case 输出目录挂进 env，供 remote_agent 读控制/写 raw。
               *(['--mount', f'type=bind,src={out},dst=/caseout']
                 if os.environ.get('IVFC_TELEOP_BRIDGE', '') == '1' else []),
               *_env_passthrough,
               '-e', 'AGENT_ENDPOINT=agent:50051', '-e', 'STEP_TIMEOUT_S=' + str(args.step_timeout),
               '-e', 'AGENT_STARTUP_TIMEOUT_S=' + str(args.startup_timeout), '-e', 'RECORD_VIEW=' + args.view,
               env, '--case-id', args.case, '--catalog', '/opt/benchmark/cases.json', '--results', '/results/case', '--startup-load-map')
        report.update(status='running', stage='carla_case')
        save()
        print('carla_case', args.case, flush=True)

        docker('start', en)
        # 采集专用：放行环境容器 TCP 2000，供 PDM-Lite 采集后端读取 CARLA 特权信息。
        # 只改本地编排 wrapper，不改官方 env 镜像；提交镜像不含此逻辑。
        try:
            subprocess.run(
                ['docker', 'exec', en, 'sh', '-c',
                 'iptables -C INPUT -p tcp --dport 2000 -j ACCEPT 2>/dev/null || '
                 'iptables -I INPUT -p tcp --dport 2000 -j ACCEPT'],
                capture_output=True, text=True, timeout=10)
        except Exception:
            pass
        # 采集专用：把 PDM-Lite 锥桶读取 sidecar 挂进 env 网络命名空间。
        # 只在显式打开 IVFC_PDM_BRIDGE=1 时启动；提交镜像的编排不含此分支。
        if os.environ.get('IVFC_PDM_BRIDGE', '') == '1':
            try:
                side = prefix + '-pdmbridge'
                side_script = Path(__file__).resolve().parent / 'examples' / 'pdm_cone_bridge.py'
                docker('create', '--name', side, '--network', 'container:' + en,
                       '--read-only', '--tmpfs', '/tmp:rw,size=256m', '--cap-drop', 'ALL',
                       '--security-opt', 'no-new-privileges:true',
                       '--user', '1000:1000',
                       '--mount', f'type=bind,src={agent_output},dst=/output',
                       '--mount', f'type=bind,src={side_script},dst=/bridge.py,ro',
                       '--entrypoint', 'python', env, '/bridge.py')
                containers.append(side)
                save()
                docker('start', side)
                print('pdm_bridge_started', side, flush=True)
            except Exception as exc:
                print('pdm_bridge_failed %s' % exc, flush=True)
        # 等待仿真环境运行结束
        code = int(docker('wait', en, timeout=args.timeout))
        report['environment_exit_code'] = code

        # 8. 解析仿真结果
        summary = results / 'case/summary.json'
        report['driving'] = json.loads(summary.read_text()) if summary.exists() else dict(status='infrastructure_error', error='Missing summary')
        report['status'] = classify(report['driving'], code)

        # 读取生命周期信息和可视化信息
        lifecycle = results / 'case/environment.json'
        if lifecycle.exists():
            report['lifecycle'] = json.loads(lifecycle.read_text())
        visual = results / 'case/visualizations.json'
        if visual.exists():
            report['visualizations'] = json.loads(visual.read_text())

        # 检查视频/GIF录像是否正常生成
        views = [] if args.view == 'none' else ['front', 'topdown'] if args.view == 'both' else [args.view]
        if report['status'] == 'completed' and any(not report.get('visualizations', {}).get(v, {}).get('gif_frames') for v in views):
            report['status'] = 'recording_failed'

    except KeyboardInterrupt:
        # 捕获 Ctrl+C 中断信号
        report.update(status='cancelled', error='Interrupted by operator')
    except Exception as exc:
        # 捕获其他任何异常
        report.update(status='failed', error=str(exc))
    finally:
        # 无论如何，执行最终的容器和网络清理
        errors = cleanup(containers, network, out)
        report.update(cleanup_ok=not errors, cleanup_errors=errors)
        if errors:
            report['status'] = 'cleanup_failed'
        save()
        print('Report:', out / 'report.json', flush=True)

    return report

def add_arguments(p):
    """定义命令行参数"""
    p.add_argument('--environment-image', default=DEFAULT_ENVIRONMENT)
    p.add_argument('--agent-image', required=True)
    p.add_argument('--case', default='S1-0001')
    p.add_argument('--sim-gpu', default='0')
    p.add_argument('--agent-gpu', default='0', help='GPU index or none for CPU algorithms')
    p.add_argument('--agent-cpus', type=int, default=16)
    p.add_argument('--agent-memory', default='20g')
    p.add_argument('--agent-host', default=None, help='remote agent IP for distributed debug')
    p.add_argument('--agent-delay', type=float, default=0.0, help='throttle seconds before forwarding each request')
    p.add_argument('--timeout', type=float, default=3600)
    p.add_argument('--startup-timeout', type=float, default=180)
    p.add_argument('--step-timeout', type=float, default=30)
    p.add_argument('--view', choices=['none', 'front', 'topdown', 'both'], default='none')
    p.add_argument('--check-only', action='store_true')
    p.add_argument('--skip-check', action='store_true', help='skip SDK self-check (local distributed debug)')
    p.add_argument('--output', type=Path, required=True)

def main():
    """主入口函数"""
    p = argparse.ArgumentParser(description=__doc__)
    add_arguments(p)
    a = p.parse_args()

    # 参数合法性校验
    if min(a.timeout, a.startup_timeout, a.step_timeout, a.agent_cpus) <= 0:
        p.error('Timeouts and CPU count must be positive')

    r = run_case(a)
    # 如果状态是 completed 则返回 0，否则返回 2 表示有异常
    return 0 if r['status'] == 'completed' else 2

if __name__ == '__main__':
    # 注册 SIGTERM 信号处理，收到终止信号时抛出 KeyboardInterrupt，以便触发 finally 中的清理逻辑
    signal.signal(signal.SIGTERM, lambda *_: (_ for _ in ()).throw(KeyboardInterrupt()))
    raise SystemExit(main())
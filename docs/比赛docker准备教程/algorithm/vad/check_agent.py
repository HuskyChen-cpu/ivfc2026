"""Single-process real VAD + SDK gRPC check in the development container.
This uses synthetic observations, not CARLA driving performance validation.
"""
import contextlib
import io
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from agent import Agent
from sdk.server import make_server
from sdk import check_client

agent=Agent()
server,port=make_server(agent,'127.0.0.1:0')
server.start()
log=io.StringIO()
original_args=sys.argv[:]
try:
    sys.argv=['sdk.check_client','--endpoint','127.0.0.1:'+str(port),
              '--step-timeout','120','--startup-timeout','180']
    with contextlib.redirect_stdout(log):check_client.main()
    # Count actual forward executions, not just valid brake-only RPC returns.
    assert agent.total_inferences==12,agent.total_inferences
    assert agent.episode is None
    assert agent.model.prev_frame_info['prev_bev'] is None
    result=json.loads(log.getvalue().splitlines()[-1])
    print('SDK 客户端状态:',result['status'])
    print('连续回合:',result['episodes'])
    print('Step 次数:',result['steps'])
    print('真实模型推理次数:',agent.total_inferences)
    print('最大 Step RPC 耗时（秒）:',result['max_step_latency_s'])
    print('Close 后模型时序状态已清空')
    print('真实 VAD Agent 与 SDK 合成联通校验通过（未运行驾驶场景）')
finally:
    Path('/tmp/vad-agent-check.log').write_text(log.getvalue())
    sys.argv=original_args
    server.stop(2).wait(timeout=5)
    server._competition_executor.shutdown(wait=True)
    print('完整日志: /tmp/vad-agent-check.log')

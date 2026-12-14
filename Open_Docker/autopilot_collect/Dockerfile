# IVFC Autopilot 数据采集专用派生环境镜像。
# 只覆盖 remote_agent.py 并写入采集开关；不重建 CARLA、不动官方镜像本体。
#
# 重要：docker build 的构建上下文是 Open_Docker/（-f autopilot_collect/Dockerfile .），
# COPY 的源路径相对「上下文根目录」解析，而不是相对 Dockerfile 所在目录，
# 所以这里必须写 autopilot_collect/remote_agent.py。
FROM competition-environment:public-v1

COPY autopilot_collect/remote_agent.py /opt/competition/evaluator/remote_agent.py

# sdk/host.py 创建环境容器时只透传 AGENT_ENDPOINT / STEP_TIMEOUT_S /
# AGENT_STARTUP_TIMEOUT_S / RECORD_VIEW 这四个变量，也不支持 --env，
# 因此 IVFC_AUTOPILOT_* 只能写死在镜像 ENV 里（docker create 不会清除镜像 ENV）。
# 需要换取值时：改这里的 ENV，然后重新运行 build.sh 生成新 tag。
ENV IVFC_AUTOPILOT_COLLECT=1 \
    IVFC_AUTOPILOT_BACKEND=basic_agent \
    IVFC_AUTOPILOT_CAMERAS=front \
    IVFC_AUTOPILOT_DUMP_RAW=0 \
    IVFC_AUTOPILOT_DUMP_CAMERAS=0

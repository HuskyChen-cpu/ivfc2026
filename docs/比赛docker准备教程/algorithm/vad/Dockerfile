# Build on HOST from Open_Docker root:
# docker build --pull=false --network=none -f algorithm/vad/Dockerfile -t myteam/vad:sdk-v1 .
# This inherits the original imported VAD image, not the edited container.
FROM vad_base:v1

ENV PATH=/root/miniconda3/envs/b2d_zoo/bin:$PATH \
    VAD_ROOT=/root/Bench2DriveZoo \
    PYTHONPATH=/opt/ivfc:/opt/ivfc/algorithm/vad:/root/Bench2DriveZoo \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    MPLCONFIGDIR=/tmp/mpl \
    NUMBA_CACHE_DIR=/tmp/numba \
    XDG_CACHE_HOME=/tmp/cache

# Reproduce the tested dependency adjustment without network access.
COPY deployment/compat/wheels/numpy-1.23.5-cp38-cp38-manylinux_2_17_x86_64.manylinux2014_x86_64.whl /tmp/vad-wheels/
COPY deployment/compat/wheel-sha256.txt /tmp/vad-wheels/wheel-sha256.txt
COPY deployment/compat/patch_requirements.py /opt/ivfc/patch_requirements.py
WORKDIR /root/Bench2DriveZoo
RUN cd /tmp/vad-wheels && sha256sum -c wheel-sha256.txt \
    && /root/miniconda3/envs/b2d_zoo/bin/python -m pip install \
       --no-index --no-deps --find-links=/tmp/vad-wheels numpy==1.23.5 \
    && /root/miniconda3/envs/b2d_zoo/bin/python /opt/ivfc/patch_requirements.py \
    && cd /root/Bench2DriveZoo \
    && /root/miniconda3/envs/b2d_zoo/bin/python setup.py egg_info \
    && /root/miniconda3/envs/b2d_zoo/bin/python -m pip check \
    && rm -rf /tmp/vad-wheels

COPY sdk/ /opt/ivfc/sdk/
COPY algorithm/vad/ /opt/ivfc/algorithm/vad/
WORKDIR /opt/ivfc
# Verify actual installed versions against the official SDK declarations.
RUN /root/miniconda3/envs/b2d_zoo/bin/python -c \
    "from pathlib import Path; from packaging.requirements import Requirement; from importlib.metadata import version; reqs=[Requirement(s.strip()) for s in Path('sdk/requirements-agent.txt').read_text().splitlines() if s.strip() and not s.lstrip().startswith('#')]; assert all(version(r.name) in r.specifier for r in reqs); print('SDK dependency requirements satisfied')"

ENV HOME=/tmp
EXPOSE 50051
ENTRYPOINT ["/root/miniconda3/envs/b2d_zoo/bin/python", "-m", "sdk.server", "--agent", "/opt/ivfc/algorithm/vad/agent.py"]
# Clear the inherited bash command so it is not passed to sdk.server.
CMD []

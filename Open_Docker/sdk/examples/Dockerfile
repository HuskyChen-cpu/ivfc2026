# Build from the delivery root:
#   docker build -f sdk/examples/Dockerfile -t myteam/model:rule-v1 .
FROM python:3.10-slim-bookworm
WORKDIR /app
COPY sdk/requirements-agent.txt /tmp/requirements.txt
RUN pip install --no-cache-dir -r /tmp/requirements.txt && useradd -m -u 1000 participant
COPY sdk/ /app/sdk/
# The framework is imported as a top-level package by /app/agent.py.
COPY sdk/examples/ivfc_agent /app/ivfc_agent
COPY sdk/examples/agent.py /app/agent.py
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 HOME=/tmp
USER 1000:1000
ENTRYPOINT ["python", "-m", "sdk.server", "--agent", "/app/agent.py"]

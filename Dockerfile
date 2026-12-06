# Linux analysis environment for the EVTX anti-forensic recoverability project.
# Covers: Python parser adapters (evtx, python-evtx), the canonical-schema
# pipeline, the checker, and analysis scripts. Does NOT cover the Windows
# lab side (Phase T) -- that runs on a real/virtual Windows host, not here.
FROM ubuntu:24.04

ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update && apt-get install -y --no-install-recommends \
    python3 python3-venv python3-pip \
    cargo rustc \
    git curl ca-certificates build-essential \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /work
COPY env/requirements.txt env/requirements.lock.txt ./env/
RUN python3 -m venv /opt/venv \
    && /opt/venv/bin/pip install --upgrade pip \
    && /opt/venv/bin/pip install -r env/requirements.lock.txt
ENV PATH="/opt/venv/bin:${PATH}"

COPY . .

CMD ["/bin/bash"]

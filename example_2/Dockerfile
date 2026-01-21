FROM python:3.10-slim

ARG DCM2BIDS_VERSION=3.2.0
ARG DCM2NIIX_VERSION=v1.0.20240202

RUN apt-get update && \
    apt-get install -y --no-install-recommends wget unzip ca-certificates libglib2.0-0 && \
    rm -rf /var/lib/apt/lists/*

RUN wget -q https://github.com/rordenlab/dcm2niix/releases/download/${DCM2NIIX_VERSION}/dcm2niix_lnx.zip && \
    unzip dcm2niix_lnx.zip && \
    mv dcm2niix /usr/local/bin/ && \
    rm -f dcm2niix_lnx.zip

RUN pip install --no-cache-dir dcm2bids==${DCM2BIDS_VERSION}

COPY <<'EOF' /usr/local/bin/run_dcm2bids
#!/bin/sh
set -euo pipefail
if [ "$#" -lt 1 ]; then
  echo "usage: run_dcm2bids <session_label> [dcm2bids args...]" >&2
  exit 1
fi
sess="$1"
shift
sub=$(printf '%s' "$sess" | sed -E 's/.*_([0-9]+)_SE[0-9]+_MR/\1/')
ses=$(printf '%s' "$sess" | sed -E 's/.*_SE([0-9]+)_MR/\1/')
if [ -z "$sub" ] || [ -z "$ses" ]; then
  echo "Failed to parse subject/session from session label: $sess" >&2
  exit 2
fi
exec dcm2bids -p "$sub" -s "$ses" "$@"
EOF
RUN chmod +x /usr/local/bin/run_dcm2bids

WORKDIR /work
ENTRYPOINT ["run_dcm2bids"]


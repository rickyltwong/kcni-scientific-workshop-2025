# Supplementary Materials

## Launching Containers via the API

If you're comfortable with XNAT's REST endpoints, you can skip the UI and launch containers directly. Most people should stick with the UI—it's less error-prone.

### IDs for workshop-exercise-1:

- `command-id`: 86
- `wrapper-id`: 92
- `wrapper-name`: exercise-1-session
- `root-element-name`: session
- `project`: TST10_CMH
- `session`: /experiments/CAMH_NeuroInformatics_E46307

Note that command ID and 

---

#### Check what parameters you need:

```bash
curl -u USER:PASS \
  "https://xnat.camh.ca/xnat/xapi/projects/TST10_CMH/wrappers/92/launch?session=/experiments/CAMH_NeuroInformatics_E46307"
```

#### Actually launch it:

```bash
curl -u USER:PASS \
  -H "Content-Type: application/json" \
  -X POST \
  "https://xnat.camh.ca/xnat/xapi/projects/TST10_CMH/wrappers/92/launch" \
  -d '{"session": "/experiments/CAMH_NeuroInformatics_E46307"}'
```

#### You can also launch by name instead of ID:

```bash
curl -u USER:PASS -H "Content-Type: application/json" -X POST \
  "https://xnat.camh.ca/xnat/xapi/projects/TST10_CMH/commands/86/wrappers/exercise-1-session/launch" \
  -d '{"session": "/experiments/CAMH_NeuroInformatics_E46307"}'
```

**Quick note on commands vs wrappers:**  
Commands define the image-level stuff (inputs, outputs, what actually runs). Wrappers bind that to XNAT (where data comes from, where it goes).  
Admins usually create both; regular users just launch them. You can find available IDs at `/xapi/projects/{project}/commands/available`.

---

## Building a Docker Image

Here's a straightforward Dockerfile for dcm2bids (matches workshop Example 2):

```Dockerfile
FROM python:3.10-slim

ARG DCM2BIDS_VERSION=3.2.0
ARG DCM2NIIX_VERSION=v1.0.20240202

RUN apt-get update && \
    apt-get install -y --no-install-recommends wget unzip ca-certificates libglib2.0-0 && \
    rm -rf /var/lib/apt/lists/*

RUN wget -q https://github.com/rordenlab/dcm2niix/releases/download/${DCM2NIIX_VERSION}/dcm2niix_lnx.zip && \
    unzip dcm2niix_lnx.zip && mv dcm2niix /usr/local/bin/ && rm -f dcm2niix_lnx.zip

RUN pip install --no-cache-dir dcm2bids==${DCM2BIDS_VERSION}

# Wrapper script that pulls subject/session IDs out of the XNAT session label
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
```

**Build and push:**
```bash
docker build -t <your_dockerhub_username>/dcm2bids-ws:3.2.0 kcni-scientific-workshop-2025/example_2
docker push <your_dockerhub_username>/dcm2bids-ws:3.2.0
```

---

## Example 2: dcm2bids

- The entrypoint script parses session labels like `TST10_CMH_1210_01_SE01_MR` into `sub=1210, ses=01`, so you don't have to enter them manually.
- The `command.json` file only needs `[SESRAW]` (from session.label) and the config file (pulled from the project resource at `BIDS/config.json`).
- Typical mounts:
    - `/input/SCANS` — session DICOMs
    - `/config` — project resource BIDS containing config.json
    - `/output` — gets saved back to session resource BIDS

---

## Example 3: Full Stack (Dockerfile + Python)

This one processes DICOMs with a Python script and writes an operation log.

- The setup: base image is `python:3.10-slim`, install `pydicom` and `dcm2niix`, copy in your `run.py`, set entrypoint to `python /app/run.py`.
- The script reads environment variables like `XNAT_WORKFLOW_ID` and `XNAT_USER`, processes DICOMs from `/input`, summarizes headers, optionally runs `dcm2niix`, and writes `/output/operation_log.json`.

**Build and push:**
```bash
docker build -t <your_dockerhub_username>/dicom-oplog:1.0.0 kcni-scientific-workshop-2025/example_3
docker push <your_dockerhub_username>/dicom-oplog:1.0.0
```

Launch is similar to Example 2—pick your session, point to the config resource if needed, outputs land in the session resource you specify.

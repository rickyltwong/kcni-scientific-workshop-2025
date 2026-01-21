FROM python:3.10-slim

ARG DCM2NIIX_VERSION=v1.0.20240202

RUN apt-get update && \
    apt-get install -y --no-install-recommends wget unzip ca-certificates && \
    rm -rf /var/lib/apt/lists/*

RUN wget -q https://github.com/rordenlab/dcm2niix/releases/download/${DCM2NIIX_VERSION}/dcm2niix_lnx.zip && \
    unzip dcm2niix_lnx.zip && \
    mv dcm2niix /usr/local/bin/ && \
    rm -f dcm2niix_lnx.zip

COPY convert_scan.py /usr/local/bin/convert_scan.py

WORKDIR /work

ENTRYPOINT ["python", "/usr/local/bin/convert_scan.py"]


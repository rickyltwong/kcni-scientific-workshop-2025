# KCNI Scientific Computing Workshop 2025: XNAT Container Service

A hands-on guide to developing commands for the XNAT Container Service.

## Overview

Three artifacts are used to develop commands for the XNAT Container Service:

| Artifact | Required | Purpose |
|----------|----------|---------|
| `command.json` | Always | Describes the image, mounts, inputs/outputs, and XNAT bindings |
| `Dockerfile` | Sometimes | Only needed if you require dependencies not in the base image |
| Python/Shell script | Sometimes | Custom logic executed inside the container |

---

## Example 1: User Stamp

**Complexity:** Beginner  
**Artifacts needed:** `command.json` only

A minimal example demonstrating:
- Using a standard base image (`alpine:3.19`) — no custom Dockerfile needed
- Inline shell command in `command-line`
- Session-level context and output

### What it does

Creates a text file containing:
- XNAT workflow ID
- Timestamp (Toronto timezone)
- Username

Output is saved to session resource `PIPELINE_RUN_TEST_LOG`.

### Files

```
example_1/
└── command.json
```

### Key concepts demonstrated

- `override-entrypoint: true` — allows inline shell commands
- `contexts: ["xnat:imageSessionData"]` — runs on any imaging session
- `external-inputs` with `type: Session` — receives the session object
- `output-handlers` — uploads output to session resource

---

## Example 2: dcm2bids

**Complexity:** Intermediate  
**Artifacts needed:** `command.json` + `Dockerfile`

Convert DICOM to BIDS format using dcm2bids, with configuration loaded from a project-level resource.

### What it does

1. Reads DICOM files from the session
2. Loads `config.json` from project resource `BIDS`
3. Parses subject/session IDs from the session label
4. Runs dcm2bids to produce BIDS-compliant outputs
5. Saves results to session resource `BIDS`

### Files

```
example_2/
├── command.json
├── Dockerfile
└── project-resource/
    └── config.json      # Example dcm2bids config (upload to project BIDS resource)
```

### Build the image

```bash
cd example_2
docker build -t xnatnip/dcm2bids-ws:3.2.0 .
docker push xnatnip/dcm2bids-ws:3.2.0
```

### Key concepts demonstrated

- Custom `Dockerfile` with dcm2niix + dcm2bids installed
- Shell wrapper script (`run_dcm2bids`) to parse session labels
- `derived-inputs` chain: Session → Subject → Project → Resource → File
- `matcher` to find specific resources (`@.label == 'BIDS'`)
- `provides-files-for-command-mount` to mount files from XNAT objects
- `provides-value-for-command-input` to pass derived values to command

### Prerequisites

Upload `config.json` to project-level resource named `BIDS` before running.

---

## Example 3: Scan to NIfTI

**Complexity:** Advanced  
**Artifacts needed:** `command.json` + `Dockerfile` + `Python script`

A full-featured example using all three artifact types. Converts individual scan DICOMs to NIfTI with metadata extraction and validation.

### What it does

1. User selects which scan(s) to convert from the session
2. For each selected scan:
   - Runs dcm2niix to convert DICOM → NIfTI
   - Parses JSON sidecar for metadata (TR, TE, dimensions, etc.)
   - Validates conversion (checks output files exist)
   - Generates `conversion_report.json` with summary
3. Saves NIfTI + sidecar + report to scan-level resource `NIFTI`

### Files

```
example_3/
├── command.json
├── Dockerfile
└── convert_scan.py     # Python orchestration script
```

### Build the image

```bash
cd example_3
docker build -t xnatnip/scan-nifti-ws:1.0.0 .
docker push xnatnip/scan-nifti-ws:1.0.0
```

### Key concepts demonstrated

- Python script as container entrypoint
- Scan-level output (`as-a-child-of: scan`) — output goes to individual scan resources
- `matcher` to filter scans with DICOM resources
- `user-settable: true` on scan input — user can select which scans to process
- `derived-from-xnat-object-property: id` — extract scan ID for filename

### Output per scan

| File | Description |
|------|-------------|
| `<scan_id>.nii.gz` | Converted NIfTI image |
| `<scan_id>.json` | dcm2niix sidecar (BIDS metadata) |
| `conversion_report.json` | Metadata summary + validation status |

---

## Quick Reference: command.json Structure

```
command.json
├── name, label, description, version
├── image                    # Docker image to use
├── command-line             # What to execute (with replacement keys)
├── mounts[]                 # Directories to mount in container
├── inputs[]                 # Command-level inputs (replacement keys)
├── outputs[]                # Files to upload back to XNAT
└── xnat[]                   # XNAT wrapper(s)
    ├── contexts[]           # Where command appears (session/scan type)
    ├── external-inputs[]    # Root XNAT object(s) passed in
    ├── derived-inputs[]     # Values derived from external inputs
    └── output-handlers[]    # How to upload outputs back to XNAT
```

---

## Recommended Project Structure

```
my-xnat-pipeline/
├── Dockerfile
├── command.json
├── main.py                  # Your processing script
├── requirements.txt         # Python dependencies
├── README.md
├── test_input/              # Sample data for local testing
│   ├── session1/
│   └── session2/
└── test_output/
```

---

## Resources

- [XNAT Container Service Documentation](https://wiki.xnat.org/container-service/)
- [dcm2niix](https://github.com/rordenlab/dcm2niix)
- [dcm2bids](https://unfmontreal.github.io/Dcm2Bids/)

## Author

Ricky Wong, KCNI 
ricky.wong@camh.ca
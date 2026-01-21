# Example 1: User Stamp

A minimal example demonstrating how to create a `command.json` for XNAT Container Service.

## What it does

Creates a timestamped log file containing:
- XNAT workflow ID
- Timestamp (Toronto timezone)
- Username

The log file is saved to a session resource called `PIPELINE_RUN_TEST_LOG`.

## Artifacts

- **`command.json`** - The XNAT instruction file (only artifact needed for this example)

## Key Concepts Demonstrated

### 1. Using a Standard Base Image
```json
"image": "alpine:3.19"
```
No custom Dockerfile needed - uses a standard lightweight Linux image.

### 2. Inline Shell Command
```json
"command-line": "set -eu; export TZ=America/Toronto; workflow=${XNAT_WORKFLOW_ID:-unknown}; ..."
```
The entire processing logic is in the `command-line` field. XNAT environment variables (`XNAT_WORKFLOW_ID`, `XNAT_USER`) are automatically available.

### 3. Output Mount
```json
"mounts": [
  {
    "name": "log-out",
    "writable": true,
    "path": "/output"
  }
]
```
Defines where the container writes output files.

### 4. Output Definition
```json
"outputs": [
  {
    "name": "log-file",
    "mount": "log-out",
    "path": ".",
    "glob": "*.txt"
  }
]
```
Tells XNAT to collect all `.txt` files from the output mount.

### 5. XNAT Binding
```json
"xnat": [{
  "contexts": ["xnat:imageSessionData"],
  "external-inputs": [{
    "name": "session",
    "type": "Session"
  }],
  "output-handlers": [{
    "accepts-command-output": "log-file",
    "as-a-child-of": "session",
    "type": "Resource",
    "label": "PIPELINE_RUN_TEST_LOG"
  }]
}]
```

**The four essential questions answered:**
1. **Which image?** `alpine:3.19`
2. **What command?** Shell script that creates timestamped log file
3. **Data in?** None (no inputs needed)
4. **Data out?** `.txt` files → session resource `PIPELINE_RUN_TEST_LOG`

## Running the Command

1. Upload `command.json` to XNAT (via admin interface)
2. Navigate to any imaging session in XNAT
3. Select "Exercise 1: User stamp" from the command menu
4. Launch the command
5. Check the session's `PIPELINE_RUN_TEST_LOG` resource for the output file

## File Structure

```
example_1/
└── command.json
```

## Takeaways

- **Simplest possible example** - only `command.json` needed
- **No custom code** - uses inline shell commands
- **No Dockerfile** - uses standard base image
- **Session-level output** - results stored in session resource
- **XNAT environment variables** - automatically available (`XNAT_WORKFLOW_ID`, `XNAT_USER`)

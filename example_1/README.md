# Introdcution of command.json

command.json (it doesn't have to be called command.json, it's just a convention by XNAT developers) is a configuration file for a command that will be run by the XNAT Container Service. It is used to define the command, the inputs, the outputs, and the environment variables.

Essentially, the json file is a collection of properties that describes the docker image, which will be used to run the command. It also describes what inputs and outputs are needed and how they should be handled.

```json
{
    "name": "",                     // unique-ish command id
    "label": "",                    // short display name
    "description": "",              // human-readable summary
    "version": "",                  // command doc version
    "schema-version": "1.0",        // always 1.0 for CS commands
    "type": "docker",               // image type (docker supported)
    "info-url": "",                 // link to docs/help
    "image": "",                    // repo/image:tag to run
    "index": "",                    // registry index (docker images)
    "hash": "",                     // image sha hash (docker images)
    "working-directory": "",        // cwd for command execution
    "command-line": "",             // templated CLI executed in container
    "command-metadata": {},         // authors/citation/extra metadata
    "reserve-memory": "",           // MB guaranteed
    "limit-memory": "",             // MB hard limit
    "limit-cpu": "",                // CPU share ceiling (e.g., 1.5)
    "override-entrypoint": false,   // replace image entrypoint?
    "runtime": "nvidia",            // alternative runtime (standalone)
    "ipc-mode": "host",             // docker IPC mode
    "shm-size": "1073741824",       // /dev/shm size bytes
    "network": "xnat-services",     // docker network to join
    "container-name": "",           // explicit container name
    "container-labels": {},         // docker labels
    "generic-resources": {},        // scheduler resources (swarm)
    "ulimits": {},                  // per-container ulimits
    "mounts": [
        {
            "name": "",             // mount handle name
            "writable": false,      // allow writes?
            "path": ""              // container path for the mount
        }
    ],
    "environment-variables": {      // env vars (values can be templated)
        "envName1": "envVal1",
        "envName2": "#inputReplacementKey#"
    },
    "ports": {                      // container:host port mappings
        "80": "8080",
        "22": "52222"
    },
    "inputs": [
        {
            "name": "",             // input id
            "description": "",      // what this input is
            "type": "",             // string/boolean/Session/Scan/etc
            "required": true,       // must be provided?
            "matcher": "",          // filter expression for XNAT objects
            "default-value": "",    // fallback value
            "replacement-key": "",  // token used in templates
            "command-line-flag": "",// flag to prefix on CLI
            "command-line-separator": "", // separator between flag/value
            "true-value": "",       // rendered when boolean true
            "false-value": ""       // rendered when boolean false
        }
    ],
    "outputs": [
        {
            "name": "",             // output id
            "description": "",      // what the output is
            "required": true,       // must be captured?
            "mount": "",            // mount name to read from
            "glob": ""              // file pattern to collect
        }
    ],
    "secrets": [
         {
            "source": {"type": "", "identifier": "", ...},      // where secret comes from
            "destination": {"type": "", "identifier": "", ...}  // how secret is exposed
         }
    ],
    "xnat": [
        {
            "name": "",                 // wrapper name
            "description": "",          // wrapper description
            "contexts": [""],           // allowed XNAT objects (project/session/scan)
            "external-inputs": [
                {
                    "name": "",                     // wrapper input id
                    "description": "",              // what it is
                    "type": "",                     // XNAT object type
                    "matcher": "",                  // filter to select child
                    "default-value": "",            // default wrapper value
                    "user-settable": true,          // exposed to user?
                    "provides-value-for-command-input": "",   // maps to command input
                    "provides-files-for-command-mount": "",   // maps files to mount
                    "via-setup-command": "repo/image:version[:commandname]" // optional setup
                }
            ],
            "derived-inputs": [
                {
                    "name": "",                     // derived input id
                    "description": "",              // what it is
                    "type": "",                     // XNAT object type
                    "matcher": "",                  // filter to select child
                    "default-value": "",            // default derived value
                    "user-settable": true,          // exposed to user?
                    "provides-value-for-command-input": "",   // maps to command input
                    "provides-files-for-command-mount": "",   // maps files to mount
                    "via-setup-command": "repo/image:version[:commandname]", // optional setup
                    "derived-from-wrapper-input": "",         // parent wrapper input
                    "derived-from-xnat-object-property": ""   // property to extract
                }
            ],
            "output-handlers": [
                {
                    "name": "",                     // handler id
                    "type": "",                     // Resource/Assessor/etc
                    "accepts-command-output": "",   // which output it saves
                    "via-wrapup-command": "",       // optional wrapup
                    "as-a-child-of-wrapper-input": "", // parent wrapper input
                    "label": ""                     // resource/assessor label
                }
            ]
        }
    ],
    "visibility": "public"           // public/private visibility
}
```

## Must-fill fields (minimum to run)
- `name`, `label`, `description`, `version`, `schema-version`
- `type` (this must be `docker`)
- `image` (the docker image to use)
- `command-line` (the command to run)
- `mounts` (at least one for input or output)
- `outputs` (with `mount` + `glob` to capture files)
- `xnat` wrapper block: `contexts`, at least one `external-input` (e.g., session/scan/project), and an `output-handler` pointing to a resource (the resource to store the output)

## Fields explanation
- **Metadata & visibility**: 
    - `name`: the name of this configuration (will be shown in the UI)
    - `label`, 
    `description`, `version`, `schema-version`, `info-url`, `visibility`
- **Image & execution**: `type`, `image`, optional `index`/`hash`, `working-directory`, `command-line`, `override-entrypoint`, `runtime`, `network`, `ipc-mode`, `shm-size`, `container-name`, `command-metadata`
- **Computing resources**: `reserve-memory`, `limit-memory`, `limit-cpu`, `generic-resources`, `ulimits`
- **Mounts & environment**: `mounts`, `environment-variables`, `ports`, `container-labels`
- **Inputs / outputs / secrets**: `inputs` (with `replacement-key`, flags, defaults), `outputs` (with `mount` + `glob`), `secrets`
- **XNAT binding (wrappers)**: `xnat` → `contexts`, `external-inputs`, `derived-inputs`, `output-handlers`

Notes:
- XNAT prepends `/bin/sh -c` to `command-line`; use `/bin/bash -lc` yourself if you need bash and your image has it.
- `ports` are for interactive/service containers; most batch commands leave them empty.
- Use `command-line-flag`, `command-line-separator`, `true-value`, `false-value` to control how inputs render for your CLI.
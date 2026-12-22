# ovos-hivemind-pipeline-plugin
<!-- agent-hint
covers: what the pipeline stage does, its known limit and how it is set up
source: ovos_hivemind_pipeline/__init__.py, pyproject.toml
generated: no
verify: python3 -c 'import re,json,pathlib;t=pathlib.Path("README.md").read_text();[json.loads(b) for b in re.findall(r"^```json\n(.*?)^```",t,re.S|re.M)];[compile(b,"x","exec") for b in re.findall(r"^```python\n(.*?)^```",t,re.S|re.M)]' && grep -q 'opm.pipeline' pyproject.toml
see: docs/index.md
-->

`ovos-hivemind-pipeline-plugin` runs in an OVOS device and asks a HiveMind server: it is an [intent pipeline](https://openvoiceos.github.io/ovos-technical-manual/pipelines_overview/) stage that sends an utterance to [hivemind-core](https://github.com/JarbasHiveMind/HiveMind-core) and speaks the answer on the device.

## The plugin does not complete the connection

The plugin opens the websocket but never calls `connect()` of the HiveMind client, so no handshake happens. No utterance reaches the server. The device speaks the error dialog for every utterance that reaches this stage. Do not add the plugin to a device that must answer.

## Setup

On the server, add a client that may send utterances:

```bash
hivemind-core add-client --name kitchen --allow recognizer_loop:utterance
```

On the device, install the plugin and save the identity. The plugin reads the shared identity file, so `set-identity` needs `--shared`.

```bash
uv pip install --prerelease=allow ovos-hivemind-pipeline-plugin
hivemind-client --shared set-identity --key <access key> --password <password> \
    --host ws://<server address> --port 5678 --siteid kitchen
hivemind-client test-identity
```

Add the stage at the end of the pipeline in `~/.config/mycroft/mycroft.conf`. Keep the stages that the device uses before it.

```json
{
  "intents": {
    "pipeline": [
      "ovos-adapt-pipeline-plugin-high",
      "ovos-padatious-pipeline-plugin-high",
      "ovos-fallback-pipeline-plugin-high",
      "ovos-hivemind-pipeline-plugin"
    ],
    "ovos-hivemind-pipeline-plugin": {
      "name": "Hive Mind",
      "confirmation": true
    }
  }
}
```

An utterance that reaches the stage gives this on the local bus, with a server that runs:

```text
local speak: Let me ask Hive Mind
local speak: I was not able to get an answer from Hive Mind
```

## Documentation

| Page | What you get there |
| :--- | :--- |
| [Index](docs/index.md) | a short start and the reading order |
| [Configuration](docs/configuration.md) | the identity file, the pipeline order and the settings |
| [Pipeline integration](docs/pipeline-integration.md) | what the stage does with an utterance |
| [Slave mode](docs/slave-mode.md) | the setting that shares the local bus with the server |

## License

Apache 2.0. See [LICENSE](LICENSE).

# ovos-hivemind-pipeline-plugin
<!-- agent-hint
covers: what the pipeline stage does, how to install it and how to get a first answer
source: ovos_hivemind_pipeline/__init__.py, pyproject.toml
generated: no
verify: python3 -c 'import re,json,pathlib;t=pathlib.Path("README.md").read_text();[json.loads(b) for b in re.findall(r"^```json\n(.*?)^```",t,re.S|re.M)];[compile(b,"x","exec") for b in re.findall(r"^```python\n(.*?)^```",t,re.S|re.M)]' && grep -q 'opm.pipeline' pyproject.toml
see: docs/index.md
-->

`ovos-hivemind-pipeline-plugin` is an [intent pipeline](https://openvoiceos.github.io/beta-technical-manual/pipelines-overview/) stage for an OpenVoiceOS device. It sends an utterance to [hivemind-core](https://github.com/JarbasHiveMind/HiveMind-core), and the device speaks the answer. The device keeps its own skills and uses the server for the utterances that reach this stage.

## Install

Install the plugin in the Python environment of `ovos-core`. It needs Python 3.10 or later.

```bash
uv pip install --prerelease=allow "ovos-hivemind-pipeline-plugin>=0.1.2a1"
```

Use the prerelease. The stable release 0.0.3 does not complete the connection to hivemind-core. The install also gives you the `hivemind-client` command.

## Quickstart

### On the server

Set up hivemind-core with an agent, as in [Install and run a server](https://github.com/JarbasHiveMind/HiveMind-core/blob/dev/docs/install-and-run.md). The agent answers the utterances. A server with no agent gives no answer.

Add one client for this plugin, permit its message type, and start the server:

```bash
hivemind-core add-client --name kitchen-pipeline
hivemind-core allow-msg recognizer_loop:utterance <node id>
hivemind-core listen
```

`add-client` prints the node id, the access key and the password. A new client can send nothing until `allow-msg` permits the message type.

### On the device

Save the identity of the plugin and test it:

```bash
hivemind-client --app ovos-hivemind-pipeline-plugin set-identity \
    --key <access key> --password <password> \
    --host ws://<server address> --port 5678 --siteid kitchen
hivemind-client --app ovos-hivemind-pipeline-plugin test-identity
```

A good identity gives this line:

```text
== Identity successfully connected to HiveMind!
```

Add the stage to the pipeline in `~/.config/mycroft/mycroft.conf`, then restart `ovos-core`:

```json
{
  "intents": {
    "pipeline": [
      "ovos-stop-pipeline-plugin-high",
      "ovos-converse-pipeline-plugin",
      "ovos-padatious-pipeline-plugin-high",
      "ovos-adapt-pipeline-plugin-high",
      "ovos-fallback-pipeline-plugin-medium",
      "ovos-hivemind-pipeline-plugin"
    ],
    "ovos-hivemind-pipeline-plugin": {
      "name": "Hive Mind",
      "confirmation": true
    }
  }
}
```

This list is an example. Your list replaces the default list of OpenVoiceOS, so keep each stage that your device needs.

When an utterance reaches the stage, the device says a sentence such as `Let me ask Hive Mind`. Then it speaks the answer of the server.

## Documentation

| Page | What you get there |
| :--- | :--- |
| [Index](docs/index.md) | the reading order |
| [Configuration](docs/configuration.md) | the identity, the pipeline order, the settings and the failures |
| [Pipeline integration](docs/pipeline-integration.md) | what the stage does with an utterance |
| [Slave mode](docs/slave-mode.md) | the setting that connects the local bus to the server |
| [Nested hives](https://jarbashivemind.github.io/HiveMind-community-docs/concepts/nested-hives/) | the HiveMind community docs on a server above another one |

## License

Apache 2.0. See [LICENSE](LICENSE).

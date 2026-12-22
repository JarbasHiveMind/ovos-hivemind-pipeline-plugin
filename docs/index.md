# ovos-hivemind-pipeline-plugin documentation
<!-- agent-hint
covers: the reading order of the docs and one line for each page
source: docs/
generated: no
verify: diff <(ls docs/*.md | grep -v index.md | xargs -n1 basename | sort) <(grep -o '([a-z0-9-]*\.md)' docs/index.md | tr -d '()' | sort -u)
see: ../README.md
-->

The plugin is a pipeline stage that asks a HiveMind server when the earlier stages have no match.

## The plugin does not complete the connection

The plugin opens the websocket but never calls `connect()` of the HiveMind client, so no handshake happens. No utterance reaches the server. The device speaks the error dialog for every utterance that reaches this stage. Do not add the plugin to a device that must answer.

## Quickstart

```bash
uv pip install --prerelease=allow ovos-hivemind-pipeline-plugin
```

The [README](../README.md#setup) has the identity and the pipeline setting.

## Pages

| Page | What you get there |
| :--- | :--- |
| [Configuration](configuration.md) | the identity file, the pipeline order and the settings |
| [Pipeline integration](pipeline-integration.md) | what the stage does with an utterance |
| [Slave mode](slave-mode.md) | the setting that shares the local bus with the server |

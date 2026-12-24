# ovos-hivemind-pipeline-plugin documentation
<!-- agent-hint
covers: the reading order of the docs and one line for each page
source: docs/
generated: no
verify: diff <(ls docs/*.md | grep -v index.md | xargs -n1 basename | sort) <(grep -o '([a-z0-9-]*\.md)' docs/index.md | tr -d '()' | sort -u)
see: ../README.md
-->

The plugin lets an OpenVoiceOS device ask a HiveMind server. Its pipeline stage takes each utterance that reaches it and sends it to the server.

## Quickstart

```bash
uv pip install --prerelease=allow "ovos-hivemind-pipeline-plugin>=0.1.2a1"
```

The [README](../README.md#quickstart) gives the steps on the server and on the device.

## Pages

| Page | What you get there |
| :--- | :--- |
| [Configuration](configuration.md) | the identity, the pipeline order, the settings and the failures |
| [Pipeline integration](pipeline-integration.md) | what the stage does with an utterance |
| [Slave mode](slave-mode.md) | the setting that connects the local bus to the server |

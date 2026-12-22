# Configuration
<!-- agent-hint
covers: the identity file, the pipeline order and the settings
source: ovos_hivemind_pipeline/__init__.py:HiveMindPipeline.__init__
generated: no
verify: python3 -c 'import re,json,pathlib;t=pathlib.Path("docs/configuration.md").read_text();[json.loads(b) for b in re.findall(r"^```json\n(.*?)^```",t,re.S|re.M)];[compile(b,"x","exec") for b in re.findall(r"^```python\n(.*?)^```",t,re.S|re.M)]' && grep -q 'allow_selfsigned' ovos_hivemind_pipeline/__init__.py
see: pipeline-integration.md
-->

This page sets the server, the place of the stage and its settings.

## Identity

The host, port, access key, password and site id come from `~/.config/hivemind/_identity.json`. Write it with `hivemind-client --shared set-identity`, as in the [README](../README.md#setup). Without `--shared`, the command does not create this file. With no identity, the plugin cannot load: the client raises `NodeIdentity not set`.

## Pipeline and settings

The stage matches every utterance, so put it last. The settings are in `mycroft.conf`, under `intents`:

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

| Key | Default | Effect |
| :--- | :--- | :--- |
| `name` | `Hive Mind` | name in the spoken dialogs |
| `confirmation` | `true` | speak a sentence before the utterance is sent |
| `slave_mode` | `false` | share the local bus with the server ([Slave mode](slave-mode.md)) |
| `allow_selfsigned` | `false` | accept a self-signed TLS certificate |

The dialogs are in `ovos_hivemind_pipeline/locale/`, one folder for each language.

---
[← Index](index.md) · [Home](index.md) · [Pipeline integration →](pipeline-integration.md)

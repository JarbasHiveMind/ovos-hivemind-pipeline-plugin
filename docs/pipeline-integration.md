# Pipeline integration
<!-- agent-hint
covers: what the stage does with an utterance
source: ovos_hivemind_pipeline/__init__.py
generated: no
verify: python3 -c 'import re,json,pathlib;t=pathlib.Path("docs/pipeline-integration.md").read_text();[json.loads(b) for b in re.findall(r"^```json\n(.*?)^```",t,re.S|re.M)];[compile(b,"x","exec") for b in re.findall(r"^```python\n(.*?)^```",t,re.S|re.M)]' && grep -q 'hivemind:ask' ovos_hivemind_pipeline/__init__.py
see: slave-mode.md
-->

This page follows an utterance through the stage.

## The path of an utterance

```mermaid
sequenceDiagram
    participant O as OVOS pipeline
    participant P as this stage
    participant H as HiveMind server
    O->>P: match(utterances, lang)
    P-->>O: match hivemind:ask
    O->>P: hivemind:ask
    P->>P: speak "asking"
    P->>H: recognizer_loop:utterance
    H-->>P: speak or ovos.utterance.speak
    P->>P: speak on the device
```

1. `match()` returns a match for every utterance that reaches it.
2. With `confirmation`, the device says that it asks the server.
3. The stage sends the first utterance and its language.
4. With `slave_mode` off, each `speak` from the server is spoken on the device.
5. When the client raises an error on send, the device speaks `hivemind_error.dialog`.

## The plugin does not complete the connection

The plugin opens the websocket but never calls `connect()` of the HiveMind client, so no handshake happens. No utterance reaches the server. The device speaks the error dialog for every utterance that reaches this stage. Do not add the plugin to a device that must answer.

So steps 3 and 4 do not happen, and step 5 does.

---
[← Configuration](configuration.md) · [Home](index.md) · [Slave mode →](slave-mode.md)

# Pipeline integration
<!-- agent-hint
covers: the connection at start and what the stage does with an utterance
source: ovos_hivemind_pipeline/__init__.py
generated: no
verify: python3 -c 'import re,json,pathlib;t=pathlib.Path("docs/pipeline-integration.md").read_text();[json.loads(b) for b in re.findall(r"^```json\n(.*?)^```",t,re.S|re.M)];[compile(b,"x","exec") for b in re.findall(r"^```python\n(.*?)^```",t,re.S|re.M)]' && grep -q 'hivemind:ask' ovos_hivemind_pipeline/__init__.py
see: slave-mode.md
-->

This page follows the connection and one utterance through the stage.

## The connection

The plugin connects to the server when `ovos-core` loads it. It connects in its own thread, so a slow server does not block `ovos-core`. When the server is not there, the client keeps trying. When `ovos-core` shuts the plugin down, the client closes.

## The path of an utterance

This diagram shows the default setting, with `slave_mode` off:

```mermaid
sequenceDiagram
    participant O as ovos-core
    participant P as this stage
    participant S as hivemind-core
    O->>P: match(utterances, lang)
    P-->>O: match hivemind:ask
    O->>P: hivemind:ask
    P->>P: speak the "asking" dialog
    P->>S: recognizer_loop:utterance
    S-->>P: speak or ovos.utterance.speak
    P->>P: speak on the device
```

1. `match()` returns a match for every utterance that reaches it.
2. With `confirmation` on, the device says that it asks the server.
3. The stage sends the first utterance of the list and its language.
4. With `slave_mode` off, the plugin speaks each `speak` or `ovos.utterance.speak` message of the server on the device.

With `slave_mode` off, the plugin keeps only the text of the answer. It does not pass `expect_response` from the server message. The other messages of the server do not reach the local bus.

## No session, no answer

The stage sends only after the handshake with the server is complete. With no session, or when the send raises an error, the device speaks `hivemind_error.dialog`.

The plugin does not wait for the answer and sets no time limit. When the server sends no `speak` or `ovos.utterance.speak` message, the device says nothing more.

With `slave_mode` on, the client puts the messages of the server on the local bus. See [Slave mode](slave-mode.md).

---
[← Configuration](configuration.md) · [Home](index.md) · [Slave mode →](slave-mode.md)

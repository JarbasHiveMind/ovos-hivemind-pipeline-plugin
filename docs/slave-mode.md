# Slave mode
<!-- agent-hint
covers: what slave_mode changes and why it has no effect without a connection
source: ovos_hivemind_pipeline/__init__.py
generated: no
verify: python3 -c 'import re,json,pathlib;t=pathlib.Path("docs/slave-mode.md").read_text();[json.loads(b) for b in re.findall(r"^```json\n(.*?)^```",t,re.S|re.M)];[compile(b,"x","exec") for b in re.findall(r"^```python\n(.*?)^```",t,re.S|re.M)]' && grep -q 'internal_bus' ovos_hivemind_pipeline/__init__.py
see: index.md
-->

This page states what `slave_mode` is for.

## The plugin does not complete the connection

The plugin opens the websocket but never calls `connect()` of the HiveMind client, so no handshake happens. No utterance reaches the server. The device speaks the error dialog for every utterance that reaches this stage. Do not add the plugin to a device that must answer.

So `slave_mode` has no effect on the messages of the server.

## What the setting does

With `slave_mode: true`, the plugin gives the local OVOS bus to the HiveMind client, with bus sharing on. The plugin then does not listen for `speak` itself. The design is that the server sees the local bus and the client handles `hive.send.upstream` from the device:

```python
bus.emit(Message("hive.send.upstream", {
    "msg_type": "bus",
    "payload": some_message.serialize()
}))
```

A server pushes a message to a client with `hive.send.downstream`, which [hivemind-ovos-agent-plugin](https://github.com/JarbasHiveMind/hivemind-ovos-agent-plugin) handles.

Slave mode gives the server wide access to the local bus. Use it only with a server that you trust, and use TLS.

## A node below another node

To connect a hivemind-core node to a node above it, use the `upstream` block in the `server.json` of hivemind-core. That connection is part of hivemind-core and does not use this plugin.

---
[← Pipeline integration](pipeline-integration.md) · [Home](index.md)

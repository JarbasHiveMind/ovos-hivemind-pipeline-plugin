# Slave mode
<!-- agent-hint
covers: what slave_mode changes and how to send messages between the two buses
source: ovos_hivemind_pipeline/__init__.py
generated: no
verify: python3 -c 'import re,json,pathlib;t=pathlib.Path("docs/slave-mode.md").read_text();[json.loads(b) for b in re.findall(r"^```json\n(.*?)^```",t,re.S|re.M)];[compile(b,"x","exec") for b in re.findall(r"^```python\n(.*?)^```",t,re.S|re.M)]' && grep -q 'internal_bus' ovos_hivemind_pipeline/__init__.py
see: index.md
-->

This page states what `slave_mode` changes and how to send messages between the device and the server.

## The setting

With `slave_mode: false`, the client uses a private bus. The server cannot put messages on the local bus. The plugin only repeats the `speak` and `ovos.utterance.speak` messages of the server.

With `slave_mode: true`, the client uses the local OpenVoiceOS bus:

- The server can put any bus message on the local bus.
- A local message goes to the server when its `destination` names the server.
- A local `hive.send.upstream` message goes to the server.
- The server does not receive the other local messages.

The plugin also sets bus sharing on the client. The client does not apply it, so the server gets no copy of the local bus. See [hivemind-websocket-client issue 368](https://github.com/JarbasHiveMind/hivemind-websocket-client/issues/368).

Slave mode gives the server wide access to the device. Use it only with a server that you trust, and use TLS.

## Device to server

With `slave_mode: true`, a component on the device sends a message with `hive.send.upstream`:

```python
bus.emit(Message("hive.send.upstream", {
    "msg_type": "bus",
    "payload": {"type": "recognizer_loop:utterance", "data": {"utterances": ["hello"], "lang": "en-US"}, "context": {}}
}))
```

For `"msg_type": "bus"`, `payload` is a dict with `type`, `data` and `context`. Do not give a serialized string or a `Message` object. The client refuses a string, and it sends nothing.

The server must permit the message type. When it does not, the client gets `hive.policy.denied`. To permit this type, run `hivemind-core allow-msg recognizer_loop:utterance <node id>` on the server.

## Server to device

On the server, a component sends a message with `hive.send.downstream`. The [hivemind-ovos-agent-plugin](https://github.com/JarbasHiveMind/hivemind-ovos-agent-plugin) handles it:

```python
bus.emit(Message("hive.send.downstream", {
    "msg_type": "bus",
    "payload": {"type": "speak", "data": {"utterance": "hello"}, "context": {}},
    "peer": "<peer id>"
}))
```

- `peer` names one connected client. Read it from `message.context["source"]` of a message that the client sent.
- Without `peer`, the server sends no `bus` message and reports no error.
- When `peer` names no connected client, the server emits `hive.client.send.error`.

## A server below another server

A hivemind-core server can connect to a server above it. In the `server.json` of the lower server, set the `upstream` block: `enabled` to `true`, `host`, `port`, and the `key` and `password` that `hivemind-core add-client` prints on the server above it. That connection is part of hivemind-core and does not use this plugin.

---
[← Pipeline integration](pipeline-integration.md) · [Home](index.md)

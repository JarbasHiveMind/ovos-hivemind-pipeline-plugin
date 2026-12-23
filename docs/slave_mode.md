# Slave Mode and Nested Hives

## What is slave mode?

With `slave_mode: false` (default), this plugin sends utterances to the server and
receives `speak` messages back over the HiveMind WebSocket. The server cannot push
messages to the local OVOS bus, because the client uses a private bus.

With `slave_mode: true`, the plugin connects the client with
`connect(bus=self.bus)`, where `self.bus` is the local OVOS bus. Then:

- The server can inject any bus message into the local OVOS bus.
- A local message whose `destination` names the server goes to the server.
- A local `hive.send.upstream` message goes to the server.

The server does not receive the other local bus messages.

## Bus message bridging

### Satellite → hub (upstream)

Any OVOS component on the satellite can push a message to the hub by emitting
`hive.send.upstream`:

```python
bus.emit(Message("hive.send.upstream", {
    "msg_type": "bus",
    "payload": {"type": "recognizer_loop:utterance", "data": {"utterances": ["hello"], "lang": "en-US"}, "context": {}}
}))
```

For `"msg_type": "bus"`, `payload` is a dict with `type`, `data` and `context`. With a serialized string or a `Message` object, the handler raises `MalformedWirePayload` and nothing is sent.

hivemind-core refuses a message type that the client is not allowed to send, and the satellite bus gets `hive.policy.denied`. To allow this type, run `hivemind-core allow-msg recognizer_loop:utterance <ID>` on the server. `hivemind-core list-clients` shows the ID.

### Hub → satellite (downstream)

From the hub side, push a message to the satellite via `hive.send.downstream`. The hub's [hivemind-ovos-agent-plugin](https://github.com/JarbasHiveMind/hivemind-ovos-agent-plugin) handles this message:

```python
bus.emit(Message("hive.send.downstream", {
    "msg_type": "bus",
    "payload": {"type": "speak", "data": {"utterance": "hello"}, "context": {}},
    "peer": "<peer id>"
}))
```

The `payload` of a `bus` message is a dict here too, not a serialized string or a `Message` object.

The `peer` value is the peer id of one connected satellite (`HiveMindClientConnection.peer` in hivemind-core). The id is `name::session_id`. If two connections share one access key and ask for the same id, hivemind-core adds a `::<8 hex>` suffix to the second id. A `bus` message is sent only when `peer` is set:

- If `peer` is missing, nothing is sent and no error is emitted.
- If `peer` names no connected satellite, the hub emits `"hive.client.send.error"`.
- The hub does not check that `peer` is the satellite you mean. An id can name a different connected satellite. An old id can belong to a new connection with the same `name::session_id`. In both cases the hub sends the message to that connection and emits no error.
- Do not build the peer id. Read it from `message.context["source"]` of a message that the satellite sent. hivemind-core sets `source` and `peer` to the peer id of the sender.
- A `propagate` or `broadcast` message goes to all connected satellites.
- An `escalate` message is dropped and no error is emitted.
- If `msg_type` is missing, the handler raises an error and sends nothing.

## Nested hives

A device can simultaneously be:

- a **hub** by running `hivemind-core`, serving its own satellites, and
- a **satellite** by running this plugin with `slave_mode: true`, connected
  to a larger hub upstream.

This allows multi-level mesh topologies where a mid-tier device aggregates a cluster
of small satellites and escalates unknown queries to a central server.

See the
[nested hives documentation](https://jarbashivemind.github.io/HiveMind-community-docs/15_nested/)
for protocol-level details.

## Security considerations

Slave mode lets the server inject any message into the local bus. Only enable it
for trusted servers. Use TLS (`ssl: true` in `hivemind-core`'s network config) in production
deployments.

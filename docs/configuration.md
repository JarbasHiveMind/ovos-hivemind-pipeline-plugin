# Configuration
<!-- agent-hint
covers: the identity, the pipeline order, the settings and the failures
source: ovos_hivemind_pipeline/__init__.py:HiveMindPipeline
generated: no
verify: python3 -c 'import re,json,pathlib;t=pathlib.Path("docs/configuration.md").read_text();[json.loads(b) for b in re.findall(r"^```json\n(.*?)^```",t,re.S|re.M)];[compile(b,"x","exec") for b in re.findall(r"^```python\n(.*?)^```",t,re.S|re.M)]' && grep -q 'allow_selfsigned' ovos_hivemind_pipeline/__init__.py
see: pipeline-integration.md
-->

This page sets the server connection, the place of the stage and its settings.

## Identity

The plugin reads the server address, port, access key, password and site id from its identity file:

```text
~/.config/hivemind/ovos-hivemind-pipeline-plugin/_identity.json
```

`XDG_CONFIG_HOME` replaces `~/.config` when you set it. Write the file with `hivemind-client`:

```bash
hivemind-client --app ovos-hivemind-pipeline-plugin set-identity \
    --key <access key> --password <password> \
    --host ws://<server address> --port 5678 --siteid kitchen
```

When this file does not exist, the plugin reads the shared file `~/.config/hivemind/_identity.json` and logs a warning. With no identity in either file, the plugin does not load.

The first connection creates a key file next to the identity file. hivemind-core stores the public key of the client at that time. It refuses the same access key with another key. Give the plugin its own access key, and do not reuse the key of a satellite.

## Pipeline order

The stage matches every utterance that reaches it. A stage after it never runs. Put it after each stage that must try first. A stage before it that answers every utterance keeps the utterances from this stage.

The entry point name is `ovos-hivemind-pipeline-plugin`. Use this name in the `pipeline` list and as the key of the settings.

## Settings

The settings are in `mycroft.conf`, under `intents`:

```json
{
  "intents": {
    "ovos-hivemind-pipeline-plugin": {
      "name": "Hive Mind",
      "confirmation": true,
      "slave_mode": false,
      "allow_selfsigned": false
    }
  }
}
```

| Key | Default | Effect |
| :--- | :--- | :--- |
| `name` | `Hive Mind` | the name in the spoken dialogs |
| `confirmation` | `true` | the device speaks a sentence before it sends the utterance |
| `slave_mode` | `false` | the client uses the local bus ([Slave mode](slave-mode.md)) |
| `allow_selfsigned` | `false` | with `true`, the client does not check the TLS certificate of a `wss://` server |

The dialogs are in `ovos_hivemind_pipeline/locale/`, one folder for each language.

## When the device gets no answer

Run this command first. It connects with the identity of the plugin:

```bash
hivemind-client --app ovos-hivemind-pipeline-plugin test-identity
```

The command tests the connection and the credentials. It does not test the agent or the permitted message types. A success report does not show that the server accepted the key of the device.

The command also accepts every TLS certificate. When the command connects to a `wss://` server and the plugin does not, set `allow_selfsigned` to `true`, or give the server a certificate that the device trusts.

| What you see | Cause | What to do |
| :--- | :--- | :--- |
| the `ovos-core` log shows `NodeIdentity not set` | no identity file has an access key and a password | write the identity, then restart `ovos-core` |
| the device speaks the error dialog | the plugin has no session with the server | make sure that the server runs, then run `test-identity` |
| the log shows `hivemind-core did not answer yet` | the server did not answer the first connection | start the server; the client keeps trying |
| the log shows `HiveMind refused this identity: invalid api key` | the server does not accept the access key | correct the identity, then restart `ovos-core` |
| the log shows `HiveMind refused this identity: too many failed handshakes` | the password is wrong, or the device presents another key than before | correct the password, or reset the key on the server as described below the table, then restart `ovos-core` |
| the log shows `HiveMind refused this identity: password below strength policy` | the password that the server holds for this client is too weak | add a client with `hivemind-core add-client` without `--password`, permit its message type, write the new identity, then restart `ovos-core` |
| the log shows `Noise handshake FAILED (wrong password or tampered negotiation)` | the password is wrong | correct the identity, then restart `ovos-core` |
| the confirmation, then silence | the server does not permit the message type, or it has no agent | run `hivemind-core allow-msg recognizer_loop:utterance <node id>` and read the server log |

After a reinstall of the server, the client can refuse the key of the server. The log then shows `HiveMind connection refused`, and the client stops. Run `hivemind-client --app ovos-hivemind-pipeline-plugin forget-server`, then restart `ovos-core`. Do this only when you know that the server changed.

When the device loses its key file, or presents another key with the same access key, the server refuses it. After some refusals the client stops. Run `hivemind-core reset-noise-pin <node id>` on the server, then restart `ovos-core`. Do this only when you know that the device changed. A `set-identity` command does not change the key file.

After repeated failed handshakes, the server refuses the access key for up to 60 seconds by default. Wait that long before you restart `ovos-core`.

---
[Home](index.md) · [Pipeline integration →](pipeline-integration.md)

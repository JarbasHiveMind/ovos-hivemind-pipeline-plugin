# AGENTS.md: ovos-hivemind-pipeline-plugin

An OVOS pipeline stage that asks a HiveMind server.

## Map

- `ovos_hivemind_pipeline/__init__.py`: `HiveMindPipeline`.
- `ovos_hivemind_pipeline/locale/`: the two dialogs for each language.
- `tests/`: unit tests.
- `tests/test_connection.py`: the plugin and its real client against hivemind-core on a loopback port.
- `tests/e2e/`: runs a server in process with `hivescope`.
- `docs/`: start at `docs/index.md`.

## Set up and test

Use your own venv in the clone, never a shared one.

```bash
uv venv && uv pip install --python .venv/bin/python --prerelease=allow -e ".[test]"
.venv/bin/pytest tests/
```

## Rules

- `__init__` does not wait for the server. The connection runs in its own thread.
- Never give the device bus to the client as `internal_bus`. The client repeats each sent message there, and `ovos-core` would handle the utterance again.
- `connect(bus=...)` selects where the messages of the server go: the device bus with `slave_mode` on, the private bus of the client with `slave_mode` off.
- Send an utterance only after the handshake. The floor pin of `hivemind_bus_client` permits a client that sends it in clear text before that.
- A test of the connection uses a real server, not a client that the test wires by hand.
- `match()` always returns a match. A condition there changes what the stage is for.
- Credentials come from the identity file only. Add no key storage here.
- The entry point name is also the config key, the skill id and the identity folder. Do not rename it.
- A dialog key that you add needs a file in every locale folder.

## Contributions

- Open a draft pull request against `dev`. Never push `dev` or `master`.
- Use conventional commits, with `feat:` only for a capability that a user can see.
- Dependencies are floor pins in `pyproject.toml`, with no lock file and no install from git.
- Do not add a GPL or AGPL dependency.
- Do not edit `version.py` or `CHANGELOG.md`.
- A regression test fails without the fix and passes with it.
- An agent opens every pull request and issue with a line that names its model and says that no person reviewed the text.

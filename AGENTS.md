# AGENTS.md: ovos-hivemind-pipeline-plugin

An OVOS pipeline stage that asks a HiveMind server.

## Map

- `ovos_hivemind_pipeline/__init__.py`: `HiveMindPipeline`.
- `ovos_hivemind_pipeline/locale/`: the two dialogs for each language.
- `tests/`: unit tests; `tests/e2e/` runs a server in process.
- `docs/`: start at `docs/index.md`.

## Set up and test

Use your own venv in the clone, never a shared one.

```bash
uv venv && uv pip install --prerelease=allow -e ".[test]"
.venv/bin/pytest tests/
```

## Rules

- The plugin does not call `connect()`, so no handshake happens. A test of the connection must use a real server, not a client that the test wires by hand.
- `match()` always returns a match. A condition there changes what the stage is for.
- Credentials come from the identity file only. Add no key storage here.
- The entry point name is also the config key and the skill id. Do not rename it.
- A dialog key that you add needs a file in every locale folder.

## Contributions

- Open a draft pull request against `dev`. Use conventional commits, with `feat:` only for a capability that a user can see.
- Dependencies are floor pins in `requirements.txt`, with no lock file and no install from git.
- Do not edit `version.py` or `CHANGELOG.md`.
- A regression test fails without the fix and passes with it.
- An agent opens every pull request and issue with a line that names its model and says that no person reviewed the text.

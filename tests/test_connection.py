"""The real plugin with its real client, against a real hivemind-core.

The server listens on a loopback port. It pins the key of a client on first
contact and refuses that client with another key.
"""
import re
import socket
import time
from pathlib import Path
from threading import Event

import pytest
import websockets.asyncio.server
from hivemind_bus_client import HiveMessageBusClient
from hivemind_bus_client.identity import NodeIdentity
from hivescope import TopologyBuilder
from json_database import JsonStorage
from ovos_bus_client.message import Message
from ovos_utils.fakebus import FakeBus

from ovos_hivemind_pipeline import HiveMindPipeline

APP = "ovos-hivemind-pipeline-plugin"
KEY = "pipeline-access-key"
PASSWORD = "pinned-horse-battery-staple-92"

ROOT = Path(__file__).parent.parent
#: each documented example that sends a HiveMessage through a bus
BUS_EXAMPLES = [
    pytest.param(block, id=f"{page.name}-{direction}")
    for page in [ROOT / "README.md", *sorted((ROOT / "docs").glob("*.md"))]
    for block in re.findall(r"^```python\n(.*?)^```", page.read_text(encoding="utf-8"), re.S | re.M)
    for direction in re.findall(r"hive\.send\.(\w+)", block)
]


class Device:
    """The bus of a device, with the part of ovos-core that calls the stage."""

    def __init__(self, **config):
        self.bus = FakeBus()
        self.spoken = []
        self.utterances = 0
        self.bus.on("speak", lambda m: self.spoken.append(m.data["utterance"]))
        self.bus.on("recognizer_loop:utterance", self._run_pipeline)
        self.stage = HiveMindPipeline(bus=self.bus, config={"confirmation": False, **config})

    def _run_pipeline(self, message):
        self.utterances += 1
        if self.utterances > 5:
            return  # the utterance came back, and ask() fails on the count
        match = self.stage.match(message.data["utterances"], "en-US", message)
        self.bus.emit(message.forward(match.match_type, match.match_data))

    def ask(self, utterance):
        """Say something, and return what the device speaks."""
        self.spoken.clear()
        self.utterances = 0
        self.bus.emit(Message("recognizer_loop:utterance",
                              {"utterances": [utterance], "lang": "en-US"},
                              {"source": "audio", "destination": "skills",
                               "session": {"session_id": "default"}}))
        _wait_for(lambda: self.spoken)
        assert self.utterances == 1, "the utterance came back to the device"
        return self.spoken


def _wait_for(condition, timeout=60):
    end = time.monotonic() + timeout
    while not condition():
        assert time.monotonic() < end, "timed out"
        time.sleep(0.05)


class Server:
    """A real hivemind-core whose agent repeats each utterance."""

    def __init__(self):
        self.peer = None  # the peer id of the last satellite that spoke
        self._builder = TopologyBuilder()
        self._master = master = self._builder.add_master("M0", use_loopback=True)
        self.bus = master.agent_protocol.bus
        master.register_satellite(KEY, password=PASSWORD,
                                  allowed_types=["recognizer_loop:utterance"])
        self.bus.on("recognizer_loop:utterance", self._answer)
        self._builder.start_all()

    def _answer(self, message):
        self.peer = message.context["source"]
        self._master.emit_on_bus(message.reply(
            "speak", {"utterance": "you said " + message.data["utterances"][0]}))

    def stop(self):
        self._builder.stop_all()


@pytest.fixture
def config_home(tmp_path, monkeypatch):
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path))
    return tmp_path / "hivemind"


@pytest.fixture
def port(monkeypatch):
    """A free port, which every loopback server of the test then uses."""
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    serve = websockets.asyncio.server.serve
    monkeypatch.setattr(websockets.asyncio.server, "serve",
                        lambda handler, host, _: serve(handler, host, port))
    return port


@pytest.fixture
def server(port, config_home):
    server = Server()
    yield server
    server.stop()


def _provision(identity_file, port):
    """What `hivemind-client set-identity` stores."""
    identity_file.parent.mkdir(parents=True, exist_ok=True)
    identity = NodeIdentity(identity_file=JsonStorage(str(identity_file)))
    identity.access_key = KEY
    identity.password = PASSWORD
    identity.default_master = "ws://127.0.0.1"
    identity.default_port = port
    identity.save()


def _start_and_ask(**config):
    device = Device(**config)
    try:
        _wait_for(device.stage.hm.handshake_event.is_set)
        assert device.ask("hello") == ["you said hello"]
    finally:
        device.stage.shutdown()


def test_the_first_start_creates_a_key_and_the_next_start_uses_it(server, port, config_home):
    _provision(config_home / APP / "_identity.json", port)
    key_file = config_home / APP / "unnamed-node_noise.key"

    _start_and_ask()
    created = key_file.read_bytes()
    _start_and_ask()

    assert key_file.read_bytes() == created
    assert not (config_home / "_identity.json").exists()


def test_an_installation_with_only_the_shared_file_keeps_its_key(server, port, config_home):
    _provision(config_home / "_identity.json", port)
    # the server pins the key of the shared identity
    client = HiveMessageBusClient(identity=NodeIdentity())
    client.connect(handshake_max_retries=2)
    client.close()

    _start_and_ask()

    assert not (config_home / APP).exists()


def test_slave_mode_answers(server, port, config_home):
    _provision(config_home / APP / "_identity.json", port)
    _start_and_ask(slave_mode=True)


@pytest.mark.xfail(strict=True, reason="the documented payload is a string, which the client refuses")
@pytest.mark.parametrize("example", BUS_EXAMPLES)
def test_a_documented_bus_example_arrives(example, server, port, config_home):
    _provision(config_home / APP / "_identity.json", port)
    device = Device(slave_mode=True)
    try:
        _wait_for(device.stage.hm.handshake_event.is_set)
        device.ask("who is there")  # the server learns the peer id
        device.spoken.clear()

        upstream = "hive.send.upstream" in example
        some_message = (Message("recognizer_loop:utterance", {"utterances": ["hello"], "lang": "en-US"})
                        if upstream else Message("speak", {"utterance": "hello"}))
        exec(example.replace('"<peer id>"', "peer"), {
            "Message": Message, "some_message": some_message, "peer": server.peer,
            "bus": device.bus if upstream else server.bus})

        _wait_for(lambda: device.spoken, timeout=10)
        assert device.spoken == ["you said hello" if upstream else "hello"]
    finally:
        device.stage.shutdown()


def test_a_server_that_starts_later_is_found(port, config_home):
    _provision(config_home / APP / "_identity.json", port)
    before = time.monotonic()
    device = Device(name="the server")
    assert time.monotonic() - before < 3, "the plugin blocked ovos-core"
    try:
        assert "the server" in device.ask("hello")[0]  # the error dialog

        server = Server()
        try:
            _wait_for(device.stage.hm.handshake_event.is_set, timeout=120)
            assert device.ask("hello") == ["you said hello"]
        finally:
            server.stop()
    finally:
        device.stage.shutdown()


@pytest.fixture(params=["up", "down", "silent"])
def any_server(request, port, config_home):
    """A server that answers, no server, or one that accepts TCP and is mute."""
    mute = None
    server = None
    if request.param == "up":
        server = Server()
    elif request.param == "silent":
        mute = socket.socket()
        mute.bind(("127.0.0.1", port))
        mute.listen()
    _provision(config_home / APP / "_identity.json", port)
    yield
    if server:
        server.stop()
    if mute:
        mute.close()


def test_shutdown_during_the_connect_stops_the_client(any_server, monkeypatch):
    shut_down, finished = Event(), Event()
    connect = HiveMessageBusClient.connect
    connect_hivemind = HiveMindPipeline.connect_hivemind

    def late_connect(client, *args, **kwargs):
        shut_down.wait(60)  # a slow start: shutdown() runs first
        connect(client, *args, **kwargs)

    def observed_connect_hivemind(stage):
        connect_hivemind(stage)
        finished.set()

    monkeypatch.setattr(HiveMessageBusClient, "connect", late_connect)
    monkeypatch.setattr(HiveMindPipeline, "connect_hivemind", observed_connect_hivemind)
    device = Device()
    client = device.stage.hm
    try:
        device.stage.shutdown()
        shut_down.set()
        _wait_for(finished.is_set, timeout=120)

        assert not client.connected_event.is_set()
        assert client._get_worker_thread() is None
    finally:
        shut_down.set()
        client.close()

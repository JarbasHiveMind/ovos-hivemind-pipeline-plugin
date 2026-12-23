from os.path import dirname
from threading import Event, Thread
from typing import Dict, Optional, List, Union

from hivemind_bus_client import HiveMessageBusClient
from hivemind_bus_client.identity import NodeIdentity
from ovos_bus_client.client import MessageBusClient
from ovos_bus_client.message import Message
from ovos_plugin_manager.templates.pipeline import PipelinePlugin, IntentHandlerMatch
from ovos_utils.fakebus import FakeBus
from ovos_utils.lang import standardize_lang_tag
from ovos_utils.log import LOG
from ovos_workshop.app import OVOSAbstractApplication

from ovos_hivemind_pipeline.version import VERSION_MAJOR, VERSION_MINOR, VERSION_BUILD


#: the message names hivemind-core may speak with: the legacy one and the spec name
SPEAK_MESSAGES = ("speak", "ovos.utterance.speak")

class HiveMindPipeline(PipelinePlugin, OVOSAbstractApplication):
    """
    A pipeline plugin that forwards utterances to a HiveMind client for intent handling.

    NOTE: OVOSAbstractApplication is used to provide self.speak and self.speak_dialog methods
    """

    def __init__(self,
                 bus: Optional[Union[MessageBusClient, FakeBus]] = None,
                 config: Optional[Dict] = None):
        """
        Initialize the HiveMindPipeline.

        Args:
            bus: Optional message bus client (real or fake).
            config: Optional plugin configuration dictionary.
        """
        OVOSAbstractApplication.__init__(
            self, bus=bus, skill_id="ovos-hivemind-pipeline-plugin",
            resources_dir=f"{dirname(__file__)}"
        )
        PipelinePlugin.__init__(self, bus, config)

        self.add_event("hivemind:ask", self.ask_hivemind)

        # values are taken from the NodeIdentity file, set via
        # 'hivemind-client --app ovos-hivemind-pipeline-plugin set-identity'
        self.hm = HiveMessageBusClient(
            share_bus=self.slave_mode,
            useragent=f"{self.skill_id}-{VERSION_MAJOR}.{VERSION_MINOR}.{VERSION_BUILD}",
            self_signed=self.config.get("allow_selfsigned", False),
            identity=NodeIdentity(app_name=self.skill_id)
        )
        if not self.slave_mode:
            self.listen_for_speech()

        self._shutting_down = Event()
        # connect() waits for the handshake, and ovos-core must not
        Thread(target=self.connect_hivemind, daemon=True).start()

    def connect_hivemind(self) -> None:
        """
        Open the connection to hivemind-core.

        This waits for one handshake. The client then keeps trying in its own
        thread, so a server that starts later is found.
        """
        # The client repeats on its internal bus each message that it sends.
        # In slave mode the server uses the device bus, but the internal bus
        # stays private, or ovos-core would handle the utterance again.
        bus = self.bus if self.slave_mode else self.hm.internal_bus
        try:
            self.hm.connect(bus=bus, handshake_max_retries=0)
        except ConnectionRefusedError as e:
            LOG.error(str(e))
        except RuntimeError:
            LOG.warning("hivemind-core did not answer yet, the client keeps trying")
        # connect() restarts a client that shutdown() closed before it ran
        if self._shutting_down.is_set():
            self.hm.close()

    @property
    def slave_mode(self) -> bool:
        """
        Whether the plugin is running in slave mode.

        Returns:
            True if slave mode is enabled, False otherwise.
        """
        return self.config.get("slave_mode", False)

    @property
    def ai_name(self) -> str:
        """
        Name used to refer to the HiveMind AI.

        Returns:
            Name as a string.
        """
        return self.config.get("name", "Hive Mind")

    @property
    def confirmation(self) -> bool:
        """
        Whether to confirm when asking HiveMind.

        Returns:
            True if confirmation is enabled, False otherwise.
        """
        return self.config.get("confirmation", True)

    def listen_for_speech(self) -> None:
        """
        Re-emit speech from hivemind-core locally, under both message names:
        the legacy `speak` and the spec name `ovos.utterance.speak`.
        """
        for msg_type in SPEAK_MESSAGES:
            self.hm.on_mycroft(msg_type, self.on_speak)

    def on_speak(self, message: Message) -> None:
        """
        Emit a local `speak` message when receiving one from HiveMind.

        Args:
            message: Message containing the utterance to speak.
        """
        # if hivemind server has no direct access to OVOS bus (slave_mode disabled)
        # we need to re-emit speak messages
        utt = message.data["utterance"]
        self.speak(utt)

    def ask_hivemind(self, message: Message):
        """
        Forward the utterance to HiveMind for intent resolution.

        Args:
            message: Message containing the utterance to ask HiveMind.
        """
        if self.confirmation:
            self.speak_dialog("asking", data={"name": self.ai_name})

        try:
            if not self.hm.handshake_event.is_set():
                # before the handshake the utterance would leave in clear text
                raise ConnectionError("no session with hivemind-core")
            self.hm.emit_mycroft(
                message.reply("recognizer_loop:utterance", {
                    "utterances": [message.data["utterance"]],
                    "lang": message.data["lang"]
                })
            )
            # hivemind will answer async
        except Exception:
            self.speak_dialog("hivemind_error", data={"name": self.ai_name})

    def match(self,
              utterances: List[str],
              lang: str,
              message: Message) -> Optional[IntentHandlerMatch]:
        """
        Match an utterance using the HiveMind plugin.

        Args:
            utterances: List of spoken input strings.
            lang: BCP-47 language tag.
            message: The original message from the pipeline.

        Returns:
            An IntentHandlerMatch if matched, otherwise None.
        """
        return IntentHandlerMatch(
            match_type="hivemind:ask",
            match_data={
                "utterance": utterances[0],
                "lang": standardize_lang_tag(lang)
            },
            skill_id=self.skill_id,
            utterance=utterances[0]
        )

    def shutdown(self) -> None:
        """
        Perform plugin shutdown logic and cleanup events.
        """
        self._shutting_down.set()
        self.default_shutdown() # from OVOSAbstractApplication
        self.hm.close()

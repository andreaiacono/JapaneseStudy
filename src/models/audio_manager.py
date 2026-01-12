import gi
gi.require_version('Gst', '1.0')

from gi.repository import Gst
import os
from pathlib import Path


class AudioManager:
    """Manages audio playback for character pronunciations"""

    def __init__(self, audio_base_path: str = None):
        Gst.init(None)
        if audio_base_path is None:
            # Try development path first (src/audio relative to this file)
            dev_path = Path(__file__).parent.parent / "audio"
            # Installed path (pkgdatadir/audio, one level up from module dir)
            installed_path = Path(__file__).parent.parent.parent / "audio"

            if dev_path.exists():
                self.audio_base_path = dev_path
            elif installed_path.exists():
                self.audio_base_path = installed_path
            else:
                self.audio_base_path = dev_path  # Fallback

        else:
            self.audio_base_path = Path(audio_base_path)
        self.player = Gst.ElementFactory.make("playbin", "player")
        self.current_file = None

        # Set up bus to handle end of stream
        bus = self.player.get_bus()
        bus.add_signal_watch()
        bus.connect("message", self._on_message)

    def _on_message(self, bus, message):
        """Handle GStreamer messages"""
        t = message.type
        if t == Gst.MessageType.EOS:
            self.player.set_state(Gst.State.NULL)
        elif t == Gst.MessageType.ERROR:
            self.player.set_state(Gst.State.NULL)
            err, debug = message.parse_error()
            print(f"AudioManager ERROR: {err}")
            print(f"AudioManager DEBUG: {debug}")
        elif t == Gst.MessageType.WARNING:
            err, debug = message.parse_warning()
            print(f"AudioManager WARNING: {err}")
            print(f"AudioManager WARNING DEBUG: {debug}")
        elif t == Gst.MessageType.STATE_CHANGED:
            if message.src == self.player:
                old, new, pending = message.parse_state_changed()

    def play(self, audio_path: str):
        """Play an audio file"""

        # Stop current playback
        self.stop()

        # Build full path
        full_path = self.audio_base_path / audio_path

        if not full_path.exists():
            print(f"Audio file not found: {full_path}")
            return False

        # Convert to URI
        uri = full_path.absolute().as_uri()

        # Set up player
        self.player.set_property("uri", uri)
        self.current_file = audio_path

        # Start playback
        ret = self.player.set_state(Gst.State.PLAYING)
        return True

    def stop(self):
        """Stop current playback"""
        self.player.set_state(Gst.State.NULL)
        self.current_file = None

    def is_playing(self) -> bool:
        """Check if audio is currently playing"""
        state = self.player.get_state(Gst.CLOCK_TIME_NONE)
        return state[1] == Gst.State.PLAYING

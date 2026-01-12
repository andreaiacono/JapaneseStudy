import gi
gi.require_version('Gtk', '4.0')
gi.require_version('Adw', '1')

from gi.repository import Gtk, Adw, GLib
from ..models.audio_manager import AudioManager
from ..services.data_loader import DataLoader


class StudyView(Gtk.Box):
    __gtype_name__ = 'StudyView'

    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        # Load UI from resource
        builder = Gtk.Builder()
        builder.add_from_resource('/me/andreaiacono/japanesestudy/views/study_view.ui')

        # Get the template content
        template_box = builder.get_object('study_view_content')

        # Copy properties from template
        self.set_orientation(Gtk.Orientation.VERTICAL)
        self.set_spacing(20)
        self.set_margin_top(20)
        self.set_margin_bottom(20)
        self.set_margin_start(20)
        self.set_margin_end(20)

        # Move children from template to self
        child = template_box.get_first_child()
        while child:
            next_child = child.get_next_sibling()
            template_box.remove(child)
            self.append(child)
            child = next_child

        # Get widget references
        self.type_dropdown = builder.get_object('type_dropdown')
        self.progress_label = builder.get_object('progress_label')
        self.char_label = builder.get_object('char_label')
        self.meaning_label = builder.get_object('meaning_label')
        self.readings_box = builder.get_object('readings_box')
        self.prev_button = builder.get_object('prev_button')
        self.next_button = builder.get_object('next_button')

        # Initialize services
        self.data_loader = DataLoader()
        self.audio_manager = AudioManager()

        # Current state
        self.current_type = 'hiragana'
        self.current_index = 0
        self.characters = []

        # Connect signals
        self.type_dropdown.connect("notify::selected", self._on_type_changed)
        self.prev_button.connect("clicked", self._on_previous)
        self.next_button.connect("clicked", self._on_next)

        # Load initial data
        self._load_characters(self.current_type)

    def _load_characters(self, char_type: str):
        """Load characters of the specified type"""
        type_map = {
            0: 'hiragana',
            1: 'katakana',
            2: 'kanji_n5',
            3: 'kanji_n4'
        }

        if isinstance(char_type, int):
            char_type = type_map[char_type]

        self.current_type = char_type
        self.characters = self.data_loader.get_characters(char_type)
        self.current_index = 0
        self._update_display()

    def _update_display(self):
        """Update the display with current character"""
        if not self.characters or self.current_index >= len(self.characters):
            return

        char = self.characters[self.current_index]

        # Update progress
        self.progress_label.set_text(
            f"Character {self.current_index + 1} of {len(self.characters)}"
        )

        # Update character display
        print(f"StudyView: Displaying character '{char.character}' (type: {char.character_type})")
        self.char_label.set_text(char.character)

        # Update meaning/translation
        if char.meaning:
            # Kanji: show English meaning
            self.meaning_label.set_text(char.meaning.title())
            self.meaning_label.set_visible(True)
        elif char.romaji:
            # Kana: show romaji as translation
            self.meaning_label.set_text(char.romaji)
            self.meaning_label.set_visible(True)
        else:
            self.meaning_label.set_visible(False)

        # Clear and rebuild readings
        child = self.readings_box.get_first_child()
        while child:
            next_child = child.get_next_sibling()
            self.readings_box.remove(child)
            child = next_child

        # Add readings
        if char.character_type in ['hiragana', 'katakana']:
            self._add_reading_row(char.romaji, char.readings[0].audio_path)
        else:
            # Kanji - show kun and on readings
            kun_readings = char.get_kun_readings()
            on_readings = char.get_on_readings()
            is_played = False

            if kun_readings:
                kun_label = Gtk.Label(label="Kun-yomi:")
                kun_label.add_css_class("heading")
                kun_label.set_halign(Gtk.Align.START)
                self.readings_box.append(kun_label)

                for reading in kun_readings:
                    self._add_reading_row(reading.text, reading.audio_path)
                    if not is_played:
                        self.audio_manager.play(reading.audio_path)
                        is_played = True


            if on_readings:
                on_label = Gtk.Label(label="On-yomi:")
                on_label.add_css_class("heading")
                on_label.set_halign(Gtk.Align.START)
                on_label.set_margin_top(10)
                self.readings_box.append(on_label)

                for reading in on_readings:
                    self._add_reading_row(reading.text, reading.audio_path)
                    if not is_played:
                        self.audio_manager.play(reading.audio_path)
                        is_played = True

        # Update navigation buttons
        self.prev_button.set_sensitive(self.current_index > 0)
        self.next_button.set_sensitive(self.current_index < len(self.characters) - 1)

    def _add_reading_row(self, text: str, audio_path: str):
        """Add a row with reading text and play button"""
        row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        row.set_halign(Gtk.Align.CENTER)

        reading_label = Gtk.Label(label=f"* {text}")
        reading_label.add_css_class("title-4")
        reading_label.add_css_class("japanese-text")
        row.append(reading_label)

        play_button = Gtk.Button()
        play_button.set_icon_name("media-playback-start-symbolic")
        play_button.set_tooltip_text(f"Play pronunciation: {text}")
        play_button.connect("clicked", lambda btn: self.audio_manager.play(audio_path))
        row.append(play_button)

        self.readings_box.append(row)

    def _on_type_changed(self, dropdown, _):
        """Handle character type selection change"""
        selected = dropdown.get_selected()
        self._load_characters(selected)

    def _on_previous(self, button):
        """Go to previous character"""
        if self.current_index > 0:
            self.current_index -= 1
            self._update_display()

    def _on_next(self, button):
        """Go to next character"""
        if self.current_index < len(self.characters) - 1:
            self.current_index += 1
            self._update_display()

# main.py
#
# Copyright 2026 andrea
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program.  If not, see <https://www.gnu.org/licenses/>.
#
# SPDX-License-Identifier: GPL-3.0-or-later
#!/usr/bin/env python3

"""
Japanese Study Application
A GNOME application for studying Japanese alphabets and kanji
"""

import sys
import os
import gi
gi.require_version('Gtk', '4.0')
gi.require_version('Adw', '1')

from gi.repository import Gtk, Adw, Gio, Gdk

CSS = """
.character-display {
    font-size: 128px;
    font-family: "Noto Sans CJK JP", "Noto Sans JP", "Source Han Sans JP", sans-serif;
}

.japanese-text {
    font-family: "Noto Sans CJK JP", "Noto Sans JP", "Source Han Sans JP", sans-serif;
}
"""


def _check_resources_registered():
    """Check if required resources are already registered"""
    test_path = '/me/andreaiacono/japanesestudy/views/study_view.ui'
    try:
        Gio.resources_lookup_data(test_path, Gio.ResourceLookupFlags.NONE)
        return True
    except Exception:
        return False


def _load_resources():
    """Load GResource file for UI templates"""
    # Check if resources are already registered (e.g., by launcher script)
    if _check_resources_registered():
        print("GResources already registered")
        return True

    # Try to find the gresource file in various locations
    possible_paths = [
        # Build directory (GNOME Builder)
        os.path.join(os.path.dirname(__file__), '..', 'builddir', 'src', 'japanesestudy.gresource'),
        os.path.join(os.path.dirname(__file__), '..', '_build', 'src', 'japanesestudy.gresource'),
        # Flatpak build
        '/app/share/japanesestudy/japanesestudy.gresource',
        # System install
        '/usr/share/japanesestudy/japanesestudy.gresource',
        '/usr/local/share/japanesestudy/japanesestudy.gresource',
    ]

    for path in possible_paths:
        abs_path = os.path.abspath(path)
        if os.path.exists(abs_path):
            try:
                resource = Gio.Resource.load(abs_path)
                resource._register()
                print(f"Loaded GResource from: {abs_path}")
                # Verify resources are accessible
                if _check_resources_registered():
                    return True
                else:
                    print(f"Warning: GResource loaded but UI files not found inside")
            except Exception as e:
                print(f"Warning: Failed to load resource from {abs_path}: {e}")

    print(f"Warning: Could not find GResource file. Searched paths:")
    for path in possible_paths:
        print(f"  - {os.path.abspath(path)}")
    return False


class JapaneseStudyApplication(Adw.Application):
    def __init__(self):
        super().__init__(
            application_id='me.andreaiacono.japanesestudy',
            flags=Gio.ApplicationFlags.FLAGS_NONE
        )

    def do_startup(self):
        Adw.Application.do_startup(self)
        # Load custom CSS
        css_provider = Gtk.CssProvider()
        css_provider.load_from_string(CSS)
        Gtk.StyleContext.add_provider_for_display(
            Gdk.Display.get_default(),
            css_provider,
            Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
        )

    def do_activate(self):
        # Import window here to ensure resources are loaded first
        from .window import JapaneseStudyWindow

        win = self.props.active_window
        if not win:
            win = JapaneseStudyWindow(application=self)
        win.present()


def main(version=None):
    # Try to load resources if not already loaded
    if not _load_resources():
        print("Error: GResource file not found. UI templates will not work.")
        print("Please build the application with 'meson compile -C builddir' first.")
        sys.exit(1)

    app = JapaneseStudyApplication()
    return app.run(sys.argv)


if __name__ == '__main__':
    main()

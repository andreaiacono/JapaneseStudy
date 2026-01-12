# window.py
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


import gi
gi.require_version('Gtk', '4.0')
gi.require_version('Adw', '1')

from gi.repository import Gtk, Adw
from .views.study_view import StudyView
from .views.quiz_view import QuizView
from .views.kanji_quiz_view import KanjiQuizView


class JapaneseStudyWindow(Adw.ApplicationWindow):
    __gtype_name__ = 'JapaneseStudyWindow'

    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        self.set_title("Japanese Study")
        self.set_default_size(800, 600)

        # Load UI from resource
        builder = Gtk.Builder()
        builder.add_from_resource('/me/andreaiacono/japanesestudy/window.ui')

        # Get widgets
        content_box = builder.get_object('window_content')
        self.stack = builder.get_object('stack')
        view_switcher = builder.get_object('view_switcher')

        # Connect view switcher to stack
        view_switcher.set_stack(self.stack)

        # Set the content
        self.set_content(content_box)

        # Create views
        self.study_view = StudyView()
        self.quiz_view = QuizView()
        self.kanji_quiz_view = KanjiQuizView()

        # Add views to stack
        self.stack.add_titled_with_icon(
            self.study_view,
            "study",
            "Study",
            "book-open-variant-symbolic"
        )
        self.stack.add_titled_with_icon(
            self.quiz_view,
            "quiz",
            "Kana Quiz",
            "help-about-symbolic"
        )
        self.stack.add_titled_with_icon(
            self.kanji_quiz_view,
            "kanji_quiz",
            "Kanji Quiz",
            "applications-education-symbolic"
        )

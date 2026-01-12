import gi
gi.require_version('Gtk', '4.0')
gi.require_version('Adw', '1')

from gi.repository import Gtk, Adw, GLib
from ..models.audio_manager import AudioManager
from ..services.data_loader import DataLoader
from ..services.quiz_engine import QuizEngine


class QuizView(Gtk.Box):
    __gtype_name__ = 'QuizView'

    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        # Load UI from resource
        builder = Gtk.Builder()
        builder.add_from_resource('/me/andreaiacono/japanesestudy/views/quiz_view.ui')

        # Get the template content
        template_box = builder.get_object('quiz_view_content')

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

        # Get widget references - Setup
        self.setup_box = builder.get_object('setup_box')
        self.hiragana_switch = builder.get_object('hiragana_switch')
        self.katakana_switch = builder.get_object('katakana_switch')
        self.n5_switch = builder.get_object('n5_switch')
        self.n4_switch = builder.get_object('n4_switch')
        self.questions_spin = builder.get_object('questions_spin')
        self.start_button = builder.get_object('start_button')

        # Get widget references - Quiz
        self.quiz_box = builder.get_object('quiz_box')
        self.progress_bar = builder.get_object('progress_bar')
        self.score_label = builder.get_object('score_label')
        self.question_label = builder.get_object('question_label')
        self.quiz_char_label = builder.get_object('quiz_char_label')
        self.audio_button = builder.get_object('audio_button')
        self.answers_box = builder.get_object('answers_box')
        self.feedback_label = builder.get_object('feedback_label')
        self.next_button = builder.get_object('next_button')
        self.quit_button = builder.get_object('quit_button')

        # Initialize services
        self.data_loader = DataLoader()
        self.audio_manager = AudioManager()
        self.quiz_engine = QuizEngine(self.data_loader)

        # Quiz state
        self.in_quiz = False
        self.current_question = None
        self.selected_answer = None

        # Connect signals
        self.start_button.connect("clicked", self._on_start_quiz)
        self.audio_button.connect("clicked", self._on_play_question_audio)
        self.next_button.connect("clicked", self._on_next_question)
        self.quit_button.connect("clicked", self._on_quit_quiz)

        # Show setup initially
        self._show_setup()

    def _show_setup(self):
        """Show setup UI, hide quiz UI"""
        self.setup_box.set_visible(True)
        self.quiz_box.set_visible(False)
        self.in_quiz = False

    def _show_quiz(self):
        """Show quiz UI, hide setup UI"""
        self.setup_box.set_visible(False)
        self.quiz_box.set_visible(True)
        self.in_quiz = True

    def _on_start_quiz(self, button):
        """Start a new quiz"""
        # Get selected types
        selected_types = []
        switches = [
            (self.hiragana_switch, 'hiragana'),
            (self.katakana_switch, 'katakana'),
            (self.n5_switch, 'kanji_n5'),
            (self.n4_switch, 'kanji_n4')
        ]

        for switch, char_type in switches:
            if switch.get_active():
                selected_types.append(char_type)

        if not selected_types:
            dialog = Adw.MessageDialog(
                transient_for=self.get_root(),
                heading="No Types Selected",
                body="Please select at least one character type."
            )
            dialog.add_response("ok", "OK")
            dialog.present()
            return

        # Get number of questions
        num_questions = int(self.questions_spin.get_value())

        # Initialize quiz
        self.quiz_engine.start_quiz(selected_types, num_questions)

        # Show quiz UI and first question
        self._show_quiz()
        self._show_next_question()

    def _show_next_question(self):
        """Display the next question"""
        self.current_question = self.quiz_engine.get_next_question()

        if not self.current_question:
            self._show_results()
            return

        # Update progress
        progress = self.quiz_engine.get_progress()
        self.progress_bar.set_fraction(progress['answered'] / progress['total'])
        self.score_label.set_text(
            f"Score: {progress['correct']}/{progress['answered']} | "
            f"Question {progress['answered'] + 1}/{progress['total']}"
        )

        # Update question display
        q = self.current_question
        self.question_label.set_text(q['prompt'])

        if q['type'] == 'audio':
            self.quiz_char_label.set_visible(False)
            self.audio_button.set_visible(True)
        else:
            self.quiz_char_label.set_text(q["question"])
            self.quiz_char_label.set_visible(True)
            self.audio_button.set_visible(False)

        # Clear answer buttons
        child = self.answers_box.get_first_child()
        while child:
            next_child = child.get_next_sibling()
            self.answers_box.remove(child)
            child = next_child

        # Create answer buttons
        for i, answer in enumerate(q['options']):
            button = Gtk.Button(label=answer)
            button.add_css_class("pill")
            button.add_css_class("japanese-text")
            button.set_size_request(300, -1)
            button.connect("clicked", self._on_answer_selected, i, answer)
            self.answers_box.append(button)

        # Reset feedback
        self.feedback_label.set_text("")
        self.next_button.set_visible(False)
        self.selected_answer = None

    def _on_answer_selected(self, button, index, answer):
        """Handle answer selection"""
        if self.selected_answer is not None:
            return  # Already answered

        self.selected_answer = answer
        is_correct = self.quiz_engine.check_answer(answer)

        # Disable all buttons and highlight selection
        child = self.answers_box.get_first_child()
        while child:
            child.set_sensitive(False)
            if child == button:
                if is_correct:
                    child.add_css_class("success")
                else:
                    child.add_css_class("error")
            # Highlight correct answer
            elif child.get_label() == self.current_question['correct_answer']:
                child.add_css_class("success")
            child = child.get_next_sibling()

        # Show feedback
        if is_correct:
            self.feedback_label.set_markup('<span color="#26a269">Correct!</span>')
        else:
            self.feedback_label.set_markup(
                f'<span color="#c01c28">Incorrect. The answer was: '
                f'{self.current_question["correct_answer"]}</span>'
            )

        # Show next button
        self.next_button.set_visible(True)

    def _on_play_question_audio(self, button):
        """Play audio for audio-based questions"""
        if self.current_question and 'audio_path' in self.current_question:
            self.audio_manager.play(self.current_question['audio_path'])

    def _on_next_question(self, button):
        """Move to next question"""
        self._show_next_question()

    def _on_quit_quiz(self, button):
        """Quit the current quiz"""
        self.quiz_engine.reset()
        self._show_setup()

    def _show_results(self):
        """Show quiz results"""
        results = self.quiz_engine.get_results()

        dialog = Adw.MessageDialog(
            transient_for=self.get_root(),
            heading="Quiz Complete!",
            body=f"You scored {results['correct']} out of {results['total']} "
                 f"({results['percentage']:.1f}%)"
        )
        dialog.add_response("ok", "OK")
        dialog.connect("response", lambda d, r: self._show_setup())
        dialog.present()

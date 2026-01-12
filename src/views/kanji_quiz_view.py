import gi
gi.require_version('Gtk', '4.0')
gi.require_version('Adw', '1')

from gi.repository import Gtk, Adw, GLib
from ..models.audio_manager import AudioManager
from ..services.word_loader import WordLoader
from ..services.kanji_quiz_engine import KanjiQuizEngine


class KanjiQuizView(Gtk.Box):
    """View for kanji word quizzes with Reading and Listening modes"""

    __gtype_name__ = 'KanjiQuizView'

    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        # Load UI from resource
        builder = Gtk.Builder()
        builder.add_from_resource('/me/andreaiacono/japanesestudy/views/kanji_quiz.ui')

        # Get the template content
        template_box = builder.get_object('kanji_quiz_content')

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
        self.main_stack = builder.get_object('main_stack')
        self.reading_radio = builder.get_object('reading_radio')
        self.listening_radio = builder.get_object('listening_radio')
        self.selection_radio = builder.get_object('selection_radio')
        self.typing_radio = builder.get_object('typing_radio')
        self.n5_switch = builder.get_object('n5_switch')
        self.n4_switch = builder.get_object('n4_switch')
        self.questions_spin = builder.get_object('questions_spin')
        self.start_button = builder.get_object('start_button')

        # Get widget references - Quiz
        self.progress_bar = builder.get_object('progress_bar')
        self.score_label = builder.get_object('score_label')
        self.question_label = builder.get_object('question_label')
        self.word_label = builder.get_object('word_label')
        self.audio_button = builder.get_object('audio_button')
        self.interaction_stack = builder.get_object('interaction_stack')
        self.answer_entry = builder.get_object('answer_entry')
        self.submit_button = builder.get_object('submit_button')
        self.options_grid = builder.get_object('options_grid')
        self.feedback_label = builder.get_object('feedback_label')
        self.next_button = builder.get_object('next_button')
        self.quit_button = builder.get_object('quit_button')

        # Initialize services
        self.word_loader = WordLoader()
        self.audio_manager = AudioManager()
        self.quiz_engine = KanjiQuizEngine(self.word_loader)

        # Quiz state
        self.in_quiz = False
        self.current_question = None
        self.selected_answer = None
        self.option_buttons = []

        # Connect signals
        self.start_button.connect("clicked", self._on_start_quiz)
        self.audio_button.connect("clicked", self._on_play_audio)
        self.answer_entry.connect("activate", self._on_submit_typed_answer)
        self.submit_button.connect("clicked", self._on_submit_typed_answer)
        self.next_button.connect("clicked", self._on_next_question)
        self.quit_button.connect("clicked", self._on_quit_quiz)

        # Show setup initially
        self._show_setup()

    def _show_setup(self):
        """Show setup UI"""
        self.main_stack.set_visible_child_name("setup")
        self.in_quiz = False

    def _show_quiz(self):
        """Show quiz UI"""
        self.main_stack.set_visible_child_name("quiz")
        self.in_quiz = True

    def _on_start_quiz(self, button):
        """Start a new quiz"""
        # Get selected quiz type
        quiz_type = 'reading' if self.reading_radio.get_active() else 'listening'

        # Get selected interaction mode
        interaction_mode = 'selection' if self.selection_radio.get_active() else 'typing'

        # Get selected JLPT levels
        jlpt_levels = []
        if self.n5_switch.get_active():
            jlpt_levels.append('N5')
        if self.n4_switch.get_active():
            jlpt_levels.append('N4')

        if not jlpt_levels:
            dialog = Adw.MessageDialog(
                transient_for=self.get_root(),
                heading="No Levels Selected",
                body="Please select at least one JLPT level."
            )
            dialog.add_response("ok", "OK")
            dialog.present()
            return

        # Get number of questions
        num_questions = int(self.questions_spin.get_value())

        # Initialize quiz
        self.quiz_engine.start_quiz(quiz_type, interaction_mode, jlpt_levels, num_questions)

        if not self.quiz_engine.questions:
            dialog = Adw.MessageDialog(
                transient_for=self.get_root(),
                heading="No Words Available",
                body="No words available for the selected levels."
            )
            dialog.add_response("ok", "OK")
            dialog.present()
            return

        # Set up interaction mode
        self.interaction_stack.set_visible_child_name(interaction_mode)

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

        if q['quiz_type'] == 'reading':
            # Show word and auto-play audio
            self.word_label.set_text(q['display_text'])
            self.word_label.set_visible(True)
            self.audio_button.set_visible(True)
            # Auto-play audio
            if q.get('audio_path'):
                GLib.timeout_add(500, self._play_audio_once, q['audio_path'])
        else:  # listening
            # Hide word, show only audio button
            self.word_label.set_visible(False)
            self.audio_button.set_visible(True)
            # Auto-play audio
            if q.get('audio_path'):
                GLib.timeout_add(500, self._play_audio_once, q['audio_path'])

        # Set up interaction
        if q['interaction_mode'] == 'selection':
            self._setup_selection_options(q.get('options', []))
        else:  # typing
            self.answer_entry.set_text("")
            self.answer_entry.grab_focus()

        # Reset feedback
        self.feedback_label.set_text("")
        self.next_button.set_visible(False)
        self.selected_answer = None

    def _play_audio_once(self, audio_path):
        """Play audio once (for GLib.timeout_add)"""
        self.audio_manager.play(audio_path)
        return False  # Don't repeat

    def _setup_selection_options(self, options):
        """Set up the 3x3 selection grid"""
        # Clear existing buttons
        for button in self.option_buttons:
            self.options_grid.remove(button)
        self.option_buttons.clear()

        # Create new buttons
        for i, word in enumerate(options):
            row = i // 3
            col = i % 3

            button = Gtk.Button(label=word.meaning)
            button.add_css_class("pill")
            button.set_size_request(150, 50)
            button.connect("clicked", self._on_option_selected, word)

            self.options_grid.attach(button, col, row, 1, 1)
            self.option_buttons.append(button)

    def _on_option_selected(self, button, word):
        """Handle option selection"""
        if self.selected_answer is not None:
            return  # Already answered

        self.selected_answer = word
        is_correct = self.quiz_engine.check_selected_answer(word)

        # Disable all buttons and highlight
        correct_answer = self.quiz_engine.get_current_correct_answer()
        for btn in self.option_buttons:
            btn.set_sensitive(False)
            if btn == button:
                if is_correct:
                    btn.add_css_class("success")
                else:
                    btn.add_css_class("error")
            elif btn.get_label() == correct_answer:
                btn.add_css_class("success")

        self._show_feedback(is_correct, correct_answer)
        self.next_button.set_visible(True)

    def _on_submit_typed_answer(self, widget):
        """Handle typed answer submission"""
        if self.selected_answer is not None:
            return  # Already answered

        answer = self.answer_entry.get_text().strip()
        if not answer:
            return

        self.selected_answer = answer
        is_correct = self.quiz_engine.check_typed_answer(answer)
        correct_answer = self.quiz_engine.get_current_correct_answer()

        self.answer_entry.set_sensitive(False)
        self._show_feedback(is_correct, correct_answer)
        self.next_button.set_visible(True)

    def _show_feedback(self, is_correct, correct_answer):
        """Show feedback for the answer"""
        if is_correct:
            self.feedback_label.set_markup('<span color="#26a269">Correct!</span>')
        else:
            self.feedback_label.set_markup(
                f'<span color="#c01c28">Incorrect. The answer was: {correct_answer}</span>'
            )

    def _on_play_audio(self, button):
        """Play audio for the current question"""
        if self.current_question and self.current_question.get('audio_path'):
            self.audio_manager.play(self.current_question['audio_path'])

    def _on_next_question(self, button):
        """Move to next question"""
        # Re-enable typing entry if needed
        self.answer_entry.set_sensitive(True)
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

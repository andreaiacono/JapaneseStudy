import random
from typing import List, Dict, Optional
from .word_loader import WordLoader
from ..models.word import Word
from ..data.kanji_similarity import KanjiSimilarityMap


class KanjiQuizEngine:
    """Manages kanji word quiz logic for Reading and Listening modes"""

    def __init__(self, word_loader: WordLoader):
        self.word_loader = word_loader
        self.similarity_map = KanjiSimilarityMap()

        # Quiz state
        self.questions: List[Dict] = []
        self.current_question_index: int = 0
        self.score: int = 0
        self.answered: int = 0

        # Quiz configuration
        self.quiz_type: str = 'reading'  # 'reading' or 'listening'
        self.interaction_mode: str = 'selection'  # 'typing' or 'selection'

    def start_quiz(self, quiz_type: str, interaction_mode: str,
                   jlpt_levels: List[str], num_questions: int):
        """
        Initialize a new quiz.

        Args:
            quiz_type: 'reading' or 'listening'
            interaction_mode: 'typing' or 'selection'
            jlpt_levels: List of JLPT levels to include ('N5', 'N4')
            num_questions: Number of questions
        """
        self.quiz_type = quiz_type
        self.interaction_mode = interaction_mode
        self.questions = []
        self.current_question_index = 0
        self.score = 0
        self.answered = 0

        # Collect words from selected JLPT levels
        all_words = self.word_loader.get_words_by_levels(jlpt_levels)

        if not all_words:
            return

        # Filter words with audio for listening quiz
        if quiz_type == 'listening':
            all_words = [w for w in all_words if w.audio_path]

        if not all_words:
            return

        # Select random words for questions
        num_questions = min(num_questions, len(all_words))
        selected_words = random.sample(all_words, num_questions)

        # Generate questions
        for word in selected_words:
            question = self._generate_question(word, all_words)
            if question:
                self.questions.append(question)

        random.shuffle(self.questions)

    def _generate_question(self, word: Word, all_words: List[Word]) -> Optional[Dict]:
        """Generate a question for a word"""
        question = {
            'word': word,
            'quiz_type': self.quiz_type,
            'interaction_mode': self.interaction_mode,
            'correct_answer': word.meaning,
        }

        if self.quiz_type == 'reading':
            question['display_text'] = word.get_display_text()
            question['prompt'] = 'What is the meaning of this word?'
            question['audio_path'] = word.audio_path
        else:  # listening
            question['display_text'] = ''
            question['prompt'] = 'Listen and select the meaning'
            question['audio_path'] = word.audio_path

        if self.interaction_mode == 'selection':
            # Generate 8 distractors for 9 total options
            distractors = self._generate_distractors(word, all_words, count=8)
            options = [word] + distractors
            random.shuffle(options)
            question['options'] = options

        return question

    def _generate_distractors(self, correct_word: Word, all_words: List[Word],
                              count: int = 8) -> List[Word]:
        """
        Generate distractors for selection mode.

        For Reading quiz: Use visually similar kanji + English spelling similarity
        For Listening quiz: Use words containing the same kanji
        """
        distractors = []
        used_meanings = {correct_word.meaning.lower()}

        if self.quiz_type == 'reading':
            distractors = self._get_reading_distractors(correct_word, all_words, used_meanings)
        else:  # listening
            distractors = self._get_listening_distractors(correct_word, all_words, used_meanings)

        # Fill remaining slots with random words
        remaining = count - len(distractors)
        if remaining > 0:
            available = [w for w in all_words
                         if w.meaning.lower() not in used_meanings]
            random.shuffle(available)
            for word in available[:remaining]:
                if word.meaning.lower() not in used_meanings:
                    distractors.append(word)
                    used_meanings.add(word.meaning.lower())
                    if len(distractors) >= count:
                        break

        return distractors[:count]

    def _get_reading_distractors(self, correct_word: Word, all_words: List[Word],
                                  used_meanings: set) -> List[Word]:
        """Get distractors for reading quiz (visual + spelling similarity)"""
        distractors = []

        # 1. Get words with visually similar kanji (3-4 words)
        similar_kanji = self.similarity_map.get_visually_similar_kanji(correct_word.kanji)
        for kanji in similar_kanji:
            kanji_words = self.word_loader.get_words_by_kanji(kanji)
            for word in kanji_words:
                if word.meaning.lower() not in used_meanings:
                    distractors.append(word)
                    used_meanings.add(word.meaning.lower())
                    if len(distractors) >= 4:
                        break
            if len(distractors) >= 4:
                break

        # 2. Get words with similar English spelling (2-3 words)
        all_meanings = list(set(w.meaning for w in all_words))
        similar_meanings = self.similarity_map.find_similar_meanings_by_edit_distance(
            correct_word.meaning, all_meanings, max_distance=3
        )

        # Also check predefined similar words
        predefined_similar = self.similarity_map.get_similar_english_words(correct_word.meaning)
        similar_meanings = list(set(similar_meanings + predefined_similar))

        for meaning in similar_meanings:
            if meaning.lower() not in used_meanings:
                # Find a word with this meaning
                for word in all_words:
                    if word.meaning.lower() == meaning.lower():
                        distractors.append(word)
                        used_meanings.add(word.meaning.lower())
                        break
            if len(distractors) >= 7:
                break

        return distractors

    def _get_listening_distractors(self, correct_word: Word, all_words: List[Word],
                                    used_meanings: set) -> List[Word]:
        """Get distractors for listening quiz (same kanji words)"""
        distractors = []

        # 1. Get other words containing the same kanji (4-5 words)
        same_kanji_words = self.word_loader.get_words_by_kanji(correct_word.kanji)
        for word in same_kanji_words:
            if word.meaning.lower() not in used_meanings and word.audio_path:
                distractors.append(word)
                used_meanings.add(word.meaning.lower())
                if len(distractors) >= 5:
                    break

        # 2. Get words with visually similar kanji
        similar_kanji = self.similarity_map.get_visually_similar_kanji(correct_word.kanji)
        for kanji in similar_kanji:
            kanji_words = self.word_loader.get_words_by_kanji(kanji)
            for word in kanji_words:
                if word.meaning.lower() not in used_meanings and word.audio_path:
                    distractors.append(word)
                    used_meanings.add(word.meaning.lower())
                    if len(distractors) >= 7:
                        break
            if len(distractors) >= 7:
                break

        return distractors

    def get_next_question(self) -> Optional[Dict]:
        """Get the next question"""
        if self.current_question_index >= len(self.questions):
            return None

        question = self.questions[self.current_question_index]
        self.current_question_index += 1
        return question

    def check_typed_answer(self, answer: str) -> bool:
        """Check if typed answer matches the meaning"""
        if self.current_question_index == 0:
            return False

        current_question = self.questions[self.current_question_index - 1]
        word = current_question['word']

        is_correct = word.matches_meaning(answer)

        if is_correct:
            self.score += 1
        self.answered += 1

        return is_correct

    def check_selected_answer(self, selected_word: Word) -> bool:
        """Check if selected option is correct"""
        if self.current_question_index == 0:
            return False

        current_question = self.questions[self.current_question_index - 1]
        correct_word = current_question['word']

        is_correct = selected_word.meaning.lower() == correct_word.meaning.lower()

        if is_correct:
            self.score += 1
        self.answered += 1

        return is_correct

    def get_current_correct_answer(self) -> Optional[str]:
        """Get the correct answer for the current question"""
        if self.current_question_index == 0:
            return None
        current_question = self.questions[self.current_question_index - 1]
        return current_question['correct_answer']

    def get_progress(self) -> Dict:
        """Get current quiz progress"""
        return {
            'total': len(self.questions),
            'answered': self.answered,
            'correct': self.score,
            'remaining': len(self.questions) - self.answered
        }

    def get_results(self) -> Dict:
        """Get final quiz results"""
        total = len(self.questions)
        percentage = (self.score / total * 100) if total > 0 else 0

        return {
            'total': total,
            'correct': self.score,
            'incorrect': total - self.score,
            'percentage': percentage
        }

    def reset(self):
        """Reset quiz state"""
        self.questions = []
        self.current_question_index = 0
        self.score = 0
        self.answered = 0

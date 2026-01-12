import random
from typing import List, Dict, Optional
from .data_loader import DataLoader
from ..models.character import Character


class QuizEngine:
    """Manages quiz logic and scoring"""

    def __init__(self, data_loader: DataLoader):
        self.data_loader = data_loader
        self.questions = []
        self.current_question_index = 0
        self.score = 0
        self.answered = 0

    def start_quiz(self, character_types: List[str], num_questions: int):
        """Initialize a new quiz"""
        self.questions = []
        self.current_question_index = 0
        self.score = 0
        self.answered = 0

        # Collect all characters from selected types
        all_chars = []
        for char_type in character_types:
            all_chars.extend(self.data_loader.get_characters(char_type))

        if not all_chars:
            return

        # Generate questions
        num_questions = min(num_questions, len(all_chars))
        selected_chars = random.sample(all_chars, num_questions)

        for char in selected_chars:
            question = self._generate_question(char, all_chars)
            if question:
                self.questions.append(question)

        random.shuffle(self.questions)

    def _generate_question(self, character: Character, all_chars: List[Character]) -> Optional[Dict]:
        """Generate a question for a character"""
        # Choose question type randomly
        if character.character_type in ['hiragana', 'katakana']:
            question_type = random.choice(['character_to_reading', 'audio'])
        else:
            question_type = random.choice([
                'character_to_reading',
                'character_to_meaning',
                'reading_to_character',
                'audio'
            ])

        if question_type == 'character_to_reading':
            return self._create_character_to_reading_question(character, all_chars)
        elif question_type == 'character_to_meaning':
            return self._create_character_to_meaning_question(character, all_chars)
        elif question_type == 'reading_to_character':
            return self._create_reading_to_character_question(character, all_chars)
        elif question_type == 'audio':
            return self._create_audio_question(character, all_chars)

        return None

    def _create_character_to_reading_question(self, char: Character, all_chars: List[Character]) -> Dict:
        """Create a question asking for the reading of a character"""
        if char.character_type in ['hiragana', 'katakana']:
            correct = char.romaji
            prompt = "What is the romaji for this character?"
        else:
            # Pick a random reading
            correct = random.choice(char.get_all_reading_texts())
            prompt = "What is a reading for this kanji?"

        # Generate distractors
        options = [correct]
        same_type_chars = [c for c in all_chars if c.character_type == char.character_type and c != char]

        while len(options) < 4 and same_type_chars:
            distractor_char = random.choice(same_type_chars)
            same_type_chars.remove(distractor_char)

            if distractor_char.character_type in ['hiragana', 'katakana']:
                distractor = distractor_char.romaji
            else:
                readings = distractor_char.get_all_reading_texts()
                if readings:
                    distractor = random.choice(readings)
                else:
                    continue

            if distractor not in options:
                options.append(distractor)

        random.shuffle(options)

        return {
            'type': 'character_to_reading',
            'question': char.character,
            'prompt': prompt,
            'options': options,
            'correct_answer': correct,
            'character': char
        }

    def _create_character_to_meaning_question(self, char: Character, all_chars: List[Character]) -> Optional[Dict]:
        """Create a question asking for the meaning of a kanji"""
        if not char.meaning:
            return None

        correct = char.meaning.title()
        options = [correct]

        # Generate distractors
        same_type_chars = [c for c in all_chars
                          if c.character_type == char.character_type
                          and c != char
                          and c.meaning]

        while len(options) < 4 and same_type_chars:
            distractor_char = random.choice(same_type_chars)
            same_type_chars.remove(distractor_char)
            distractor = distractor_char.meaning.title()
            if distractor not in options:
                options.append(distractor)

        random.shuffle(options)

        return {
            'type': 'character_to_meaning',
            'question': char.character,
            'prompt': 'What is the meaning of this kanji?',
            'options': options,
            'correct_answer': correct,
            'character': char
        }

    def _create_reading_to_character_question(self, char: Character, all_chars: List[Character]) -> Dict:
        """Create a question asking which character has a given reading"""
        reading = random.choice(char.get_all_reading_texts())
        correct = char.character
        options = [correct]

        # Generate distractors
        same_type_chars = [c for c in all_chars if c.character_type == char.character_type and c != char]

        while len(options) < 4 and same_type_chars:
            distractor_char = random.choice(same_type_chars)
            same_type_chars.remove(distractor_char)
            if distractor_char.character not in options:
                options.append(distractor_char.character)

        random.shuffle(options)

        return {
            'type': 'reading_to_character',
            'question': reading,
            'prompt': f'Which character can be read as "{reading}"?',
            'options': options,
            'correct_answer': correct,
            'character': char
        }

    def _create_audio_question(self, char: Character, all_chars: List[Character]) -> Optional[Dict]:
        """Create a question based on audio pronunciation"""
        if not char.readings:
            return None

        # Pick a random reading with audio
        reading = random.choice(char.readings)

        if char.character_type in ['hiragana', 'katakana']:
            correct = char.character
            prompt = "Which character is this?"
        else:
            correct = reading.text
            prompt = "What is this pronunciation?"

        # Generate distractors
        options = [correct]
        same_type_chars = [c for c in all_chars if c.character_type == char.character_type and c != char]

        while len(options) < 4 and same_type_chars:
            distractor_char = random.choice(same_type_chars)
            same_type_chars.remove(distractor_char)

            if char.character_type in ['hiragana', 'katakana']:
                distractor = distractor_char.character
            else:
                readings = distractor_char.get_all_reading_texts()
                if readings:
                    distractor = random.choice(readings)
                else:
                    continue

            if distractor not in options:
                options.append(distractor)

        random.shuffle(options)

        return {
            'type': 'audio',
            'audio_path': reading.audio_path,
            'prompt': prompt,
            'options': options,
            'correct_answer': correct,
            'character': char
        }

    def get_next_question(self) -> Optional[Dict]:
        """Get the next question"""
        if self.current_question_index >= len(self.questions):
            return None

        question = self.questions[self.current_question_index]
        self.current_question_index += 1
        return question

    def check_answer(self, answer: str) -> bool:
        """Check if an answer is correct"""
        if self.current_question_index == 0:
            return False

        current_question = self.questions[self.current_question_index - 1]
        is_correct = answer == current_question['correct_answer']

        if is_correct:
            self.score += 1

        self.answered += 1
        return is_correct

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

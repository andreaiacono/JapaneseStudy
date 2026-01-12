from dataclasses import dataclass
from typing import Optional


@dataclass
class Word:
    """Represents a Japanese word for quiz purposes"""
    word: str           # Japanese word (e.g., "一つ")
    reading: str        # Hiragana reading (e.g., "ひとつ")
    meaning: str        # English meaning (e.g., "one")
    kanji: str          # Source kanji character (e.g., "一")
    audio_path: Optional[str] = None  # Path to audio file
    jlpt_level: str = ""  # 'N5' or 'N4'

    def get_display_text(self) -> str:
        """Get formatted display text: word (reading)"""
        return f"{self.word} ({self.reading})"

    def matches_meaning(self, answer: str) -> bool:
        """
        Check if the given answer matches the meaning.
        Case-insensitive and handles multiple meanings separated by commas or slashes.
        """
        answer = answer.strip().lower()
        if not answer:
            return False

        # Split meaning by common separators
        meanings = []
        for part in self.meaning.replace('/', ',').split(','):
            meanings.append(part.strip().lower())

        return answer in meanings

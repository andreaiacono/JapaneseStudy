from dataclasses import dataclass, field
from typing import List, Optional


@dataclass
class Reading:
    """Represents a single reading of a character"""
    text: str
    audio_path: str
    reading_type: Optional[str] = None  # 'kun', 'on', or None for kana


@dataclass
class Character:
    """Represents a Japanese character"""
    character: str
    character_type: str  # 'hiragana', 'katakana', 'kanji_n5', 'kanji_n4'
    romaji: Optional[str] = None  # For kana
    meaning: Optional[str] = None  # For kanji
    readings: List[Reading] = field(default_factory=list)
    jlpt_level: Optional[str] = None

    def get_kun_readings(self) -> List[Reading]:
        """Get all kun-yomi readings"""
        return [r for r in self.readings if r.reading_type == 'kun']

    def get_on_readings(self) -> List[Reading]:
        """Get all on-yomi readings"""
        return [r for r in self.readings if r.reading_type == 'on']

    def get_all_reading_texts(self) -> List[str]:
        """Get all reading texts as a list"""
        return [r.text for r in self.readings]

    def __str__(self):
        if self.character_type in ['hiragana', 'katakana']:
            return f"{self.character} ({self.romaji})"
        else:
            readings_str = ", ".join([r.text for r in self.readings])
            return f"{self.character} - {self.meaning} [{readings_str}]"

import json
import os
from pathlib import Path
from typing import List, Dict, Optional
from ..models.word import Word


class WordLoader:
    """Loads Japanese word data from JSON files"""

    def __init__(self, audio_base_path: str = None):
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

        self.words: Dict[str, List[Word]] = {
            'N5': [],
            'N4': []
        }
        self._kanji_to_words: Dict[str, List[Word]] = {}
        self._load_all_data()

    def _load_all_data(self):
        """Load all word data from JSON files"""
        self._load_words('kanji_n5', 'N5')
        self._load_words('kanji_n4', 'N4')
        print(f"WordLoader: Loaded {len(self.words['N5'])} N5 words, "
              f"{len(self.words['N4'])} N4 words")

    def _load_words(self, folder: str, jlpt_level: str):
        """Load words from a JSON file"""
        json_file = self.audio_base_path / folder / f"{folder.replace('kanji_', '')}_kanji_data.json"

        if not json_file.exists():
            print(f"Warning: {json_file} not found")
            return

        with open(json_file, 'r', encoding='utf-8') as f:
            data = json.load(f)

        for entry in data:
            kanji = entry.get('character', '')
            kun_yomi = entry.get('kun_yomi', [])
            on_yomi = entry.get('on_yomi', [])
            words_data = entry.get('words', [])

            for word_entry in words_data:
                word_text = word_entry.get('word', '')
                reading = word_entry.get('reading', '')
                meaning = word_entry.get('meaning', '')

                if not word_text or not meaning:
                    continue

                # Try to find matching audio file
                audio_path = self._find_audio_path(folder, kanji, reading, kun_yomi, on_yomi)

                word = Word(
                    word=word_text,
                    reading=reading,
                    meaning=meaning,
                    kanji=kanji,
                    audio_path=audio_path,
                    jlpt_level=jlpt_level
                )

                self.words[jlpt_level].append(word)

                # Index by kanji for quick lookup
                if kanji not in self._kanji_to_words:
                    self._kanji_to_words[kanji] = []
                self._kanji_to_words[kanji].append(word)

    def _find_audio_path(self, folder: str, kanji: str, reading: str,
                         kun_yomi: List[str], on_yomi: List[str]) -> Optional[str]:
        """Find the audio file path for a word's reading"""
        if not reading:
            return None

        kanji_dir = self.audio_base_path / folder

        # Convert reading to hiragana for matching (on_yomi is in katakana)
        reading_hiragana = self._katakana_to_hiragana(reading)

        # Try to find exact match with kun reading
        for yomi in kun_yomi:
            yomi_hiragana = self._katakana_to_hiragana(yomi)
            if reading_hiragana == yomi_hiragana or reading == yomi:
                audio_file = kanji_dir / f"{kanji}_kun_{yomi}.mp3"
                if audio_file.exists():
                    return f"{folder}/{kanji}_kun_{yomi}.mp3"

        # Try to find exact match with on reading
        for yomi in on_yomi:
            yomi_hiragana = self._katakana_to_hiragana(yomi)
            if reading_hiragana == yomi_hiragana or reading == yomi:
                audio_file = kanji_dir / f"{kanji}_on_{yomi}.mp3"
                if audio_file.exists():
                    return f"{folder}/{kanji}_on_{yomi}.mp3"

        # For compound words, check if reading CONTAINS a kun/on yomi
        # This helps match words like 先生 (せんせい) which contains せい from 生
        best_match = None
        best_match_len = 0

        for yomi in kun_yomi:
            yomi_hiragana = self._katakana_to_hiragana(yomi)
            if yomi_hiragana in reading_hiragana and len(yomi_hiragana) > best_match_len:
                audio_file = kanji_dir / f"{kanji}_kun_{yomi}.mp3"
                if audio_file.exists():
                    best_match = f"{folder}/{kanji}_kun_{yomi}.mp3"
                    best_match_len = len(yomi_hiragana)

        for yomi in on_yomi:
            yomi_hiragana = self._katakana_to_hiragana(yomi)
            if yomi_hiragana in reading_hiragana and len(yomi_hiragana) > best_match_len:
                audio_file = kanji_dir / f"{kanji}_on_{yomi}.mp3"
                if audio_file.exists():
                    best_match = f"{folder}/{kanji}_on_{yomi}.mp3"
                    best_match_len = len(yomi_hiragana)

        if best_match:
            return best_match

        # No good match found - don't return a random unrelated audio file
        return None

    def _katakana_to_hiragana(self, text: str) -> str:
        """Convert katakana to hiragana"""
        result = []
        for char in text:
            code = ord(char)
            # Katakana range: 0x30A0 - 0x30FF
            # Hiragana range: 0x3040 - 0x309F
            if 0x30A0 <= code <= 0x30FF:
                result.append(chr(code - 0x60))
            else:
                result.append(char)
        return ''.join(result)

    def get_words(self, jlpt_level: str) -> List[Word]:
        """Get all words for a specific JLPT level"""
        return self.words.get(jlpt_level, [])

    def get_all_words(self) -> List[Word]:
        """Get all words from all JLPT levels"""
        all_words = []
        for word_list in self.words.values():
            all_words.extend(word_list)
        return all_words

    def get_words_by_kanji(self, kanji: str) -> List[Word]:
        """Get all words that use a specific kanji character"""
        return self._kanji_to_words.get(kanji, [])

    def get_words_by_levels(self, jlpt_levels: List[str]) -> List[Word]:
        """Get words from specified JLPT levels"""
        words = []
        for level in jlpt_levels:
            words.extend(self.get_words(level))
        return words

import os
from pathlib import Path
from typing import List, Dict
from ..models.character import Character, Reading

# Kanji meanings dictionary for N5 and N4 kanji
KANJI_MEANINGS = {
    # N5 Kanji
    '一': 'one', '二': 'two', '三': 'three', '四': 'four', '五': 'five',
    '六': 'six', '七': 'seven', '八': 'eight', '九': 'nine', '十': 'ten',
    '百': 'hundred', '千': 'thousand', '万': 'ten thousand', '円': 'yen, circle',
    '日': 'day, sun', '月': 'month, moon', '火': 'fire', '水': 'water', '木': 'tree',
    '金': 'gold, money', '土': 'earth, soil', '年': 'year', '時': 'time, hour',
    '分': 'minute, part', '半': 'half', '毎': 'every', '週': 'week', '今': 'now',
    '先': 'previous, ahead', '後': 'after, behind', '午': 'noon',
    '上': 'up, above', '下': 'down, below', '中': 'middle, inside', '外': 'outside',
    '右': 'right', '左': 'left', '北': 'north', '南': 'south', '東': 'east', '西': 'west',
    '人': 'person', '男': 'man', '女': 'woman', '子': 'child', '父': 'father', '母': 'mother',
    '友': 'friend', '目': 'eye', '耳': 'ear', '口': 'mouth', '手': 'hand', '足': 'foot, leg',
    '大': 'big', '小': 'small', '多': 'many', '少': 'few', '長': 'long', '高': 'tall, expensive',
    '新': 'new', '古': 'old', '安': 'cheap, safe', '白': 'white',
    '山': 'mountain', '川': 'river', '天': 'sky, heaven', '雨': 'rain',
    '国': 'country', '店': 'shop', '社': 'company, shrine', '校': 'school',
    '学': 'study, learn', '生': 'life, birth', '本': 'book, origin', '名': 'name',
    '来': 'come', '行': 'go', '出': 'exit, leave', '入': 'enter',
    '見': 'see', '聞': 'hear, listen', '読': 'read', '書': 'write',
    '話': 'speak, talk', '語': 'language, word', '買': 'buy', '売': 'sell',
    '食': 'eat', '飲': 'drink', '会': 'meet', '休': 'rest', '帰': 'return home',
    '立': 'stand', '何': 'what', '気': 'spirit, energy', '電': 'electricity',
    '車': 'car', '英': 'England, English',
    # N4 Kanji
    '世': 'world, generation', '主': 'main, master', '事': 'thing, matter',
    '京': 'capital', '使': 'use', '便': 'convenience', '借': 'borrow',
    '働': 'work', '元': 'origin, former', '兄': 'older brother', '切': 'cut',
    '勉': 'effort', '動': 'move', '去': 'leave, past', '同': 'same',
    '品': 'goods, article', '問': 'question', '堂': 'hall', '場': 'place',
    '声': 'voice', '夏': 'summer', '夕': 'evening', '夜': 'night',
    '太': 'thick, fat', '妹': 'younger sister', '姉': 'older sister', '始': 'begin',
    '字': 'character, letter', '室': 'room', '家': 'house, home', '寒': 'cold',
    '屋': 'shop, roof', '市': 'city, market', '帳': 'notebook', '広': 'wide',
    '度': 'degree, time', '建': 'build', '強': 'strong', '待': 'wait',
    '思': 'think', '急': 'hurry', '悪': 'bad, evil', '意': 'meaning, intention',
    '所': 'place', '持': 'hold, have', '指': 'finger, point', '教': 'teach',
    '文': 'sentence, writing', '料': 'fee, material', '旅': 'travel', '族': 'tribe, family',
    '早': 'early', '明': 'bright', '映': 'reflect, project', '春': 'spring',
    '昨': 'yesterday', '晩': 'evening, night', '暑': 'hot', '暗': 'dark',
    '曜': 'day of week', '有': 'have, exist', '服': 'clothes', '朝': 'morning',
    '村': 'village', '森': 'forest', '楽': 'fun, music', '歌': 'song',
    '止': 'stop', '正': 'correct', '歩': 'walk', '死': 'death',
    '海': 'sea', '漢': 'China, kanji', '牛': 'cow', '犬': 'dog',
    '理': 'reason, logic', '用': 'use', '田': 'rice field', '町': 'town',
    '画': 'picture, stroke', '病': 'illness', '発': 'departure, emit', '着': 'arrive, wear',
    '知': 'know', '短': 'short', '研': 'polish, study', '礼': 'bow, thanks',
    '私': 'I, private', '秋': 'autumn', '空': 'sky, empty', '答': 'answer',
    '糸': 'thread', '終': 'end', '習': 'learn, practice', '老': 'old age',
    '考': 'think, consider', '花': 'flower', '茶': 'tea', '薬': 'medicine',
    '親': 'parent', '言': 'say', '計': 'measure, plan', '貸': 'lend',
    '赤': 'red', '走': 'run', '起': 'wake up, occur', '近': 'near',
    '送': 'send', '通': 'pass, commute', '遊': 'play', '運': 'carry, luck',
    '道': 'road, way', '遠': 'far', '部': 'part, club', '都': 'capital, metropolitan',
    '重': 'heavy, important', '野': 'field', '銀': 'silver', '閉': 'close',
    '開': 'open', '間': 'between, interval', '院': 'institution', '青': 'blue',
    '音': 'sound', '頭': 'head', '顔': 'face', '風': 'wind', '飯': 'meal, rice',
    '魚': 'fish', '鳥': 'bird', '黒': 'black',
}


class DataLoader:
    """Loads character data from audio files"""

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
                self.audio_base_path = dev_path  # Fallback, will show warnings later

        else:
            self.audio_base_path = Path(audio_base_path)
        self.characters: Dict[str, List[Character]] = {
            'hiragana': [],
            'katakana': [],
            'kanji_n5': [],
            'kanji_n4': []
        }
        self._load_all_data()

    def _load_all_data(self):
        """Load all character data from audio files"""
        self._load_kana('hiragana')
        self._load_kana('katakana')
        self._load_kanji('kanji_n5', 'N5')
        self._load_kanji('kanji_n4', 'N4')
        print(f"DataLoader: Loaded {len(self.characters['hiragana'])} hiragana, "
              f"{len(self.characters['katakana'])} katakana, "
              f"{len(self.characters['kanji_n5'])} kanji_n5, "
              f"{len(self.characters['kanji_n4'])} kanji_n4")

    def _load_kana(self, kana_type: str):
        """Load hiragana or katakana data"""
        kana_dir = self.audio_base_path / kana_type
        if not kana_dir.exists():
            print(f"Warning: {kana_dir} not found")
            return

        # Dictionary to group files by character
        char_dict: Dict[str, Character] = {}

        for audio_file in sorted(kana_dir.glob("*.mp3")):
            # Parse filename: character_romaji.mp3
            filename = audio_file.stem
            parts = filename.split('_')

            if len(parts) == 2:
                char, romaji = parts
                audio_path = f"{kana_type}/{audio_file.name}"

                if char not in char_dict:
                    char_dict[char] = Character(
                        character=char,
                        character_type=kana_type,
                        romaji=romaji
                    )

                reading = Reading(
                    text=romaji,
                    audio_path=audio_path
                )
                char_dict[char].readings.append(reading)

        self.characters[kana_type] = list(char_dict.values())

    def _load_kanji(self, kanji_type: str, jlpt_level: str):
        """Load kanji data"""
        kanji_dir = self.audio_base_path / kanji_type
        if not kanji_dir.exists():
            print(f"Warning: {kanji_dir} not found")
            return

        # Dictionary to group files by character/meaning
        char_dict: Dict[str, Character] = {}

        for audio_file in sorted(kanji_dir.glob("*.mp3")):
            filename = audio_file.stem

            # Try to parse different formats
            # Format 1: character_readingtype_reading.mp3 (e.g., 七_kun_なな.mp3)
            # Format 2: meaning_readingtype_reading.mp3 (e.g., early_kun_はやい.mp3)
            parts = filename.split('_')

            if len(parts) >= 3:
                identifier = parts[0]  # character or English meaning
                reading_type = parts[1]  # kun or on
                reading_text = '_'.join(parts[2:])  # join in case reading has underscores

                audio_path = f"{kanji_type}/{audio_file.name}"

                # Create character entry if it doesn't exist
                if identifier not in char_dict:
                    # Check if identifier is a kanji character or English word
                    is_english = all(ord(c) < 128 for c in identifier)

                    # Look up meaning from dictionary
                    meaning = KANJI_MEANINGS.get(identifier) if not is_english else identifier

                    char_dict[identifier] = Character(
                        character=identifier if not is_english else "?",
                        character_type=kanji_type,
                        meaning=meaning,
                        jlpt_level=jlpt_level
                    )

                reading = Reading(
                    text=reading_text,
                    audio_path=audio_path,
                    reading_type=reading_type
                )
                char_dict[identifier].readings.append(reading)

        self.characters[kanji_type] = list(char_dict.values())

    def get_characters(self, character_type: str) -> List[Character]:
        """Get all characters of a specific type"""
        return self.characters.get(character_type, [])

    def get_all_characters(self) -> List[Character]:
        """Get all characters from all types"""
        all_chars = []
        for char_list in self.characters.values():
            all_chars.extend(char_list)
        return all_chars

    def get_character_types(self) -> List[str]:
        """Get list of available character types"""
        return list(self.characters.keys())

"""
Kanji visual similarity and English spelling similarity data.
Used for generating challenging distractors in quizzes.
"""

from typing import List, Set, Dict


# Groups of visually similar kanji characters
# Each group contains kanji that look similar to each other
VISUAL_SIMILARITY_GROUPS: List[Set[str]] = [
    # Body parts and people
    {'人', '入', '八'},
    {'大', '犬', '太'},
    {'木', '本', '休'},
    {'日', '目', '白', '自'},
    {'月', '円', '用'},
    {'口', '田', '四'},

    # Numbers and simple strokes
    {'一', '二', '三'},
    {'十', '千', '土'},
    {'百', '白'},
    {'万', '方'},

    # Direction/position
    {'上', '下', '止'},
    {'左', '右', '友'},
    {'北', '出'},

    # Time-related
    {'今', '分'},
    {'年', '午'},
    {'時', '持'},

    # Water/nature
    {'水', '氷'},
    {'山', '出'},
    {'川', '州'},
    {'雨', '電'},

    # Actions
    {'見', '貝'},
    {'聞', '間', '開', '閉'},
    {'読', '売', '買'},
    {'書', '言'},
    {'話', '語'},
    {'食', '飲'},
    {'行', '待'},
    {'来', '米'},
    {'立', '音'},
    {'走', '起'},

    # Body-related
    {'手', '毎'},
    {'足', '是'},
    {'耳', '取'},
    {'頭', '頁'},
    {'顔', '願'},

    # Family
    {'父', '文'},
    {'母', '毎'},
    {'兄', '見'},
    {'姉', '妹'},

    # Places
    {'店', '占'},
    {'家', '室'},
    {'校', '学'},
    {'国', '園'},
    {'町', '村'},
    {'市', '布'},
    {'道', '通', '遠'},

    # Nature
    {'花', '茶'},
    {'天', '夫'},
    {'気', '汽'},
    {'空', '窓'},
    {'海', '毎'},

    # Compounds/complex
    {'新', '親'},
    {'明', '朝', '暗'},
    {'春', '秋'},
    {'夏', '冬'},
    {'寒', '漢'},
    {'暑', '暖'},
    {'強', '勉'},
    {'動', '働'},

    # Time of day
    {'夕', '少'},
    {'夜', '夜'},
    {'晩', '映'},

    # Colors
    {'赤', '青'},
    {'黒', '里'},
    {'白', '百'},

    # Animals
    {'牛', '午'},
    {'犬', '大'},
    {'魚', '鳥'},

    # Misc similar shapes
    {'元', '先'},
    {'考', '老'},
    {'知', '知'},
    {'計', '言'},
    {'終', '終'},
    {'習', '羽'},
    {'答', '答'},
    {'部', '都'},
    {'院', '完'},
]


# English meanings that are spelled similarly
# Each group contains meanings that might be confused
ENGLISH_SPELLING_SIMILARITY: Dict[str, List[str]] = {
    # Sound-alike pairs
    'one': ['won'],
    'two': ['too', 'to'],
    'three': ['tree', 'free'],
    'four': ['for', 'fore'],
    'eight': ['ate', 'late'],

    # Similar spellings
    'tree': ['three', 'free'],
    'big': ['pig', 'bag', 'dig'],
    'dog': ['fog', 'log'],
    'man': ['men', 'map', 'can'],
    'woman': ['women'],
    'child': ['chill', 'mild'],

    # Common confusions
    'see': ['sea', 'seen'],
    'hear': ['here', 'near'],
    'read': ['red', 'lead'],
    'write': ['right', 'white'],
    'speak': ['peak', 'week'],
    'talk': ['walk', 'tall'],

    'buy': ['by', 'bye'],
    'sell': ['tell', 'bell'],
    'eat': ['eat', 'beat', 'seat'],
    'drink': ['think'],

    'go': ['no', 'so', 'do'],
    'come': ['some', 'home'],
    'walk': ['talk', 'work'],
    'run': ['sun', 'fun', 'gun'],
    'stand': ['hand', 'land', 'sand'],

    'day': ['way', 'pay', 'say'],
    'week': ['weak', 'peek'],
    'month': ['mouth'],
    'year': ['near', 'fear', 'hear'],

    'north': ['forth'],
    'south': ['mouth'],
    'east': ['feast', 'least'],
    'west': ['rest', 'best', 'test'],

    'hot': ['hat', 'hit', 'lot'],
    'cold': ['hold', 'gold', 'old'],
    'new': ['knew', 'few'],
    'old': ['cold', 'gold', 'hold'],

    'high': ['sigh'],
    'long': ['song', 'wrong'],
    'short': ['sport', 'port'],
    'big': ['dig', 'pig', 'wig'],
    'small': ['smell', 'stall', 'tall'],

    'white': ['write', 'right'],
    'black': ['back', 'lack'],
    'red': ['read', 'bed', 'fed'],
    'blue': ['blew', 'clue'],

    'fire': ['wire', 'tire'],
    'water': ['waiter'],
    'rain': ['train', 'brain', 'grain'],
    'wind': ['find', 'kind', 'mind'],

    'father': ['farther'],
    'mother': ['other', 'brother'],
    'friend': ['fiend'],

    'school': ['cool', 'pool'],
    'book': ['look', 'cook', 'took'],
    'study': ['muddy'],
}


class KanjiSimilarityMap:
    """Provides methods for finding similar kanji and meanings"""

    def __init__(self):
        # Build reverse lookup for kanji
        self._kanji_to_group: Dict[str, Set[str]] = {}
        for group in VISUAL_SIMILARITY_GROUPS:
            for kanji in group:
                if kanji not in self._kanji_to_group:
                    self._kanji_to_group[kanji] = set()
                self._kanji_to_group[kanji].update(group)

    def get_visually_similar_kanji(self, kanji: str) -> List[str]:
        """Get list of kanji that look similar to the given kanji"""
        if kanji in self._kanji_to_group:
            return [k for k in self._kanji_to_group[kanji] if k != kanji]
        return []

    def get_similar_english_words(self, meaning: str) -> List[str]:
        """Get list of English words that are spelled similarly"""
        meaning_lower = meaning.lower().strip()

        # Check direct lookup
        if meaning_lower in ENGLISH_SPELLING_SIMILARITY:
            return ENGLISH_SPELLING_SIMILARITY[meaning_lower]

        # Check if meaning is in any list of similar words
        similar = []
        for key, values in ENGLISH_SPELLING_SIMILARITY.items():
            if meaning_lower in values:
                similar.append(key)
                similar.extend([v for v in values if v != meaning_lower])

        return list(set(similar))

    def calculate_levenshtein_distance(self, s1: str, s2: str) -> int:
        """Calculate the Levenshtein distance between two strings"""
        if len(s1) < len(s2):
            return self.calculate_levenshtein_distance(s2, s1)

        if len(s2) == 0:
            return len(s1)

        previous_row = range(len(s2) + 1)
        for i, c1 in enumerate(s1):
            current_row = [i + 1]
            for j, c2 in enumerate(s2):
                insertions = previous_row[j + 1] + 1
                deletions = current_row[j] + 1
                substitutions = previous_row[j] + (c1 != c2)
                current_row.append(min(insertions, deletions, substitutions))
            previous_row = current_row

        return previous_row[-1]

    def find_similar_meanings_by_edit_distance(self, meaning: str,
                                               all_meanings: List[str],
                                               max_distance: int = 3) -> List[str]:
        """Find meanings within a certain edit distance"""
        meaning_lower = meaning.lower().strip()
        similar = []

        for other in all_meanings:
            other_lower = other.lower().strip()
            if other_lower != meaning_lower:
                distance = self.calculate_levenshtein_distance(meaning_lower, other_lower)
                if distance <= max_distance:
                    similar.append((other, distance))

        # Sort by distance and return just the meanings
        similar.sort(key=lambda x: x[1])
        return [m for m, _ in similar]

import re
from typing import Dict, List


# Basic Devanagari character groups used for a lightweight rule-based split.
INDEPENDENT_VOWELS = set("अआइईउऊऋॠऌॡएऐओऔ")
LONG_INDEPENDENT_VOWELS = set("आईऊॠॡएऐओऔ")
VOWEL_SIGNS = set("ािीुूृॄॢॣेैोौ")
LONG_VOWEL_SIGNS = set("ाीूॄॣेैोौ")
TAIL_MARKS = set("ंःँ")
HALANT = "्"

SYLLABLE_PATTERN = re.compile(
    r"([अआइईउऊऋॠऌॡएऐओऔ]|[क-हक़-य़](?:्[क-हक़-य़])*[ािीुूृॄॢॣेैोौ]?)[ंःँ]?"
)


def normalize_text(text: str) -> str:
    """Normalize whitespace while preserving Unicode Sanskrit content."""
    cleaned = text.replace("\r", " ").replace("\n", " ")
    return re.sub(r"\s+", " ", cleaned).strip()


def split_syllable_like_units(text: str) -> List[str]:
    """Split text into simplified syllable-like chunks using regex rules."""
    text = normalize_text(text)
    words = re.findall(r"[\u0900-\u097F]+", text)

    syllables: List[str] = []
    for word in words:
        matches = [match.group(0) for match in SYLLABLE_PATTERN.finditer(word)]
        if matches:
            syllables.extend(matches)
        else:
            # Fallback: keep the word if regex fails for unusual forms.
            syllables.append(word)

    return [syllable for syllable in syllables if syllable]


def estimate_laghu_guru(syllables: List[str]) -> List[str]:
    """Estimate laghu (L) or guru (G) by simple educational heuristics."""
    pattern: List[str] = []

    for syllable in syllables:
        is_long_vowel = any(ch in LONG_INDEPENDENT_VOWELS or ch in LONG_VOWEL_SIGNS for ch in syllable)
        has_tail_mark = any(ch in TAIL_MARKS for ch in syllable)
        has_cluster = HALANT in syllable

        if is_long_vowel or has_tail_mark or has_cluster:
            pattern.append("G")
        else:
            pattern.append("L")

    return pattern


def analyze_verse(verse_text: str) -> Dict[str, List[str]]:
    """Complete text analysis pipeline for the proof-of-concept."""
    syllables = split_syllable_like_units(verse_text)
    laghu_guru = estimate_laghu_guru(syllables)
    return {
        "syllables": syllables,
        "laghu_guru": laghu_guru,
    }

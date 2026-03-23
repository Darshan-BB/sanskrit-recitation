import re
from typing import Dict, List


# Basic Devanagari character groups used for a lightweight rule-based split.
INDEPENDENT_VOWELS = set("अआइईउऊऋॠऌॡएऐओऔ")
LONG_INDEPENDENT_VOWELS = set("आईऊॠॡएऐओऔ")
VOWEL_SIGNS = set("ािीुूृॄॢॣेैोौ")
LONG_VOWEL_SIGNS = set("ाीूॄॣेैोौ")
TAIL_MARKS = set("ंःँ")
HALANT = "्"
NUKTA = "़"
DEVANAGARI_WORD_RE = re.compile(r"[\u0900-\u097F]+")

DEMO_ANUSHTUBH = "Anushtubh (Demo 8-beat cycle)"
DEMO_TRISTUBH = "Tristubh-like (Demo 11-beat cycle)"


def normalize_text(text: str) -> str:
    """Normalize whitespace while preserving Unicode Sanskrit content."""
    cleaned = text.replace("\r", "\n")
    cleaned = re.sub(r"[ \t]+", " ", cleaned)
    cleaned = re.sub(r"\n+", "\n", cleaned)
    return cleaned.strip()


def _is_consonant(char: str) -> bool:
    return "क" <= char <= "ह" or "क़" <= char <= "य़"


def _split_word_to_syllables(word: str) -> List[str]:
    syllables: List[str] = []
    index = 0

    while index < len(word):
        char = word[index]

        if char in INDEPENDENT_VOWELS:
            token = char
            index += 1
            while index < len(word) and word[index] in TAIL_MARKS:
                token += word[index]
                index += 1
            syllables.append(token)
            continue

        if _is_consonant(char):
            token = char
            index += 1

            if index < len(word) and word[index] == NUKTA:
                token += word[index]
                index += 1

            while index + 1 < len(word) and word[index] == HALANT and _is_consonant(word[index + 1]):
                token += word[index] + word[index + 1]
                index += 2
                if index < len(word) and word[index] == NUKTA:
                    token += word[index]
                    index += 1

            if index < len(word) and word[index] in VOWEL_SIGNS:
                token += word[index]
                index += 1

            while index < len(word) and word[index] in TAIL_MARKS:
                token += word[index]
                index += 1

            syllables.append(token)
            continue

        index += 1

    return [syllable for syllable in syllables if syllable]


def _segment_text(text: str) -> List[str]:
    separators_normalized = re.sub(r"[।॥]", "\n", text)
    segments = [segment.strip() for segment in separators_normalized.split("\n")]
    return [segment for segment in segments if segment]


def split_syllable_like_units(text: str) -> List[str]:
    """Split text into simplified syllable-like chunks using Devanagari rules."""
    normalized = normalize_text(text)
    words = DEVANAGARI_WORD_RE.findall(normalized)

    syllables: List[str] = []
    for word in words:
        tokenized = _split_word_to_syllables(word)
        if tokenized:
            syllables.extend(tokenized)
        else:
            syllables.append(word)

    return syllables


def get_segment_syllable_counts(verse_text: str) -> List[int]:
    """Return syllable counts per line/pada-like segment."""
    normalized = normalize_text(verse_text)
    segments = _segment_text(normalized)
    if not segments:
        return []

    return [len(split_syllable_like_units(segment)) for segment in segments]


def detect_demo_meter(segment_counts: List[int], total_syllables: int) -> str:
    """Best-effort demo meter hint from syllable distribution."""
    non_zero = [count for count in segment_counts if count > 0]
    if len(non_zero) >= 4:
        last_four = non_zero[-4:]
        if all(6 <= count <= 10 for count in last_four):
            return DEMO_ANUSHTUBH
        if all(9 <= count <= 13 for count in last_four):
            return DEMO_TRISTUBH

    if total_syllables <= 36:
        return DEMO_ANUSHTUBH
    return DEMO_TRISTUBH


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
    segment_counts = get_segment_syllable_counts(verse_text)
    detected_meter = detect_demo_meter(segment_counts, len(syllables))
    return {
        "syllables": syllables,
        "laghu_guru": laghu_guru,
        "segment_syllable_counts": segment_counts,
        "detected_meter": detected_meter,
    }


def process_verse(verse_text: str) -> Dict[str, List[str]]:
    """Compatibility wrapper for per-request verse processing."""
    return analyze_verse(verse_text)

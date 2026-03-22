from typing import List, Tuple


MELODY_PATTERNS = {
    "Ascending-Descending Arc": [0, 2, 4, 5, 7, 5, 4, 2],
    "Flat Chant": [0, 0, 1, 0, 0, -1, 0, 0],
}


def _repeat_pattern(pattern: List[int], length: int) -> List[int]:
    if not pattern:
        return [0] * length
    return [pattern[index % len(pattern)] for index in range(length)]


def _to_frequency(base_frequency: float, semitone_offset: int) -> float:
    return base_frequency * (2 ** (semitone_offset / 12.0))


def get_frequency_sequence(
    selected_melody: str,
    syllable_count: int,
    base_frequency: float = 220.0,
) -> Tuple[List[float], List[float]]:
    """Generate frequency sequence from selected melody constraints."""
    pattern = MELODY_PATTERNS.get(selected_melody, MELODY_PATTERNS["Ascending-Descending Arc"])
    semitone_path = _repeat_pattern(pattern, syllable_count)

    frequencies = [_to_frequency(base_frequency, semitone) for semitone in semitone_path]
    return frequencies, frequencies

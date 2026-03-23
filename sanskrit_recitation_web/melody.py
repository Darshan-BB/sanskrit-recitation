from typing import List, Tuple


MELODY_PATTERNS = {
    "Ascending-Descending Arc": "arc",
    "Flat Chant": "flat",
}


def _repeat_pattern(pattern: List[float], length: int) -> List[float]:
    if not pattern:
        return [0] * length
    return [pattern[index % len(pattern)] for index in range(length)]


def _to_frequency(base_frequency: float, semitone_offset: float) -> float:
    return base_frequency * (2 ** (semitone_offset / 12.0))


def _build_arc_semitones(syllable_count: int, peak: float = 7.0) -> List[float]:
    if syllable_count <= 1:
        return [0.0] * max(0, syllable_count)

    center = (syllable_count - 1) / 2.0
    semitones: List[float] = []

    for index in range(syllable_count):
        distance = abs(index - center) / center if center else 0.0
        height = max(0.0, 1.0 - distance)
        semitones.append(round(height * peak, 2))

    return semitones


def _build_flat_semitones(syllable_count: int) -> List[float]:
    micro_pattern = [0.0, 0.02, 0.0, -0.02, 0.0, 0.015, 0.0, -0.015]
    return _repeat_pattern(micro_pattern, syllable_count)


def get_frequency_sequence(
    selected_melody: str,
    syllable_count: int,
    laghu_guru: List[str] | None = None,
    segment_syllable_counts: List[int] | None = None,
    syllables: List[str] | None = None,
    base_frequency: float = 220.0,
) -> Tuple[List[float], List[float]]:
    """Generate frequency sequence from selected melody constraints."""
    if syllable_count <= 0:
        return [], []

    selected_mode = MELODY_PATTERNS.get(selected_melody, "arc")
    if selected_mode == "flat":
        semitone_path = _build_flat_semitones(syllable_count)
        effective_base_frequency = base_frequency * 0.93
    else:
        dynamic_peak = min(15.0, 10.5 + max(0, syllable_count - 10) * 0.12)
        semitone_path = _build_arc_semitones(syllable_count, peak=dynamic_peak)
        semitone_path = [item - 4.0 for item in semitone_path]
        effective_base_frequency = base_frequency * 1.08

    if laghu_guru:
        adjusted: List[float] = []
        for index, base in enumerate(semitone_path):
            lg = laghu_guru[index] if index < len(laghu_guru) else "L"
            if lg == "G":
                adjusted.append(base + (1.25 if selected_mode == "arc" else 0.04))
            else:
                adjusted.append(base - (0.5 if selected_mode == "arc" else 0.02))
        semitone_path = adjusted

    if segment_syllable_counts:
        boundary_indices: set[int] = set()
        running = 0
        for count in segment_syllable_counts:
            running += max(0, int(count))
            if running > 0:
                boundary_indices.add(running - 1)

        boosted: List[float] = []
        for index, value in enumerate(semitone_path):
            if index in boundary_indices:
                boosted.append(value + (1.6 if selected_mode == "arc" else 0.03))
            else:
                boosted.append(value)
        semitone_path = boosted

    if syllables:
        text_shaped: List[float] = []
        for index, value in enumerate(semitone_path):
            token = syllables[index] if index < len(syllables) else ""
            token_seed = sum(ord(char) for char in token)
            text_jitter = ((token_seed % 7) - 3) * (0.3 if selected_mode == "arc" else 0.02)
            text_shaped.append(round(value + text_jitter, 3))
        semitone_path = text_shaped

    frequencies = [_to_frequency(effective_base_frequency, semitone) for semitone in semitone_path]
    return frequencies, semitone_path

from typing import List, Tuple


METER_PATTERNS = {
    "Anushtubh (Demo 8-beat cycle)": ["L", "G", "L", "G", "L", "G", "L", "G"],
    "Tristubh-like (Demo 11-beat cycle)": ["G", "L", "G", "L", "L", "G", "L", "G", "L", "G", "L"],
}


METER_DURATION_STYLE = {
    "Anushtubh (Demo 8-beat cycle)": {
        "laghu": 0.14,
        "guru": 0.245,
        "cycle": 8,
        "accent_positions": {4, 8},
        "accent_boost": 1.05,
    },
    "Tristubh-like (Demo 11-beat cycle)": {
        "laghu": 0.305,
        "guru": 0.61,
        "cycle": 11,
        "accent_positions": {5, 8, 11},
        "accent_boost": 1.22,
    },
}


def _repeat_pattern(pattern: List[str], length: int) -> List[str]:
    if not pattern:
        return ["L"] * length
    return [pattern[index % len(pattern)] for index in range(length)]


def apply_meter_durations(
    laghu_guru_estimate: List[str],
    selected_meter: str,
    segment_syllable_counts: List[int] | None = None,
    base_laghu_duration: float = 0.22,
    base_guru_duration: float = 0.38,
) -> Tuple[List[float], List[str]]:
    """Map laghu/guru estimates to durations under a selected metrical framework."""
    chosen_meter = selected_meter if selected_meter in METER_PATTERNS else "Anushtubh (Demo 8-beat cycle)"
    meter_pattern = METER_PATTERNS[chosen_meter]
    style = METER_DURATION_STYLE.get(
        chosen_meter,
        {
            "laghu": base_laghu_duration,
            "guru": base_guru_duration,
            "cycle": len(meter_pattern),
            "accent_positions": set(),
            "accent_boost": 1.0,
        },
    )
    applied_meter = _repeat_pattern(meter_pattern, len(laghu_guru_estimate))

    durations: List[float] = []
    syllable_count = len(laghu_guru_estimate)
    cycle = max(1, int(style["cycle"]))
    accent_positions = style["accent_positions"]
    accent_boost = float(style["accent_boost"])
    laghu_duration = float(style["laghu"])
    guru_duration = float(style["guru"])
    verse_length_boost = 1.0 + min(0.28, max(0, syllable_count - 12) * 0.008)
    structure_stride = max(2, syllable_count // cycle)
    count_profile_strength = min(0.2, abs(syllable_count - cycle) * 0.012)

    boundary_indices: set[int] = set()
    if segment_syllable_counts:
        running = 0
        for count in segment_syllable_counts:
            running += max(0, int(count))
            if running > 0:
                boundary_indices.add(running - 1)

    for index, (estimated, meter_mark) in enumerate(zip(laghu_guru_estimate, applied_meter)):
        if estimated == "G" and meter_mark == "G":
            duration = guru_duration * 1.1
        elif estimated == "G" or meter_mark == "G":
            duration = guru_duration
        else:
            duration = laghu_duration

        position = (index % cycle) + 1
        if position in accent_positions:
            duration *= accent_boost

        if chosen_meter == "Tristubh-like (Demo 11-beat cycle)" and position == 6:
            duration *= 1.26
        if chosen_meter == "Anushtubh (Demo 8-beat cycle)" and position in {1, 5}:
            duration *= 0.9

        if index in boundary_indices:
            if chosen_meter == "Anushtubh (Demo 8-beat cycle)":
                duration *= 1.07
            else:
                duration *= 1.2

        if (index + 1) % structure_stride == 0:
            if chosen_meter == "Anushtubh (Demo 8-beat cycle)":
                duration *= 1.04
            else:
                duration *= 1.16

        # Make duration arrays audibly diverge as syllable count changes,
        # not just by array length.
        progress = (index + 1) / max(1, syllable_count)
        if chosen_meter == "Anushtubh (Demo 8-beat cycle)":
            # Slight forward-leaning cadence for shorter cycle.
            duration *= 1.0 - (count_profile_strength * 0.45) + (count_profile_strength * 0.9 * progress)
        else:
            # Expanded, wave-like phrasing for longer cycle.
            wave = 1.0 + (count_profile_strength * (0.5 - abs(0.5 - progress)) * 1.8)
            duration *= wave

        duration *= verse_length_boost

        durations.append(round(duration, 4))

    return durations, applied_meter

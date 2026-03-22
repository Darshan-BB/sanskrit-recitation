from typing import List, Tuple


METER_PATTERNS = {
    "Anushtubh (Demo 8-beat cycle)": ["L", "G", "L", "G", "L", "G", "L", "G"],
    "Tristubh-like (Demo 11-beat cycle)": ["G", "L", "G", "L", "L", "G", "L", "G", "L", "G", "L"],
}


def _repeat_pattern(pattern: List[str], length: int) -> List[str]:
    if not pattern:
        return ["L"] * length
    return [pattern[index % len(pattern)] for index in range(length)]


def apply_meter_durations(
    laghu_guru_estimate: List[str],
    selected_meter: str,
    base_laghu_duration: float = 0.22,
    base_guru_duration: float = 0.38,
) -> Tuple[List[float], List[str]]:
    """Map laghu/guru estimates to durations under a selected metrical framework."""
    meter_pattern = METER_PATTERNS.get(selected_meter, METER_PATTERNS["Anushtubh (Demo 8-beat cycle)"])
    applied_meter = _repeat_pattern(meter_pattern, len(laghu_guru_estimate))

    durations: List[float] = []
    for estimated, meter_mark in zip(laghu_guru_estimate, applied_meter):
        # If either estimate or metrical expectation is long, keep a longer duration.
        if estimated == "G" or meter_mark == "G":
            duration = base_guru_duration
            if estimated == "G" and meter_mark == "G":
                duration *= 1.08  # slight emphasis when both align
        else:
            duration = base_laghu_duration
        durations.append(duration)

    return durations, applied_meter

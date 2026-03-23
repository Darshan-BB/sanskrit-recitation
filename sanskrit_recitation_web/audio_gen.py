from pathlib import Path
from typing import List, Set
import wave

import numpy as np


def _build_envelope(length: int, sample_rate: int) -> np.ndarray:
    """Create a tiny attack-release envelope to avoid clicks."""
    envelope = np.ones(length, dtype=np.float32)
    edge = max(1, int(0.01 * sample_rate))

    attack = np.linspace(0.0, 1.0, edge, dtype=np.float32)
    release = np.linspace(1.0, 0.0, edge, dtype=np.float32)

    envelope[:edge] = attack
    envelope[-edge:] = np.minimum(envelope[-edge:], release)
    return envelope


def synthesize_chant(
    durations: List[float],
    frequencies: List[float],
    output_path: Path,
    boundary_indices: Set[int] | None = None,
    sample_rate: int = 22050,
    pause_duration: float = 0.04,
    boundary_pause_duration: float = 0.15,
) -> float:
    """Synthesize chanting-like WAV audio from durations and pitch sequence."""
    step_count = min(len(durations), len(frequencies))
    if step_count == 0:
        raise ValueError("No valid syllable timing/frequency data to synthesize.")

    boundary_indices = boundary_indices or set()

    pieces: List[np.ndarray] = []
    pause = np.zeros(max(1, int(sample_rate * pause_duration)), dtype=np.float32)
    boundary_pause_variants = [
        np.zeros(max(1, int(sample_rate * boundary_pause_duration * factor)), dtype=np.float32)
        for factor in (0.92, 1.0, 1.08)
    ]
    boundary_counter = 0

    for index in range(step_count):
        duration = max(0.05, float(durations[index]))
        frequency = max(80.0, float(frequencies[index]))

        sample_count = max(1, int(sample_rate * duration))
        time_axis = np.linspace(0, duration, sample_count, endpoint=False, dtype=np.float32)

        waveform = 0.35 * np.sin(2 * np.pi * frequency * time_axis)
        waveform *= _build_envelope(sample_count, sample_rate)

        pieces.append(waveform.astype(np.float32))
        if index in boundary_indices:
            pieces.append(boundary_pause_variants[boundary_counter % len(boundary_pause_variants)])
            boundary_counter += 1
        else:
            pieces.append(pause)

    full_wave = np.concatenate(pieces)
    peak = float(np.max(np.abs(full_wave))) if len(full_wave) else 1.0
    normalized = full_wave / peak if peak > 0 else full_wave
    pcm_data = (normalized * 32767).astype(np.int16)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(output_path), "wb") as wav_file:
        wav_file.setnchannels(1)
        wav_file.setsampwidth(2)
        wav_file.setframerate(sample_rate)
        wav_file.writeframes(pcm_data.tobytes())

    return len(pcm_data) / sample_rate

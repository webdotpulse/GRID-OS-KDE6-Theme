#!/usr/bin/env python3
"""
Synthesize a clean, subtle GRID OS Material You Freedesktop Sound Theme (`GridOS-Material`).
Produces warm, soft acoustic marimba/bell/click PCM WAV cues (zero harsh beeps!) compliant with
the Freedesktop Sound Theme Specification (recognized natively by KDE Plasma 6 System Settings -> Sound).
"""

import math
import os
import random
import struct
import wave

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOUND_DIR = os.path.join(ROOT, "sounds", "GridOS-Material")
STEREO_DIR = os.path.join(SOUND_DIR, "stereo")
SR = 44100


def write_wav(path: str, samples: list[float]) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    peak = max((abs(s) for s in samples), default=1.0)
    scale = min(1.0, 0.72 / peak) if peak > 0 else 1.0
    with wave.open(path, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        frames = bytearray()
        for s in samples:
            v = max(-32767, min(32767, int(s * scale * 32767)))
            frames += struct.pack("<hh", v, v)
        wf.writeframes(bytes(frames))


def mix_notes(duration_s: float, notes: list[tuple[float, float, float, float, float]]) -> list[float]:
    """Synthesize smooth soft marimba-like harmonic notes.
    notes: list of (start_s, dur_s, freq_hz, amp, brightness)
    """
    n = int(SR * duration_s)
    buf = [0.0] * n
    for start_s, dur_s, freq, amp, bright in notes:
        i0 = int(start_s * SR)
        ln = int(dur_s * SR)
        attack = max(1, int(0.006 * SR))
        for k in range(ln):
            idx = i0 + k
            if idx >= n:
                break
            t = k / SR
            env_a = min(1.0, k / attack)
            env_d = math.exp(-5.2 * (k / max(1, ln)))
            env = env_a * env_d
            val = (
                math.sin(2 * math.pi * freq * t)
                + bright * 0.28 * math.sin(2 * math.pi * freq * 2.0 * t) * math.exp(-8.0 * t)
                + bright * 0.10 * math.sin(2 * math.pi * freq * 3.0 * t) * math.exp(-12.0 * t)
            )
            buf[idx] += amp * env * val
    return buf


def make_shutter() -> list[float]:
    """Crisp, gentle GRID OS camera/screenshot shutter click."""
    rng = random.Random(42)
    n = int(SR * 0.14)
    buf = [0.0] * n
    for k in range(n):
        t = k / SR
        # Two short filtered mechanical clicks
        e1 = math.exp(-95.0 * t)
        e2 = math.exp(-110.0 * abs(t - 0.048)) if t > 0.042 else 0.0
        noise = rng.uniform(-1.0, 1.0)
        tone = math.sin(2 * math.pi * 1650 * t) * 0.45 + math.sin(2 * math.pi * 620 * t) * 0.35
        buf[k] = (e1 * 0.55 + e2 * 0.35) * (0.55 * noise + 0.45 * tone)
    return buf


def main() -> None:
    os.makedirs(STEREO_DIR, exist_ok=True)

    # Index theme (inherits ocean/freedesktop for any unmapped legacy events)
    index_theme = """[Sound Theme]
Name=GRID OS Material
Comment=Soft, crisp GRID OS Material You acoustic UI sound theme for KDE Plasma 6
Inherits=ocean,freedesktop
Directories=stereo
Example=theme-demo

[stereo]
OutputProfile=stereo
"""
    with open(os.path.join(SOUND_DIR, "index.theme"), "w", encoding="utf-8") as f:
        f.write(index_theme)

    # Musical pitches (Hz): C5=523.25, D5=587.33, E5=659.25, G5=783.99, A5=880.0, B5=987.77, C6=1046.5
    sounds = {
        # Ultra-soft muted volume pop tick (plays on volume key step)
        "audio-volume-change": mix_notes(0.085, [(0.0, 0.08, 440.0, 0.42, 0.2)]),
        # Gentle GRID OS welcome chime (C5 -> E5 -> G5 -> B5 soft airy triad)
        "desktop-login": mix_notes(0.85, [
            (0.00, 0.45, 523.25, 0.32, 0.35),
            (0.09, 0.45, 659.25, 0.32, 0.35),
            (0.18, 0.50, 783.99, 0.34, 0.40),
            (0.28, 0.55, 987.77, 0.28, 0.30),
        ]),
        "desktop-logout": mix_notes(0.65, [
            (0.00, 0.35, 783.99, 0.30, 0.30),
            (0.12, 0.38, 659.25, 0.28, 0.25),
            (0.24, 0.40, 523.25, 0.26, 0.20),
        ]),
        # Material You 2-note notification pluck (G5 -> C6)
        "message-new-instant": mix_notes(0.42, [
            (0.00, 0.22, 783.99, 0.36, 0.35),
            (0.10, 0.30, 1046.50, 0.38, 0.35),
        ]),
        "message-new-email": mix_notes(0.48, [
            (0.00, 0.22, 659.25, 0.34, 0.35),
            (0.10, 0.24, 783.99, 0.34, 0.35),
            (0.20, 0.28, 1046.50, 0.36, 0.30),
        ]),
        "message-attention": mix_notes(0.42, [
            (0.00, 0.20, 880.00, 0.36, 0.35),
            (0.11, 0.28, 1046.50, 0.36, 0.35),
        ]),
        # USB / Hardware connect & disconnect
        "device-added": mix_notes(0.32, [
            (0.00, 0.16, 587.33, 0.35, 0.30),
            (0.08, 0.22, 880.00, 0.38, 0.35),
        ]),
        "device-removed": mix_notes(0.32, [
            (0.00, 0.16, 880.00, 0.35, 0.30),
            (0.08, 0.22, 587.33, 0.32, 0.25),
        ]),
        # Power & Battery
        "power-plug": mix_notes(0.36, [
            (0.00, 0.18, 523.25, 0.34, 0.35),
            (0.09, 0.25, 783.99, 0.38, 0.35),
        ]),
        "power-unplug": mix_notes(0.28, [
            (0.00, 0.24, 523.25, 0.30, 0.20),
        ]),
        "battery-low": mix_notes(0.55, [
            (0.00, 0.22, 440.00, 0.36, 0.20),
            (0.18, 0.32, 349.23, 0.36, 0.18),
        ]),
        "battery-caution": mix_notes(0.45, [
            (0.00, 0.20, 493.88, 0.34, 0.22),
            (0.15, 0.26, 392.00, 0.34, 0.20),
        ]),
        # Dialogs & Outcomes
        "dialog-information": mix_notes(0.34, [
            (0.00, 0.28, 783.99, 0.36, 0.30),
        ]),
        "dialog-question": mix_notes(0.38, [
            (0.00, 0.18, 659.25, 0.34, 0.30),
            (0.10, 0.24, 880.00, 0.34, 0.30),
        ]),
        "dialog-warning": mix_notes(0.42, [
            (0.00, 0.18, 523.25, 0.36, 0.28),
            (0.14, 0.24, 466.16, 0.36, 0.25),
        ]),
        "dialog-error": mix_notes(0.44, [
            (0.00, 0.18, 392.00, 0.38, 0.25),
            (0.15, 0.25, 311.13, 0.38, 0.22),
        ]),
        "outcome-success": mix_notes(0.42, [
            (0.00, 0.18, 659.25, 0.34, 0.35),
            (0.09, 0.30, 987.77, 0.38, 0.35),
        ]),
        "outcome-failure": mix_notes(0.38, [
            (0.00, 0.16, 440.00, 0.34, 0.22),
            (0.12, 0.22, 349.23, 0.34, 0.20),
        ]),
        "trash-empty": mix_notes(0.28, [
            (0.00, 0.12, 659.25, 0.30, 0.20),
            (0.07, 0.18, 523.25, 0.28, 0.18),
        ]),
        "bell": mix_notes(0.30, [(0.00, 0.26, 880.00, 0.32, 0.30)]),
        "button-pressed": mix_notes(0.055, [(0.00, 0.05, 580.00, 0.25, 0.15)]),
        "screen-capture": make_shutter(),
        "theme-demo": mix_notes(0.75, [
            (0.00, 0.38, 523.25, 0.32, 0.35),
            (0.09, 0.38, 659.25, 0.32, 0.35),
            (0.18, 0.45, 783.99, 0.36, 0.40),
            (0.28, 0.46, 1046.50, 0.32, 0.35),
        ]),
    }

    for name, samples in sounds.items():
        write_wav(os.path.join(STEREO_DIR, f"{name}.wav"), samples)

    # Helpful Freedesktop symlinks
    links = {
        "screen-capture.wav": ["camera-shutter.wav"],
        "bell.wav": ["bell-window-system.wav"],
        "outcome-success.wav": ["completion-success.wav", "battery-full.wav"],
        "outcome-failure.wav": ["completion-fail.wav"],
        "dialog-error.wav": ["dialog-error-critical.wav", "dialog-error-serious.wav"],
        "dialog-warning.wav": ["dialog-warning-auth.wav"],
        "desktop-login.wav": ["service-login.wav"],
        "desktop-logout.wav": ["service-logout.wav"],
    }
    for target, aliases in links.items():
        for alias in aliases:
            lp = os.path.join(STEREO_DIR, alias)
            if os.path.lexists(lp):
                os.unlink(lp)
            os.symlink(target, lp)

    print(f"Synthesized GRID OS Material You Sound Theme ({len(sounds)} WAV cues + symlinks) in {SOUND_DIR}")


if __name__ == "__main__":
    main()

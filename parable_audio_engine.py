#!/usr/bin/env python3
"""
CALM STORYTELLER AUDIO ENGINE & WORD-BOUNDARY CAPTIONS
- Calm, deep male voice (en-US-ChristopherNeural, deep pitch -7Hz, measured pace -4%)
- Exact WordBoundary timestamps for big bold white word-by-word captions
- Soft golden-hour ambient acoustic/piano music (72 BPM warm Am-F-C-G chords)
- Light storytelling chimes & soft subtle foley mixed via FFmpeg
"""

import asyncio
import math
import os
import struct
import subprocess
import wave
from typing import List, Tuple
import edge_tts

DEFAULT_VOICE = "en-US-ChristopherNeural"


async def _synthesize_with_word_timings(
    text: str,
    voice_mp3_path: str,
    voice_name: str = DEFAULT_VOICE,
    pitch: str = "-7Hz",
    rate: str = "-4%",
) -> List[dict]:
    """Generates voiceover MP3 while recording exact WordBoundary timestamps."""
    comm = edge_tts.Communicate(text, voice_name, pitch=pitch, rate=rate)
    word_timings = []
    audio_chunks = bytearray()

    async for chunk in comm.stream():
        ctype = chunk.get("type")
        if ctype == "audio":
            audio_chunks.extend(chunk["data"])
        elif ctype == "WordBoundary":
            start_sec = chunk["offset"] / 10_000_000.0
            dur_sec = chunk["duration"] / 10_000_000.0
            word_timings.append({
                "word": chunk["text"],
                "start": start_sec,
                "end": start_sec + dur_sec,
            })

    with open(voice_mp3_path, "wb") as f:
        f.write(audio_chunks)

    return word_timings


def _probe_duration(ffmpeg_exe: str, audio_path: str) -> float:
    probe = subprocess.run([ffmpeg_exe, "-i", audio_path], stderr=subprocess.PIPE, text=True)
    for line in probe.stderr.splitlines():
        if "Duration:" in line:
            parts = line.split("Duration:")[1].split(",")[0].strip().split(":")
            return float(parts[0]) * 3600.0 + float(parts[1]) * 60.0 + float(parts[2])
    return 62.0


def generate_calm_parable_music(target_duration: float, output_wav: str):
    """
    Synthesizes a warm, contemplative storytelling underscore (Am -> F -> C -> G arpeggio)
    with soft electric-felt notes and warm pad sustain.
    """
    sr = 44100
    bpm = 72.0
    beat_sec = 60.0 / bpm  # ~0.833s

    chords = [
        [220.00, 261.63, 329.63, 440.00],  # A minor
        [174.61, 220.00, 261.63, 349.23],  # F major
        [130.81, 196.00, 261.63, 329.63],  # C major
        [196.00, 246.94, 293.66, 392.00],  # G major
    ]

    total_samples = int(math.ceil(target_duration * sr))
    samples = [0.0] * total_samples

    # 2 beats per arpeggio note cycle across 4 chords (bar = 4 beats)
    bar_sec = 4.0 * beat_sec
    step_sec = beat_sec * 0.5
    cur_t = 0.0
    step_idx = 0

    while cur_t < target_duration:
        chord_idx = int(cur_t / bar_sec) % len(chords)
        chord = chords[chord_idx]
        note_freq = chord[step_idx % len(chord)]
        root_freq = chord[0]

        start_s = int(cur_t * sr)
        note_len = int(step_sec * 2.4 * sr)

        for i in range(note_len):
            idx = start_s + i
            if idx >= total_samples:
                break
            lt = i / float(sr)
            attack = min(1.0, lt / 0.035)
            decay = math.exp(-lt * 2.1)
            # Soft warm plucked felt piano tone + subtle fifth harmonic
            pluck = (
                math.sin(2.0 * math.pi * note_freq * lt) * 0.55
                + math.sin(2.0 * math.pi * note_freq * 2.0 * lt) * 0.10
            ) * attack * decay

            # Gentle sustained root pad
            pad = math.sin(2.0 * math.pi * root_freq * 0.5 * lt) * 0.14 * min(1.0, lt / 0.25) * math.exp(-lt * 0.65)
            samples[idx] += (pluck + pad) * 0.22

        cur_t += step_sec
        step_idx += 1

    # Gentle fade in & fade out
    fade_in = int(1.0 * sr)
    fade_out = int(2.2 * sr)
    for i in range(min(fade_in, total_samples)):
        samples[i] *= i / float(fade_in)
    for i in range(max(0, total_samples - fade_out), total_samples):
        samples[i] *= (total_samples - i) / float(fade_out)

    with wave.open(output_wav, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        buf = bytearray()
        for s in samples:
            buf.extend(struct.pack("<h", int(max(-0.95, min(0.95, s)) * 32767.0)))
        wf.writeframes(buf)


def generate_soft_chime_sfx(output_wav: str):
    """Generates a gentle warm wooden-harp chime for story hook & resolution."""
    sr = 44100
    dur = 1.4
    n = int(sr * dur)
    with wave.open(output_wav, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        buf = bytearray()
        for i in range(n):
            t = i / float(sr)
            env = min(1.0, t / 0.015) * math.exp(-t * 3.4)
            sig = (math.sin(2.0 * math.pi * 659.25 * t) * 0.55 + math.sin(2.0 * math.pi * 987.77 * t) * 0.28) * env * 0.35
            buf.extend(struct.pack("<h", int(max(-0.95, min(0.95, sig)) * 32767.0)))
        wf.writeframes(buf)


def produce_parable_audio(
    episode: dict,
    ffmpeg_exe: str,
    voice_mp3: str = "parable_voice.mp3",
    music_wav: str = "parable_music.wav",
    chime_wav: str = "parable_chime.wav",
    mixed_m4a: str = "parable_master.m4a",
) -> Tuple[float, List[dict]]:
    """
    Produces calm deep male narration, word timings, warm background music,
    light chimes, and returns (total_duration, shifted_word_timings).
    """
    narration = episode.get("narration") or " ".join(s.get("narration", "") for s in episode.get("scenes", []))
    print(f"[PARABLE AUDIO] Synthesizing calm deep male narration ({len(narration.split())} words)...")
    raw_words = asyncio.run(_synthesize_with_word_timings(narration, voice_mp3))

    voice_dur = _probe_duration(ffmpeg_exe, voice_mp3)
    lead_sec = 0.45
    tail_sec = 1.60
    total_dur = lead_sec + voice_dur + tail_sec

    # Fallback uniform word timing if WordBoundary wasn't emitted for any chunk
    if not raw_words:
        words = narration.split()
        step = voice_dur / max(1, len(words))
        raw_words = [{"word": w, "start": i * step, "end": (i + 1) * step} for i, w in enumerate(words)]

    shifted_words = [
        {"word": w["word"], "start": w["start"] + lead_sec, "end": w["end"] + lead_sec}
        for w in raw_words
    ]

    generate_calm_parable_music(total_dur, music_wav)
    generate_soft_chime_sfx(chime_wav)

    # Mix voice (delayed by lead_sec), calm music (0.20), and chime at start & ending lesson (~78% through)
    lesson_ms = int((lead_sec + voice_dur * 0.78) * 1000)
    lead_ms = int(lead_sec * 1000)
    filter_complex = (
        f"[0:a]adelay={lead_ms}|{lead_ms},volume=1.15[v];"
        f"[1:a]volume=0.22[m];"
        f"[2:a]adelay=150|150,volume=0.16[c1];"
        f"[2:a]adelay={lesson_ms}|{lesson_ms},volume=0.18[c2];"
        f"[v][m][c1][c2]amix=inputs=4:duration=longest:normalize=0[aout]"
    )
    subprocess.run(
        [
            ffmpeg_exe, "-y",
            "-i", voice_mp3,
            "-i", music_wav,
            "-i", chime_wav,
            "-filter_complex", filter_complex,
            "-map", "[aout]",
            "-t", f"{total_dur:.2f}",
            "-c:a", "aac", "-b:a", "192k",
            mixed_m4a,
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

    print(f"[PARABLE AUDIO] Mastered audio ({total_dur:.1f}s) with {len(shifted_words)} word timings.")
    return total_dur, shifted_words

#!/usr/bin/env python3
"""Build Astral Age: a 60-second 80s New Age space magic fantasy pilot.

Reads the eight original key frames in frames/ (shot1.png .. shot8.png,
each an original image made for this entry), animates each with a slow
zoom, crossfades between them, and lays an original synth-pad soundtrack
underneath (synthesised here from sine partials, no borrowed music).

Output: video.mp4 (H.264, AAC, vertical 1080x1920, ~57 s) in the
repository root, plus audio.wav (the generated pad) beside it.

Requires ffmpeg/ffprobe on PATH. Run: python3 build_video.py
"""

import math
import os
import struct
import subprocess
import sys
import wave

HERE = os.path.dirname(os.path.abspath(__file__))
FRAMES = os.path.join(HERE, "frames")
WORK = os.path.join(HERE, ".build")
FPS = 30
SHOT_S = 8.0          # seconds each shot plays
XFADE_S = 1.0         # seconds of crossfade between shots
WIDTH, HEIGHT = 1080, 1920
SR = 44100

# One shot per still the judge will see, in story order. The traveller is
# met in shot 1 and back on the same ridge in shot 8.
SHOTS = [
    ("shot1.png", "in"),    # traveller on the crystal ridge, ringed planet
    ("shot2.png", "out"),   # the glowing path to the chrome monolith
    ("shot3.png", "in"),    # close-up: the crystal sigil in hand
    ("shot4.png", "out"),   # crystal cavern, floating chrome geometry
    ("shot5.png", "in"),    # bridge of light over the nebula sea
    ("shot6.png", "out"),   # the ring of runes ignites in the sky
    ("shot7.png", "in"),    # tiny before the colossal star-gate
    ("shot8.png", "out"),   # back on the ridge at dawn, crystal held high
]

# Original pad: four chords, one per ~14 s, each a stack of detuned sine
# partials with a slow swell. Frequencies in Hz (equal temperament).
CHORDS = [
    [130.81, 164.81, 196.00, 246.94, 293.66],   # C3 E3 G3 B3 D4 (Cmaj9)
    [110.00, 130.81, 164.81, 196.00, 246.94],   # A2 C3 E3 G3 B3 (Am9)
    [87.31, 110.00, 130.81, 164.81, 196.00],    # F2 A2 C3 E3 G3 (Fmaj9)
    [98.00, 123.47, 146.83, 164.81, 220.00],    # G2 B2 D3 E3 A3 (G6/9)
]
# A quiet high shimmer that cycles one octave up, one note at a time.
SHIMMER = [523.25, 587.33, 659.25, 783.99, 880.00, 783.99, 659.25, 587.33]


def make_audio(path, duration):
    """Write an original ambient synth pad to a 16-bit stereo WAV."""
    n = int(duration * SR)
    chord_len = duration / len(CHORDS)
    frames = bytearray()
    for i in range(n):
        t = i / SR
        # Crossfade between chords over 2 s at each boundary.
        ci = min(int(t / chord_len), len(CHORDS) - 1)
        frac = (t - ci * chord_len) / chord_len
        chord = CHORDS[ci]
        nxt = CHORDS[(ci + 1) % len(CHORDS)]
        # Slow swell: fade in over 3 s, fade out over the last 3 s.
        env = min(1.0, t / 3.0) * min(1.0, (duration - t) / 3.0)
        # A slow breathing LFO on the whole pad.
        env *= 0.85 + 0.15 * math.sin(2 * math.pi * t / 9.0)
        # Blend to the next chord in the last 2 s of this chord's span.
        w = 0.0
        if frac > (chord_len - 2.0) / chord_len:
            w = (frac - (chord_len - 2.0) / chord_len) / (2.0 / chord_len)
        sample = 0.0
        for f in chord:
            sample += (1 - w) * (
                math.sin(2 * math.pi * f * t)
                + 0.35 * math.sin(2 * math.pi * f * 2 * t + 0.4)
                + 0.15 * math.sin(2 * math.pi * f * 3 * t + 0.9)
            ) / 1.5
        for f in nxt:
            sample += w * (
                math.sin(2 * math.pi * f * t)
                + 0.35 * math.sin(2 * math.pi * f * 2 * t + 0.4)
            ) / 1.5
        # Shimmer: one high note at a time, 1 s each, very quiet.
        sn = SHIMMER[int(t) % len(SHIMMER)]
        shimmer = 0.08 * math.sin(2 * math.pi * sn * t) * (0.5 + 0.5 * math.sin(2 * math.pi * t / 2.0))
        # Gentle stereo: left and right drift apart and back.
        pan = 0.5 + 0.5 * math.sin(2 * math.pi * t / 13.0)
        left = (sample * 0.16 + shimmer) * env * (0.7 + 0.3 * pan)
        right = (sample * 0.16 + shimmer) * env * (1.0 - 0.3 * pan)
        frames += struct.pack(
            "<hh",
            max(-32767, min(32767, int(left * 32767))),
            max(-32767, min(32767, int(right * 32767))),
        )
    with wave.open(path, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(bytes(frames))


def run(cmd):
    print("+", " ".join(cmd))
    subprocess.run(cmd, check=True)


def main():
    os.makedirs(WORK, exist_ok=True)
    total = len(SHOTS) * SHOT_S - (len(SHOTS) - 1) * XFADE_S
    print(f"video length: {total:.2f} s")

    audio = os.path.join(HERE, "audio.wav")
    if os.path.exists(audio):
        print("reusing", audio)
    else:
        make_audio(audio, total + 0.5)
        print("wrote", audio)

    # Stage 1: one animated clip per shot (slow zoom, 8 s each).
    clips = []
    for idx, (name, direction) in enumerate(SHOTS):
        src = os.path.join(FRAMES, name)
        if not os.path.exists(src):
            print(f"missing frame: {src}", file=sys.stderr)
            sys.exit(1)
        clip = os.path.join(WORK, f"clip{idx}.mp4")
        frames_n = int(SHOT_S * FPS)
        if direction == "in":
            zoom = f"min(zoom+0.0006,1.18)"
        else:
            zoom = f"max(1.18-0.0006*on,1.0)"
        vf = (
            f"scale=1152:2048,zoompan=z='{zoom}':d={frames_n}:"
            f"x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s={WIDTH}x{HEIGHT}:fps={FPS},"
            f"format=yuv420p"
        )
        run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-i", src,
             "-vf", vf, "-t", str(SHOT_S), "-c:v", "libx264",
             "-pix_fmt", "yuv420p", clip])
        clips.append(clip)

    # Stage 2: crossfade the clips in order, then add the pad.
    inputs = []
    for c in clips:
        inputs += ["-i", c]
    filt = ""
    prev = "0:v"
    # The first crossfade starts at the end of the first clip minus the
    # fade length; each later one starts one shot-length further on.
    offset = SHOT_S - XFADE_S
    for i in range(1, len(clips)):
        out = f"x{i}"
        filt += f"[{prev}][{i}:v]xfade=transition=fade:duration={XFADE_S}:offset={offset}[{out}];"
        prev = out
        offset += SHOT_S - XFADE_S
    filt = filt.rstrip(";")
    video = os.path.join(HERE, "video.mp4")
    run(["ffmpeg", "-v", "error", "-y", *inputs, "-i", audio,
         "-filter_complex", filt,
         "-map", f"[{prev}]", "-map", f"{len(clips)}:a",
         "-t", str(total), "-c:v", "libx264", "-preset", "medium",
         "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k",
         "-movflags", "+faststart", video])
    print("wrote", video)
    print("done")


if __name__ == "__main__":
    main()
